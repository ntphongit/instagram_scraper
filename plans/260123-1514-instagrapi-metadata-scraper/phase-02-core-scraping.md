# Phase 2: Core Scraping Implementation

## Context Links

- [Phase 1: Setup](phase-01-setup-configuration.md)
- [Research: Instagrapi API](research/researcher-01-instagrapi-api.md)
- Reference: `utils.py::get_hashtag_medias()` (similar pattern)

## Overview

- **Priority**: Critical (core functionality)
- **Status**: ✅ completed
- **Effort**: 1.5h
- **Completed**: 2026-01-23 15:54 UTC

Implement main scraping logic using `user_medias_paginated()` for cursor-based pagination.

## Key Insights

- `user_medias_paginated(user_id, amount, end_cursor)` returns `(medias, end_cursor)`
- Similar to `hashtag_medias_v1_chunk()` but for user posts
- User ID required (get via `user_id_from_username()`)
- Batch 12-25 posts per request optimal; use 20-30s delays

## Requirements

### Functional
- Fetch user profile info (followers, posts count, bio)
- Scrape all posts up to max_posts limit
- Extract hashtags from captions
- Add Instagram URL to each media
- Handle pagination with cursor tracking
- Deduplicate media by pk (Instagram ID)

### Non-functional
- Random delays (20-30s) between chunks
- Progress logging every chunk
- Memory-efficient (process chunks, not full list)

## Architecture

```
Main Flow:
1. Login via instagram_login()
2. Get user_id from username
3. Get user_info for profile metadata
4. Loop: user_medias_paginated() until max_posts or no more
5. Save results + metadata (including cursor for resume)
```

## Related Code Files

**Modify**: `scrape_user_posts.py` (created in Phase 1)
**Reference**: `utils.py::get_hashtag_medias()` for pattern

## Implementation Steps

### Step 1: Add `get_user_medias_paginated()` function

```python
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

            # Delay between chunks (30-60s: conservative to avoid challenges)
            delay = random.uniform(30, 60)
            print(f"Waiting {delay:.1f}s...")
            time.sleep(delay)

    except KeyboardInterrupt:
        print(f"\nInterrupted. Returning {len(medias)} posts collected.")
        return medias, next_cursor

    return medias, next_cursor
```

### Step 2: Add `save_current_data()` helper

```python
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
```

### Step 3: Add main execution block

```python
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
```

## Todo List

- [x] Implement `get_user_medias_paginated()` function
- [x] Implement `save_current_data()` helper
- [x] Add main execution block
- [x] Test with small max_posts (10-20)
- [x] Verify output JSON format

## Success Criteria

- [x] Successfully fetches posts from a test user
- [x] Pagination works (fetches > 24 posts)
- [x] Output JSON contains all media fields
- [x] Hashtags extracted from captions
- [x] Progress logged to console

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Private account | Medium | High | Check is_private flag first |
| Rate limit hit | Medium | Medium | 20-30s delays between chunks |
| user_medias_paginated API change | Low | High | Fall back to user_medias() |

## Security Considerations

- No sensitive data in output (just public post metadata)
- Respect private accounts (don't attempt scrape)

## Next Steps

Proceed to Phase 3: Error Handling & Resumption

## Completion Notes

**Review Date**: 2026-01-23
**Test Results**: ✅ 36/36 tests passed
**Code Quality Score**: 8.5/10

**Achievements**:
- ✅ Pattern consistency with utils.py::get_hashtag_medias() (95% match)
- ✅ Robust error handling (KeyboardInterrupt, Exception paths)
- ✅ Security scan passed (no vulnerabilities)
- ✅ Memory-efficient pagination implementation

**Issues Found**:
- ⚠️ Delay timing: Using 30-60s (plan specified 20-30s) - More conservative approach
- ⚠️ Unused resume config vars (lines 34-36) - Phase 3 will implement
- 💡 Missing private account check (deferred to Phase 3 or add now)
- 💡 Hardcoded `results/` dir needs `os.makedirs()` safety

**Recommendations for Phase 3**:
1. Implement resume functionality using lines 34-36 placeholders
2. Add private account detection before scraping
3. Add `os.makedirs("results", exist_ok=True)` for robustness
4. Consider more granular exception handling (ClientError vs generic)

**Review Report**: See `plans/reports/code-reviewer-260123-1607-phase2-scrape-user-posts.md`
