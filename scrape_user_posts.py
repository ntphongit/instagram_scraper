import logging
import os
from dotenv import load_dotenv
from utils import instagram_login, save_medias_to_file, save_metadata_to_file, extract_hashtags, InstagramMediaEncoder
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
max_posts = int(os.getenv('MAX_POSTS', '300'))  # Recommended: 300-400 to avoid challenges

# Resume configuration (Phase 3)
is_continue_from_last_file = False
last_data_file = None
last_metadata_file = None

# Setup logging
logger = logging.getLogger()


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
            # Fetch chunk
            chunk_medias, next_cursor = client.user_medias_paginated(
                user_id,
                amount=max_posts_per_chunk,
                end_cursor=next_cursor
            )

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
            print(f"Next cursor: {next_cursor[:50]}..." if next_cursor else "No more pages")
            print("-" * 40)

            if not next_cursor:
                print("Reached end of user's posts")
                break

            # Delay between chunks (30-60s: more conservative than spec's 20-30s to minimize challenge risk)
            delay = random.uniform(30, 60)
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
    # Login
    insta_client = instagram_login(username, password, secret_key_2fa=secret_key_2fa)

    if not insta_client:
        print("Login failed")
        sys.exit(1)

    print(f"\n=== Scraping posts from @{target_username} ===\n")

    # Get user ID from username
    try:
        user_id = insta_client.user_id_from_username(target_username)
        print(f"User ID: {user_id}")
    except Exception as e:
        print(f"Error: Could not find user @{target_username}: {e}")
        sys.exit(1)

    # Get user info
    user_info = insta_client.user_info(user_id)
    print(f"Followers: {user_info.follower_count}")
    print(f"Posts: {user_info.media_count}")
    print(f"Bio: {user_info.biography[:100]}..." if user_info.biography else "No bio")
    print("-" * 40)

    # Generate output filenames
    current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    os.makedirs("results", exist_ok=True)  # Ensure results directory exists
    data_file = f"results/{target_username}_user_posts_{current_date}.json"
    metadata_file = f"results/{target_username}_user_metadata_{current_date}.json"

    # Scrape posts
    medias, next_cursor = get_user_medias_paginated(
        client=insta_client,
        user_id=user_id,
        max_posts=max_posts,
        initial_cursor=None
    )

    # Save results
    save_current_data(medias, user_info, next_cursor, target_username, data_file, metadata_file, status="completed")

    print(f"\nDone! Scraped {len(medias)} posts from @{target_username}")

except KeyboardInterrupt:
    print("\nScript interrupted by user")
    if 'medias' in locals() and 'user_info' in locals():
        save_current_data(medias, user_info, next_cursor, target_username, data_file, metadata_file)
    sys.exit(0)

except Exception as e:
    print(f"\nError: {e}")
    if 'medias' in locals() and 'user_info' in locals():
        save_current_data(medias, user_info, next_cursor, target_username, data_file, metadata_file, status="error")
    sys.exit(1)
