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

def get_user_medias_paginated(client, user_id, max_posts, initial_cursor=None):
    """
    Fetch user's media posts with pagination

    Args:
        client: Instagram client
        user_id: Target user's Instagram ID
        max_posts: Maximum posts to fetch
        initial_cursor: Pagination cursor to resume from

    Returns:
        tuple: (list of media dicts, next_cursor)
    """
    medias = []
    next_cursor = initial_cursor
    unique_media_ids = set()
    max_posts_per_chunk = 24  # Instagram returns ~12-24 per request
    max_stale_loops = 5
    stale_loop_count = 0

    try:
        while len(medias) < max_posts:
            # Fetch chunk with exponential backoff for rate limits
            retry_count = 0
            max_retries = 3
            chunk_medias = None

            while retry_count < max_retries:
                try:
                    chunk_medias, next_cursor = client.user_medias_paginated(
                        user_id,
                        amount=max_posts_per_chunk,
                        end_cursor=next_cursor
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
                print("Max retries reached, returning collected data")
                return medias, next_cursor

            if not chunk_medias:
                print("No more media available")
                break

            # Process chunk
            new_count = 0
            for media in chunk_medias:
                if media.pk not in unique_media_ids:
                    unique_media_ids.add(media.pk)

                    media_dict = media.model_dump()

                    # Add Instagram URL
                    if media.code:
                        media_dict["ig_url"] = f"https://www.instagram.com/p/{media.code}"

                    # Extract hashtags from caption
                    if media.caption_text:
                        media_dict["ig_hashtags"] = extract_hashtags(media.caption_text)

                    medias.append(media_dict)
                    new_count += 1

            # Check for stale loop (no new posts)
            if new_count == 0:
                stale_loop_count += 1
                if stale_loop_count >= max_stale_loops:
                    print(f"No new posts in {stale_loop_count} loops, stopping")
                    break
                print(f"No new posts, retrying ({stale_loop_count}/{max_stale_loops})")
                time.sleep(4)
            else:
                stale_loop_count = 0

            # Progress log
            print(f"Fetched {len(chunk_medias)} posts, total: {len(medias)}/{max_posts}")
            print(f"Next cursor: {next_cursor}" if next_cursor else "No more pages")
            print("-" * 40)

            if not next_cursor:
                print("Reached end of user's posts")
                break

            # Delay between chunks (configurable via DELAY_MIN/DELAY_MAX in .env)
            delay = random.uniform(delay_min, delay_max)
            print(f"Waiting {delay:.1f}s...")
            time.sleep(delay)

    except KeyboardInterrupt:
        print(f"\nInterrupted. Returning {len(medias)} posts collected.")
        return medias, next_cursor

    return medias, next_cursor


def save_current_data(medias, user_info, next_cursor, target_username, data_file, metadata_file, status="interrupted"):
    """Save current scraping progress"""
    print(f"\nSaving data for @{target_username}...")

    if medias:
        save_medias_to_file(medias=medias, file_path=data_file)
        print(f"Saved {len(medias)} posts to: {data_file}")

    if user_info:
        metadata = {
            "username": target_username,
            "user_id": str(user_info.pk),
            "user_info": user_info.model_dump() if hasattr(user_info, 'model_dump') else user_info,
            "posts_count": len(medias) if medias else 0,
            "next_cursor": next_cursor,
            "scraping_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": status
        }
        save_metadata_to_file(metadata=metadata, file_path=metadata_file)
        print(f"Saved metadata to: {metadata_file}")
        print(f"Resume cursor: {next_cursor}")


try:
    # Initialize variables to avoid NameError in exception handlers
    medias = []
    combined_medias = []
    user_info = None
    next_cursor = None
    data_file = None
    metadata_file = None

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

            # Get user info
            user_info = insta_client.user_info(user_id)

            # Generate new output files
            current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
            data_file = f"results/{target_username}_user_posts_{current_date}.json"
            metadata_file = f"results/{target_username}_user_metadata_{current_date}.json"

            # Continue scraping
            new_medias, next_cursor = get_user_medias_paginated(
                client=insta_client,
                user_id=user_id,
                max_posts=max_posts,
                initial_cursor=resume_cursor
            )

            # Merge and dedupe
            existing_ids = {m.get("pk") for m in existing_medias}
            unique_new = [m for m in new_medias if m.get("pk") not in existing_ids]
            combined_medias = existing_medias + unique_new

            print(f"\nNew posts: {len(new_medias)}, Unique: {len(unique_new)}")
            print(f"Total: {len(combined_medias)}")

            save_current_data(
                combined_medias, user_info, next_cursor, target_username,
                data_file, metadata_file, status="completed"
            )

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

        # Check if user exists and is public
        try:
            user_id = insta_client.user_id_from_username(target_username)
            user_info = insta_client.user_info(user_id)

            if user_info.is_private:
                print(f"Error: @{target_username} is a private account")
                sys.exit(1)

            print(f"User ID: {user_id}")
            print(f"Followers: {user_info.follower_count}")
            print(f"Posts: {user_info.media_count}")
            print("-" * 40)

        except UserNotFound:
            print(f"Error: User @{target_username} not found")
            sys.exit(1)

        # Generate output files
        current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        data_file = f"results/{target_username}_user_posts_{current_date}.json"
        metadata_file = f"results/{target_username}_user_metadata_{current_date}.json"

        # Scrape
        medias, next_cursor = get_user_medias_paginated(
            client=insta_client,
            user_id=user_id,
            max_posts=max_posts,
            initial_cursor=None
        )

        save_current_data(
            medias, user_info, next_cursor, target_username,
            data_file, metadata_file, status="completed"
        )

        print(f"\nDone! Scraped {len(medias)} posts from @{target_username}")

except ChallengeRequired:
    print("\n[CHALLENGE] Instagram requires verification!")
    print("Recommendations:")
    print("  1. Log into Instagram on your phone")
    print("  2. Complete any verification prompts")
    print("  3. Wait 1-2 hours before retrying")
    print("  4. Reduce max_posts to 300 or lower")
    if 'medias' in locals() or 'combined_medias' in locals():
        data = combined_medias if 'combined_medias' in locals() else medias
        if user_info and data_file:
            save_current_data(data, user_info, next_cursor, target_username, data_file, metadata_file, status="challenge_required")
    sys.exit(1)

except LoginRequired:
    print("\n[LOGIN] Session expired or invalid!")
    print("Try deleting session file and re-running")
    if 'medias' in locals() or 'combined_medias' in locals():
        data = combined_medias if 'combined_medias' in locals() else medias
        if user_info and data_file:
            save_current_data(data, user_info, next_cursor, target_username, data_file, metadata_file, status="login_required")
    sys.exit(1)

except PrivateError:
    print(f"\n[PRIVATE] Cannot access @{target_username} - private account")
    sys.exit(1)

except KeyboardInterrupt:
    print("\n[INTERRUPTED] Saving progress...")
    if 'medias' in locals() or 'combined_medias' in locals():
        data = combined_medias if 'combined_medias' in locals() else medias
        if user_info and data_file:
            save_current_data(data, user_info, next_cursor, target_username, data_file, metadata_file, status="interrupted")
    sys.exit(0)

except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}")
    if 'medias' in locals() or 'combined_medias' in locals():
        data = combined_medias if 'combined_medias' in locals() else medias
        if user_info and data_file:
            save_current_data(data, user_info, next_cursor, target_username, data_file, metadata_file, status="error")
    sys.exit(1)
