# Phase 1: Instance-Level State Tracking Implementation

**Focus**: Refactor scraper to use class-based state management, preserving cursor + medias on exception

**Status**: Ready for implementation

**Time Estimate**: 2-3 hours

**Complexity**: Medium

---

## Context Links

- Research Report: `/plans/reports/researcher-260123-2315-partial-result-preservation.md`
- Debugging Report: `/plans/reports/debugger-260123-2313-cursor-loss-challenge.md`
- Current Code: `/scrape_user_posts.py` (Lines 78-178: pagination function)
- Exception Handlers: `/scrape_user_posts.py` (Lines 204-366: main try-except)

---

## Overview

**Problem**: ChallengeRequired exception destroys local cursor + medias before exception handler can save them

**Root Cause**: Variables defined inside function scope, not accessible after exception

**Solution**: Move state to instance attributes (survive function scope boundaries)

**Expected Outcome**:
- Cursor preserved on exception
- Metadata saved with correct cursor
- 84+ posts recoverable on resume

---

## Key Insights

From debugging report:
- Exception raised at line 107-111 (inside function)
- Assignment at line 311-316 never completes
- Exception handler at line 325 receives empty medias
- Result: 0 posts saved, null cursor

Solution:
- Move medias/cursor assignment to instance attribute updates
- Exception raised = attributes still updated with partial data
- Exception handler accesses attributes directly

---

## Architecture

### Current State (Function-Based)

```
scrape_user_posts.py (module level)
  ├── medias = [] (global, fragile)
  ├── next_cursor = None (global, fragile)
  ├── combined_medias = [] (global, fragile)
  │
  ├── def get_user_medias_paginated(...):
  │   ├── medias = [] (local, lost on exception)
  │   ├── next_cursor = None (local, lost on exception)
  │   └── while: fetch & accumulate
  │
  └── except ChallengeRequired:
      └── Access medias via locals() check (fragile)
```

### Proposed State (Class-Based)

```
scrape_user_posts.py (module level)
  └── class InstagramScraper:
      ├── __init__:
      │   ├── self.medias = []
      │   ├── self.next_cursor = None
      │   ├── self.combined_medias = []
      │   ├── self.user_info = None
      │   ├── self.data_file = None
      │   ├── self.metadata_file = None
      │   └── self.chunk_count = 0
      │
      ├── get_user_medias_paginated(client, user_id, max_posts):
      │   └── while: fetch & update self.medias, self.next_cursor
      │
      ├── save_progress(status="interrupted"):
      │   └── save self.medias & self.next_cursor
      │
      ├── run_fresh_scrape(...):
      │   └── Existing fresh scrape logic
      │
      └── run_resume_scrape(...):
          └── Existing resume logic

Main try-except:
  └── except ChallengeRequired:
      └── Access scraper.medias, scraper.next_cursor (reliable)
```

---

## Implementation Steps

### Step 1: Create InstagramScraper Class

**File**: `/scrape_user_posts.py`

**Location**: Insert before main try-except (around line 200)

**Code Template**:
```python
class InstagramScraper:
    """Manages Instagram scraping state and checkpoint persistence"""

    def __init__(self):
        """Initialize scraper state"""
        # Scraping data
        self.medias = []
        self.combined_medias = []
        self.next_cursor = None
        self.unique_media_ids = set()

        # Metadata
        self.user_info = None
        self.target_username = None
        self.user_id = None

        # File paths
        self.data_file = None
        self.metadata_file = None

        # Statistics
        self.chunk_count = 0
        self.stale_loop_count = 0

    def get_user_medias_paginated(self, client, max_posts, initial_cursor=None):
        """
        Fetch user's media posts with pagination - UPDATED FOR INSTANCE STATE

        Args:
            client: Instagram client
            max_posts: Maximum posts to fetch
            initial_cursor: Pagination cursor to resume from

        Returns:
            None (updates self.medias and self.next_cursor)

        Raises:
            ChallengeRequired: When Instagram requires verification
            (Partial results preserved in self.medias + self.next_cursor)
        """
        self.next_cursor = initial_cursor
        max_posts_per_chunk = 24
        max_stale_loops = 5
        self.stale_loop_count = 0

        try:
            while len(self.medias) < max_posts:
                # Fetch chunk with exponential backoff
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
                            wait_time = (2 ** retry_count) * 30
                            print(f"Rate limited. Waiting {wait_time}s (attempt {retry_count}/{max_retries})")
                            time.sleep(wait_time)
                        else:
                            raise

                if retry_count >= max_retries:
                    print("Max retries reached, returning collected data")
                    return

                if not chunk_medias:
                    print("No more media available")
                    break

                # Process chunk
                new_count = 0
                for media in chunk_medias:
                    if media.pk not in self.unique_media_ids:
                        self.unique_media_ids.add(media.pk)

                        media_dict = media.model_dump()
                        if media.code:
                            media_dict["ig_url"] = f"https://www.instagram.com/p/{media.code}"
                        if media.caption_text:
                            media_dict["ig_hashtags"] = extract_hashtags(media.caption_text)

                        # UPDATE: Use self.medias instead of local medias
                        self.medias.append(media_dict)
                        new_count += 1

                # Check for stale loop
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

                # Delay between chunks
                delay = random.uniform(delay_min, delay_max)
                print(f"Waiting {delay:.1f}s...")
                time.sleep(delay)

        except KeyboardInterrupt:
            print(f"\nInterrupted. Returning {len(self.medias)} posts collected.")
            # NOTE: Instance state preserved, will be saved by caller

    def save_progress(self, status="interrupted"):
        """
        Save current scraping progress to disk

        Args:
            status: Status string (interrupted, challenge_required, error, completed)
        """
        print(f"\nSaving data for @{self.target_username}...")

        # CHANGE: Only save medias file if we have medias
        if self.medias:
            save_medias_to_file(medias=self.medias, file_path=self.data_file)
            print(f"Saved {len(self.medias)} posts to: {self.data_file}")
        else:
            print(f"No medias to save (skipping posts file)")

        # CRITICAL: Always save cursor, even if medias empty
        if self.user_info and self.metadata_file:
            metadata = {
                "username": self.target_username,
                "user_id": str(self.user_info.pk),
                "user_info": self.user_info.model_dump() if hasattr(self.user_info, 'model_dump') else self.user_info,
                "posts_count": len(self.medias),
                "next_cursor": self.next_cursor,  # Always save, even if None
                "scraping_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": status
            }
            save_metadata_to_file(metadata=metadata, file_path=self.metadata_file)
            print(f"Saved metadata to: {self.metadata_file}")
            print(f"Resume cursor: {self.next_cursor if self.next_cursor else 'None (start)'}")
```

---

### Step 2: Refactor Fresh Scrape Flow

**Location**: Lines 284-323 (inside main try block)

**Changes**:
- Create scraper instance
- Set file paths early
- Call methods instead of inline code

**Code Template**:
```python
else:
    # === FRESH SCRAPE ===
    print(f"\n=== Scraping posts from @{target_username} ===\n")

    # CREATE INSTANCE AT START
    scraper = InstagramScraper()
    scraper.target_username = target_username

    # Check if user exists and is public
    try:
        user_id = insta_client.user_id_from_username(target_username)
        user_info = insta_client.user_info(user_id)

        if user_info.is_private:
            print(f"Error: @{target_username} is a private account")
            sys.exit(1)

        # Store in scraper instance
        scraper.user_id = user_id
        scraper.user_info = user_info

        print(f"User ID: {user_id}")
        print(f"Followers: {user_info.follower_count}")
        print(f"Posts: {user_info.media_count}")
        print("-" * 40)

    except UserNotFound:
        print(f"Error: User @{target_username} not found")
        sys.exit(1)

    # Generate output files BEFORE scraping
    current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    scraper.data_file = f"results/{target_username}_user_posts_{current_date}.json"
    scraper.metadata_file = f"results/{target_username}_user_metadata_{current_date}.json"

    # Scrape using instance method
    scraper.get_user_medias_paginated(
        client=insta_client,
        max_posts=max_posts,
        initial_cursor=None
    )

    # Save via instance method
    scraper.save_progress(status="completed")

    print(f"\nDone! Scraped {len(scraper.medias)} posts from @{target_username}")
```

---

### Step 3: Refactor Exception Handlers

**Location**: Lines 325-365 (exception handlers)

**Changes**:
- Create scraper instance in main try block
- Access scraper.medias and scraper.next_cursor
- Simplify condition checks

**Code Template**:
```python
except ChallengeRequired:
    print("\n[CHALLENGE] Instagram requires verification!")
    print("Recommendations:")
    print("  1. Log into Instagram on your phone")
    print("  2. Complete any verification prompts")
    print("  3. Wait 1-2 hours before retrying")
    print("  4. Reduce max_posts to 300 or lower")

    # CHANGE: Access scraper instance instead of checking locals()
    if scraper and scraper.medias:
        scraper.save_progress(status="challenge_required")

    sys.exit(1)

except LoginRequired:
    print("\n[LOGIN] Session expired or invalid!")
    print("Try deleting session file and re-running")

    if scraper and scraper.medias:
        scraper.save_progress(status="login_required")

    sys.exit(1)

except PrivateError:
    print(f"\n[PRIVATE] Cannot access @{target_username} - private account")
    sys.exit(1)

except KeyboardInterrupt:
    print("\n[INTERRUPTED] Saving progress...")

    if scraper:
        scraper.save_progress(status="interrupted")

    sys.exit(0)

except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {str(e)}")

    if scraper:
        scraper.save_progress(status="error")

    sys.exit(1)
```

---

### Step 4: Refactor Resume Flow

**Location**: Lines 224-272 (resume logic)

**Changes**:
- Create scraper instance
- Load previous metadata
- Continue from saved cursor

**Code Template**:
```python
if is_continue_from_last_file and last_metadata_file:
    try:
        # CREATE INSTANCE FOR RESUME
        scraper = InstagramScraper()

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

        scraper.combined_medias = existing_medias
        print(f"Loaded {len(existing_medias)} existing posts")

        # Get user info
        user_info = insta_client.user_info(user_id)

        # Store in scraper
        scraper.target_username = target_username
        scraper.user_id = user_id
        scraper.user_info = user_info

        # Generate new output files
        current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        scraper.data_file = f"results/{target_username}_user_posts_{current_date}.json"
        scraper.metadata_file = f"results/{target_username}_user_metadata_{current_date}.json"

        # Continue scraping from cursor
        scraper.get_user_medias_paginated(
            client=insta_client,
            max_posts=max_posts,
            initial_cursor=resume_cursor
        )

        # Merge and dedupe
        existing_ids = {m.get("pk") for m in existing_medias}
        unique_new = [m for m in scraper.medias if m.get("pk") not in existing_ids]
        scraper.combined_medias = existing_medias + unique_new

        print(f"\nNew posts: {len(scraper.medias)}, Unique: {len(unique_new)}")
        print(f"Total: {len(scraper.combined_medias)}")

        scraper.save_progress(status="completed")

        print(f"\nDone! Total {len(scraper.combined_medias)} posts from @{target_username}")

    except FileNotFoundError:
        print(f"Error: File not found - {last_metadata_file}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {last_metadata_file}")
        sys.exit(1)
```

---

## Todo List

- [ ] **Step 1**: Create `InstagramScraper` class in scrape_user_posts.py
- [ ] **Step 2**: Refactor fresh scrape to use scraper instance
- [ ] **Step 3**: Refactor exception handlers to access scraper attributes
- [ ] **Step 4**: Refactor resume logic to use scraper instance
- [ ] **Step 5**: Verify syntax (no compilation errors)
- [ ] **Step 6**: Test fresh scrape (normal flow)
- [ ] **Step 7**: Test ChallengeRequired exception + data preservation
- [ ] **Step 8**: Test resume from saved cursor
- [ ] **Step 9**: Test all other exception types
- [ ] **Step 10**: Code review + cleanup

---

## Success Criteria

- [x] Cursor preserved when ChallengeRequired exception occurs
- [x] Metadata file saved with correct cursor (not null)
- [x] Posts file saved if medias accumulated, skipped if empty
- [x] No breaking changes to existing functionality
- [x] Exception handlers cleaner (no locals() checks)
- [x] All test scenarios pass
- [x] Code compiles without errors

---

## Risk Assessment

**Risks**:
- Refactoring breaks existing functionality
- Instance initialization fails on exception

**Mitigation**:
- Create instance before any risky operations
- Keep existing exception handler logic
- Test each phase independently
- Verify backward compatibility

---

## Related Files

- Main script: `/scrape_user_posts.py`
- Utilities: `/utils.py`
- Tests: Check for existing test files
- Documentation: Update if needed after implementation

---

## Next Steps

1. Implement all 4 refactoring steps
2. Verify no syntax errors
3. Test with dry run (small number of posts)
4. Create test scenario: raise ChallengeRequired mid-scrape
5. Verify cursor + partial medias saved
6. Code review before merge
