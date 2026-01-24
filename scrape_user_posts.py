import logging
import os
from dotenv import load_dotenv
from utils import (
    instagram_login,
    save_medias_to_file,
    save_metadata_to_file,
    extract_hashtags,
    InstagramMediaEncoder,
    validate_proxy_url,
    mask_proxy_url
)
from instagrapi.exceptions import LoginRequired, ChallengeRequired, UserNotFound, ClientError, PrivateError
import datetime
import sys
import json
import time
import random

# Load environment variables from .env file
load_dotenv()

# === CONFIGURATION ===
username = os.getenv('INSTAGRAM_USERNAME')
password = os.getenv('INSTAGRAM_PASSWORD')
secret_key_2fa = os.getenv('INSTAGRAM_2FA_SECRET') or None

# Validate required credentials
if not username or not password:
    print("ERROR: Missing required environment variables")
    print("Please create a .env file with INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD")
    print("See .env.example for reference")
    sys.exit(1)

# Target user to scrape
target_username = os.getenv('TARGET_USERNAME', 'instagram')

# Scraping parameters
max_posts = int(os.getenv('MAX_POSTS', '100'))  # Recommended: 300-400 to avoid challenges

# Delay configuration (configurable via .env)
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    # Range validation
    if delay_min < 1:
        print(f"Warning: DELAY_MIN ({delay_min}) < 1, using 1")
        delay_min = 1
    if delay_max > 300:
        print(f"Warning: DELAY_MAX ({delay_max}) > 300, using 300")
        delay_max = 300

    # Order validation
    if delay_min > delay_max:
        print(f"Warning: DELAY_MIN ({delay_min}) > DELAY_MAX ({delay_max}), swapping values")
        delay_min, delay_max = delay_max, delay_min

except ValueError as e:
    print(f"Warning: Invalid delay values, using defaults (30, 60): {e}")
    delay_min, delay_max = 30, 60

# Proxy configuration (optional)
proxy_url = validate_proxy_url(os.getenv('PROXY_URL'))
if proxy_url:
    print(f"Proxy configured: {mask_proxy_url(proxy_url)}")
else:
    print("No proxy configured (direct connection)")

# Setup logging
logger = logging.getLogger()

# Resume configuration (Phase 3)
is_continue_from_last_file = False
# last_data_file = "results/flytradewind_user_posts_2026-01-23-20-25-03.json"
# last_metadata_file = "results/flytradewind_user_metadata_2026-01-23-20-25-03.json"


class InstagramScraper:
    """
    Manages Instagram scraping state with automatic preservation on interruption.

    This class uses instance-level state tracking to preserve partial results
    when exceptions occur (ChallengeRequired, LoginRequired, KeyboardInterrupt).
    Instance attributes persist across function boundaries, allowing exception
    handlers to access and save accumulated data.

    State Preservation:
        When any exception occurs during scraping, the exception handler can
        access instance attributes (medias, next_cursor) to save partial results,
        enabling resume capability from the last successful position.

    Attributes:
        medias (list): Accumulated media posts (dict format)
        combined_medias (list): Merged posts from resume operations
        next_cursor (str|None): Pagination cursor for next fetch (preserved on exception)
        unique_media_ids (set): Set of fetched media PKs for deduplication
        user_info (UserInfo): Target user's Instagram profile data
        target_username (str): Username being scraped
        user_id (str): Target user's Instagram ID
        data_file (str): Output path for posts JSON
        metadata_file (str): Output path for metadata JSON
        chunk_count (int): Number of pagination chunks fetched
        stale_loop_count (int): Counter for loops with no new posts

    Example:
        >>> scraper = InstagramScraper()
        >>> scraper.target_username = "instagram"
        >>> scraper.user_id = "12345"
        >>> scraper.user_info = client.user_info(scraper.user_id)
        >>> scraper.data_file = "results/instagram_posts.json"
        >>> scraper.metadata_file = "results/instagram_metadata.json"
        >>> try:
        >>>     scraper.get_user_medias_paginated(client, max_posts=100)
        >>>     scraper.save_progress(status="completed")
        >>> except ChallengeRequired:
        >>>     scraper.save_progress(status="challenge_required")  # State preserved
    """

    def __init__(self):
        # Scraping state (survives exceptions)
        self.medias = []  # Accumulated posts from current scrape
        self.combined_medias = []  # Merged posts when resuming
        self.next_cursor = None  # Pagination cursor (preserved on exception)
        self.unique_media_ids = set()  # For deduplication

        # User and target info
        self.user_info = None  # Target user's profile data
        self.target_username = None  # Username being scraped
        self.user_id = None  # Target user's Instagram ID

        # File paths (set before scraping)
        self.data_file = None  # Output path for posts JSON
        self.metadata_file = None  # Output path for metadata JSON

        # Progress tracking
        self.chunk_count = 0  # Number of chunks fetched
        self.stale_loop_count = 0  # Loops with no new posts


    def get_user_medias_paginated(self, client, max_posts, initial_cursor=None):
        """
        Fetch user's media posts with pagination - updates instance state.

        Fetches posts in chunks (12-24 per request) until max_posts reached or
        no more posts available. All state is stored in instance attributes,
        making it accessible to exception handlers for preservation.

        Pagination Flow:
            1. Fetch chunk using current cursor (or None for start)
            2. Process chunk: deduplicate, enrich with URLs/hashtags
            3. Update self.medias and self.next_cursor
            4. Delay before next chunk (configurable via DELAY_MIN/DELAY_MAX)
            5. Repeat until max_posts reached or no more posts

        Rate Limiting:
            - Automatic exponential backoff for 429 errors
            - Max 3 retries per chunk with increasing delays (60s, 120s, 240s)
            - Configurable inter-chunk delay (default: 30-60s random)

        Exception Handling:
            - ChallengeRequired: State preserved in instance, exception propagates
            - ClientError (rate limit): Retry with backoff
            - KeyboardInterrupt: State preserved, returns gracefully

        Args:
            client (Client): Authenticated Instagram API client
            max_posts (int): Maximum number of posts to fetch
            initial_cursor (str|None): Pagination cursor to resume from.
                None starts from beginning. String value resumes from position.

        Instance State Updates:
            self.medias (list): Appends fetched media dicts
            self.next_cursor (str|None): Updates after each chunk
            self.unique_media_ids (set): Tracks PKs for deduplication
            self.stale_loop_count (int): Increments if no new posts

        Side Effects:
            - Prints progress messages to stdout
            - Makes network requests to Instagram API
            - Introduces delays between chunks (DELAY_MIN to DELAY_MAX seconds)

        Returns:
            None. Results stored in instance attributes (self.medias, self.next_cursor).

        Raises:
            ChallengeRequired: Instagram verification challenge (state preserved)
            ClientError: API errors (except rate limit which is retried)
            KeyboardInterrupt: User interruption (caught, state preserved)

        Example:
            >>> scraper = InstagramScraper()
            >>> scraper.user_id = "12345"
            >>> scraper.get_user_medias_paginated(client, max_posts=100)
            Fetched 24 posts, total: 24/100
            Next cursor: QVFB...xyz
            Waiting 45.3s...
            >>> print(len(scraper.medias))  # 24 (or more)
            >>> print(scraper.next_cursor)  # "QVFB...xyz"

        Resume Example:
            >>> # First scrape (interrupted)
            >>> scraper.get_user_medias_paginated(client, 200)
            # ... interrupted at 84 posts, cursor saved

            >>> # Resume scrape
            >>> cursor = "QVFB...xyz"  # Load from metadata file
            >>> scraper.get_user_medias_paginated(client, 200, initial_cursor=cursor)
            # Continues from position 84
        """
        self.next_cursor = initial_cursor
        self.medias = []  # Reset for fresh fetch
        self.unique_media_ids = set()
        max_posts_per_chunk = 24  # Instagram returns ~12-24 per request
        max_stale_loops = 5
        self.stale_loop_count = 0

        try:
            while len(self.medias) < max_posts:
                # Fetch chunk with exponential backoff for rate limits
                retry_count = 0
                max_retries = 3
                chunk_medias = None

                while retry_count < max_retries:
                    try:
                        chunk_medias, self.next_cursor = client.user_medias_paginated(
                            self.user_id,
                            amount=max_posts_per_chunk,
                            end_cursor=self.next_cursor
                        )
                        break  # Success
                    except ClientError as e:
                        retry_count += 1
                        if "429" in str(e) or "rate" in str(e).lower():
                            wait_time = (2 ** retry_count) * 30  # 60s, 120s, 240s
                            print(f"Rate limited. Waiting {wait_time}s (attempt {retry_count}/{max_retries})")
                            time.sleep(wait_time)
                        else:
                            raise  # Re-raise non-rate-limit errors

                if retry_count >= max_retries:
                    print("Max retries reached, stopping with collected data")
                    return  # State already in self.medias, self.next_cursor

                if not chunk_medias:
                    print("No more media available")
                    break

                # Process chunk
                new_count = 0
                for media in chunk_medias:
                    if media.pk not in self.unique_media_ids:
                        self.unique_media_ids.add(media.pk)

                        media_dict = media.model_dump()

                        # Add Instagram URL
                        if media.code:
                            media_dict["ig_url"] = f"https://www.instagram.com/p/{media.code}"

                        # Extract hashtags from caption
                        if media.caption_text:
                            media_dict["ig_hashtags"] = extract_hashtags(media.caption_text)

                        self.medias.append(media_dict)
                        new_count += 1

                # Check for stale loop (no new posts)
                if new_count == 0:
                    self.stale_loop_count += 1
                    if self.stale_loop_count >= max_stale_loops:
                        print(f"No new posts in {self.stale_loop_count} loops, stopping")
                        break
                    print(f"No new posts, retrying ({self.stale_loop_count}/{max_stale_loops})")
                    time.sleep(4)
                else:
                    self.stale_loop_count = 0

                # Progress log
                print(f"Fetched {len(chunk_medias)} posts, total: {len(self.medias)}/{max_posts}")
                print(f"Next cursor: {self.next_cursor}" if self.next_cursor else "No more pages")
                print("-" * 40)

                if not self.next_cursor:
                    print("Reached end of user's posts")
                    break

                # Exit immediately if target reached (avoid unnecessary delay)
                if len(self.medias) >= max_posts:
                    break

                # Delay between chunks (configurable via DELAY_MIN/DELAY_MAX in .env)
                delay = random.uniform(delay_min, delay_max)
                print(f"Waiting {delay:.1f}s...")
                time.sleep(delay)

        except KeyboardInterrupt:
            print(f"\nInterrupted. Returning {len(self.medias)} posts collected.")
            return  # State preserved in instance

    def save_progress(self, status="interrupted"):
        """
        Save current scraping state to disk for resume capability.

        This method is called in two scenarios:
        1. Normal completion: status="completed", saves all results
        2. Exception handling: status indicates interruption type,
           preserves partial results and cursor for resume

        File Outputs:
            Posts file (if medias exist):
                - Path: self.data_file
                - Format: JSON array of media dicts
                - Contains: All accumulated posts with metadata

            Metadata file (if user_info exists):
                - Path: self.metadata_file
                - Format: JSON object
                - Fields:
                    * username: Target username
                    * user_id: Target user ID
                    * user_info: Full user profile data
                    * posts_count: Number of posts in this file
                    * next_cursor: Pagination cursor (for resume)
                    * scraping_date: Timestamp of this operation
                    * status: Completion/interruption status

        Status Values:
            - "completed": Normal completion, all requested posts fetched
            - "challenge_required": Instagram verification challenge triggered
            - "login_required": Session expired or login failed
            - "interrupted": Manual stop (KeyboardInterrupt)

        Args:
            status (str): Scraping status indicator. Defaults to "interrupted".

        Side Effects:
            - Creates/overwrites files at self.data_file and self.metadata_file
            - Prints progress messages to stdout

        Example:
            >>> scraper.save_progress(status="challenge_required")
            Saving data for @username...
            Saved 84 posts to: results/username_user_posts_2026-01-23.json
            Saved metadata to: results/username_user_metadata_2026-01-23.json
            Resume cursor: QVFB...xyz

        Notes:
            - Posts file is skipped if medias list is empty
            - Metadata file is always created if user_info exists
            - Cursor may be None (reached end of posts) - this is normal
            - Resume workflow: Load metadata, extract cursor, pass to next scrape
        """
        print(f"\nSaving data for @{self.target_username}...")

        # Save posts file (only if medias exist)
        if self.medias:
            save_medias_to_file(medias=self.medias, file_path=self.data_file)
            print(f"Saved {len(self.medias)} posts to: {self.data_file}")
        else:
            print("No medias to save (skipping posts file)")

        # Save metadata file (always save if user_info available)
        if self.user_info and self.metadata_file:
            metadata = {
                "username": self.target_username,
                "user_id": str(self.user_info.pk),
                "user_info": self.user_info.model_dump(),
                "posts_count": len(self.medias),
                "next_cursor": self.next_cursor,  # Always save cursor (may be None)
                "scraping_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": status
            }
            save_metadata_to_file(metadata=metadata, file_path=self.metadata_file)
            print(f"Saved metadata to: {self.metadata_file}")
            print(f"Resume cursor: {self.next_cursor or 'None (start)'}")


try:
    # Initialize scraper variable for exception handlers
    scraper = None

    # Login
    insta_client = instagram_login(username, password, secret_key_2fa=secret_key_2fa, proxy_url=proxy_url)

    if not insta_client:
        print("Login failed")
        sys.exit(1)

    # Ensure results directory exists
    os.makedirs("results", exist_ok=True)

    # === RESUME FROM LAST FILE ===
    if is_continue_from_last_file and last_metadata_file:
        try:
            with open(last_metadata_file, 'r', encoding='utf-8') as f:
                prev_metadata = json.load(f)

            target_username = prev_metadata.get("username")
            resume_cursor = prev_metadata.get("next_cursor")
            user_id = prev_metadata.get("user_id")

            if not target_username or not user_id:
                print(f"Error: Invalid metadata in {last_metadata_file}")
                sys.exit(1)

            print(f"\n=== Resuming scrape for @{target_username} ===")
            print(f"Resume cursor: {resume_cursor[:50]}..." if resume_cursor else "No cursor")

            # Load existing data
            with open(last_data_file, 'r', encoding='utf-8') as f:
                existing_medias = json.load(f)
            print(f"Loaded {len(existing_medias)} existing posts")

            # Create scraper instance
            scraper = InstagramScraper()
            scraper.target_username = target_username
            scraper.user_id = user_id
            scraper.user_info = insta_client.user_info(user_id)

            # Generate new output files
            current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
            scraper.data_file = f"results/{target_username}_user_posts_{current_date}.json"
            scraper.metadata_file = f"results/{target_username}_user_metadata_{current_date}.json"

            # Continue scraping
            scraper.get_user_medias_paginated(
                client=insta_client,
                max_posts=max_posts,
                initial_cursor=resume_cursor
            )

            # Merge and dedupe
            existing_ids = {m.get("pk") for m in existing_medias}
            unique_new = [m for m in scraper.medias if m.get("pk") not in existing_ids]
            combined_medias = existing_medias + unique_new

            print(f"\nNew posts: {len(scraper.medias)}, Unique: {len(unique_new)}")
            print(f"Total: {len(combined_medias)}")

            # Save merged results
            scraper.medias = combined_medias  # Update scraper with merged data
            scraper.save_progress(status="completed")

            print(f"\nDone! Total {len(combined_medias)} posts from @{target_username}")

        except FileNotFoundError:
            print(f"Error: File not found - {last_metadata_file}")
            sys.exit(1)
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON in {last_metadata_file}")
            sys.exit(1)

    else:
        # === FRESH SCRAPE ===
        print(f"\n=== Scraping posts from @{target_username} ===\n")

        # Create scraper instance BEFORE any risky operations
        scraper = InstagramScraper()
        scraper.target_username = target_username

        # Check if user exists and is public
        try:
            scraper.user_id = insta_client.user_id_from_username(target_username)
            scraper.user_info = insta_client.user_info(scraper.user_id)

            if scraper.user_info.is_private:
                print(f"Error: @{target_username} is a private account")
                sys.exit(1)

            print(f"User ID: {scraper.user_id}")
            print(f"Followers: {scraper.user_info.follower_count}")
            print(f"Posts: {scraper.user_info.media_count}")
            print("-" * 40)

        except UserNotFound:
            print(f"Error: User @{target_username} not found")
            sys.exit(1)

        # Generate output files BEFORE scraping
        current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        scraper.data_file = f"results/{target_username}_user_posts_{current_date}.json"
        scraper.metadata_file = f"results/{target_username}_user_metadata_{current_date}.json"

        # Scrape (exception here = state preserved in scraper instance)
        scraper.get_user_medias_paginated(
            client=insta_client,
            max_posts=max_posts,
            initial_cursor=None
        )

        scraper.save_progress(status="completed")
        print(f"\nDone! Scraped {len(scraper.medias)} posts from @{target_username}")

except ChallengeRequired:
    print("\n[CHALLENGE] Instagram requires verification!")
    print("Recommendations:")
    print("  1. Log into Instagram on your phone")
    print("  2. Complete any verification prompts")
    print("  3. Wait 1-2 hours before retrying")
    print("  4. Reduce max_posts to 300 or lower")

    # Access scraper instance (state preserved)
    if 'scraper' in locals() and scraper:
        scraper.save_progress(status="challenge_required")

    sys.exit(1)

except LoginRequired:
    print("\n[LOGIN] Session expired or invalid!")
    print("Try deleting session file and re-running")

    # Access scraper instance
    if 'scraper' in locals() and scraper:
        scraper.save_progress(status="login_required")

    sys.exit(1)

except PrivateError:
    print(f"\n[PRIVATE] Cannot access @{target_username} - private account")
    sys.exit(1)

except KeyboardInterrupt:
    print("\n[INTERRUPTED] Saving progress...")

    # Access scraper instance
    if 'scraper' in locals() and scraper:
        scraper.save_progress(status="interrupted")

    sys.exit(0)

except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {str(e)}")

    # Access scraper instance
    if 'scraper' in locals() and scraper:
        scraper.save_progress(status="error")

    sys.exit(1)
