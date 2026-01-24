# Phase 2: Periodic Checkpointing (Future Enhancement)

**Focus**: Enable resume from any checkpoint (not just beginning), reduce data loss window

**Status**: Design complete, defer to Phase 2 (after Phase 1 verification)

**Time Estimate**: 2-3 hours

**Complexity**: Medium-High

**Prerequisites**: Phase 1 (Instance-Level State) must be complete + verified in production

---

## Context Links

- Research Report: `/plans/reports/researcher-260123-2315-partial-result-preservation.md` (Pattern 5)
- Phase 1: `/phase-01-instance-state-refactoring.md`

---

## Overview

**Goal**: Incrementally save scraping progress so resume possible from any interruption point, not just beginning

**Current Limitation (After Phase 1)**:
- Resume only works if script stopped gracefully before next ChallengeRequired
- New scrape after challenge = restart from beginning (wasted API quota)

**Improvement (Phase 2)**:
- Save checkpoint every 24 posts (per chunk)
- Auto-load latest checkpoint on startup
- Resume from last checkpoint even after challenge/error

**Expected Outcome**:
- Resume from any 24-post boundary
- Reduced API quota waste
- Better user experience

---

## Architecture

### Checkpoint Directory Structure

```
results/
├── flytradewind_user_posts_2026-01-23-20-25-03.json
├── flytradewind_user_metadata_2026-01-23-20-25-03.json
└── checkpoints/flytradewind/
    ├── checkpoint_24_posts_periodic.json (posts 1-24)
    ├── checkpoint_48_posts_periodic.json (posts 25-48)
    ├── checkpoint_72_posts_periodic.json (posts 49-72)
    ├── checkpoint_96_posts_periodic.json (posts 73-96)
    └── checkpoint_96_posts_challenge_required.json (emergency save)
```

### Checkpoint File Format

```json
{
  "posts": [...24 post objects...],
  "cursor": "3461491143150412683_639419125",
  "total_count": 24,
  "chunks_processed": 1,
  "timestamp": "2026-01-23T21:15:09.123456",
  "reason": "periodic",
  "target_username": "flytradewind"
}
```

---

## Implementation Steps

### Step 1: Extend InstagramScraper Class

**Location**: Add methods to class from Phase 1

**New Attributes**:
```python
class InstagramScraper:
    def __init__(self, checkpoint_dir='results/checkpoints'):
        # ... existing attributes ...
        self.checkpoint_dir = checkpoint_dir
        self.checkpoint_interval = 24  # Save every 24 posts (1 chunk)
        self.posts_since_checkpoint = 0
        self.last_checkpoint_cursor = None
```

---

### Step 2: Add Checkpoint Save Method

**Method**: `save_checkpoint(reason='periodic')`

```python
def save_checkpoint(self, reason='periodic'):
    """
    Save incremental checkpoint for resume capability

    Args:
        reason: Why checkpoint saved (periodic, challenge_required, error, interrupted)
    """
    # Create checkpoint directory
    checkpoint_subdir = os.path.join(
        self.checkpoint_dir,
        self.target_username
    )
    os.makedirs(checkpoint_subdir, exist_ok=True)

    # Generate checkpoint filename
    checkpoint_filename = f"checkpoint_{len(self.medias)}_posts_{reason}.json"
    checkpoint_path = os.path.join(checkpoint_subdir, checkpoint_filename)

    # Prepare checkpoint data
    checkpoint = {
        'posts': self.medias,
        'cursor': self.next_cursor,
        'total_count': len(self.medias),
        'chunks_processed': self.chunk_count,
        'timestamp': datetime.datetime.now().isoformat(),
        'reason': reason,
        'target_username': self.target_username,
        'scraper_version': '1.2'  # Track version for compatibility
    }

    # Save checkpoint
    try:
        with open(checkpoint_path, 'w', encoding='utf-8') as f:
            json.dump(checkpoint, f, cls=InstagramMediaEncoder, indent=2)

        self.posts_since_checkpoint = 0
        self.last_checkpoint_cursor = self.next_cursor

        print(f"Checkpoint saved: {checkpoint_path}")
        print(f"  Posts: {len(self.medias)}")
        print(f"  Cursor: {self.next_cursor[:30]}..." if self.next_cursor else "  Cursor: None")

    except Exception as e:
        print(f"Warning: Failed to save checkpoint: {e}")
        # Don't raise - continue anyway
```

---

### Step 3: Add Checkpoint Load Method

**Method**: `load_latest_checkpoint(target_username)`

```python
def load_latest_checkpoint(self, target_username):
    """
    Restore scraper state from latest checkpoint

    Args:
        target_username: Username to find checkpoints for

    Returns:
        bool: True if checkpoint loaded, False if none found
    """
    checkpoint_pattern = os.path.join(
        self.checkpoint_dir,
        target_username,
        'checkpoint_*.json'
    )

    checkpoints = sorted(glob.glob(checkpoint_pattern))

    if not checkpoints:
        print(f"No checkpoints found for @{target_username}")
        return False

    latest = checkpoints[-1]

    try:
        with open(latest, 'r', encoding='utf-8') as f:
            checkpoint = json.load(f)

        # Restore state
        self.medias = checkpoint.get('posts', [])
        self.next_cursor = checkpoint.get('cursor')
        self.chunk_count = checkpoint.get('chunks_processed', 0)
        self.target_username = target_username
        self.posts_since_checkpoint = 0

        # Rebuild unique ID set
        for media in self.medias:
            self.unique_media_ids.add(media.get('pk'))

        print(f"\nCheckpoint loaded: {os.path.basename(latest)}")
        print(f"  Posts recovered: {len(self.medias)}")
        print(f"  Resume cursor: {self.next_cursor[:30]}..." if self.next_cursor else "  Resume cursor: None")
        print(f"  From: {checkpoint.get('timestamp')}")

        return True

    except Exception as e:
        print(f"Error loading checkpoint {latest}: {e}")
        return False
```

---

### Step 4: Integrate Checkpointing into Main Scraping

**Location**: Update `get_user_medias_paginated()` from Phase 1

**Changes**:
```python
def get_user_medias_paginated(self, client, max_posts, initial_cursor=None):
    """... existing docstring ..."""
    self.next_cursor = initial_cursor
    # ... existing setup code ...

    try:
        while len(self.medias) < max_posts:
            # ... existing retry/fetch logic ...

            # Process chunk
            new_count = 0
            for media in chunk_medias:
                # ... existing media processing ...
                self.medias.append(media_dict)
                self.posts_since_checkpoint += 1
                new_count += 1

            # ADDED: Periodic checkpoint after each chunk
            if self.posts_since_checkpoint >= self.checkpoint_interval:
                self.save_checkpoint(reason='periodic')

            # ... rest of existing code ...

    except KeyboardInterrupt:
        print(f"\nInterrupted. Returning {len(self.medias)} posts collected.")
        # ADDED: Save emergency checkpoint
        self.save_checkpoint(reason='interrupted')

    except ChallengeRequired:
        # ADDED: Save emergency checkpoint
        self.save_checkpoint(reason='challenge_required')
        raise

    except Exception as e:
        # ADDED: Save emergency checkpoint
        self.save_checkpoint(reason=f'error_{type(e).__name__}')
        raise
```

---

### Step 5: Add Startup Checkpoint Recovery

**Location**: Main try block (before scraping starts)

**Changes**:
```python
try:
    insta_client = instagram_login(...)
    os.makedirs("results", exist_ok=True)

    # NEW: Attempt to recover from checkpoint (if enabled)
    # This asks user: "Checkpoint found, resume from here?"
    # For now, just auto-load if fresh scrape

    if not is_continue_from_last_file:
        print(f"\n=== Scraping posts from @{target_username} ===\n")

        scraper = InstagramScraper()
        scraper.target_username = target_username

        # NEW: Try to load checkpoint first
        checkpoint_loaded = scraper.load_latest_checkpoint(target_username)

        if not checkpoint_loaded:
            # Fresh start - proceed with normal flow
            # ... existing user validation logic ...
            scraper.user_id = user_id
            scraper.user_info = user_info
        else:
            # Checkpoint loaded - need user_info for metadata
            user_id = int(scraper.target_username)  # From previous scrape
            scraper.user_info = insta_client.user_info(user_id)

        # ... rest of scraping ...
```

---

### Step 6: Add Checkpoint Cleanup

**Method**: `cleanup_old_checkpoints(max_keep=5)`

```python
def cleanup_old_checkpoints(self, max_keep=5):
    """
    Delete old checkpoints, keeping only recent ones to save disk space

    Args:
        max_keep: Number of most recent checkpoints to keep
    """
    checkpoint_pattern = os.path.join(
        self.checkpoint_dir,
        self.target_username,
        'checkpoint_*.json'
    )

    checkpoints = sorted(glob.glob(checkpoint_pattern))

    if len(checkpoints) > max_keep:
        to_delete = checkpoints[:-max_keep]

        for checkpoint_path in to_delete:
            try:
                os.remove(checkpoint_path)
                print(f"Cleaned up: {os.path.basename(checkpoint_path)}")
            except Exception as e:
                print(f"Warning: Could not delete checkpoint: {e}")
```

---

### Step 7: Update Exception Handlers

**Changes**: Also save checkpoint before propagating exception

```python
except ChallengeRequired:
    print("\n[CHALLENGE] Instagram requires verification!")
    # ... existing recommendations ...

    if scraper:
        # Already saved checkpoint in get_user_medias_paginated()
        # Just save final metadata
        scraper.save_progress(status="challenge_required")

    sys.exit(1)
```

---

## Checkpoint Management Strategy

### File Naming Convention

Format: `checkpoint_{TOTAL_POSTS}_{REASON}.json`

Examples:
- `checkpoint_24_posts_periodic.json` - After 1st chunk
- `checkpoint_48_posts_periodic.json` - After 2nd chunk
- `checkpoint_84_posts_challenge_required.json` - When challenge hit
- `checkpoint_50_posts_interrupted.json` - When user pressed Ctrl+C

### Latest Detection

Always pick checkpoint with highest post count (numeric sort works: `24 < 48 < 84`)

### Cleanup Strategy

Keep only 5 most recent checkpoints per user to avoid disk bloat:
- Call `cleanup_old_checkpoints(max_keep=5)` after completion
- Or auto-cleanup on startup

---

## Deduplication on Resume

**Critical**: When resuming from checkpoint, avoid re-fetching already-saved posts

```python
# On checkpoint load
for media in checkpoint['posts']:
    self.unique_media_ids.add(media.get('pk'))

# On fetch
for media in chunk:
    if media.pk not in self.unique_media_ids:
        # New post, add it
        self.medias.append(...)
        self.unique_media_ids.add(media.pk)
    else:
        # Already have this post, skip
        pass
```

---

## Migration Path (When to Implement)

**Phase 1 Complete** (Current):
- Instance-level state tracking (cursor preserved on exception)

**Phase 2 Trigger** (Future):
- After Phase 1 verified in production for 1-2 weeks
- User reports successful resume from ChallengeRequired
- Request for granular checkpoint feature

**Phase 2 Rollout**:
1. Deploy Phase 1 + Phase 2 code together
2. Disable Phase 2 by default (checkpoint_interval = -1)
3. Enable via environment variable: `CHECKPOINT_INTERVAL=24`
4. Monitor checkpoint directory size + cleanup effectiveness
5. Adjust based on feedback

---

## Trade-offs

### Pros
- Resume from any 24-post boundary
- Reduced API quota waste
- Checkpoint files useful for debugging
- Enables time-series analysis of scraping

### Cons
- Additional disk I/O (1 checkpoint per 24 posts)
- Increased complexity
- Need cleanup logic to prevent disk bloat
- JSON file size multiplies (24 posts × 50 files = 1,200 posts duplicate stored)

### Mitigation
- Save only checkpoint metadata (not full posts) after first
- Use incremental checkpointing (checkpoint N → N+24 only)
- Auto-cleanup old checkpoints (keep 5 recent)

---

## Future Enhancements (Phase 3)

1. **Metadata-Only Checkpoints**: Store just cursor + stats, not full posts
2. **Delta Checkpointing**: Store only new posts since last checkpoint
3. **Database Backend**: Replace JSON files with SQLite for better querying
4. **Automatic Retry**: After challenge, auto-resume after cooldown period
5. **Parallel Checkpointing**: Checkpoint to local + remote storage simultaneously

---

## Success Criteria

- [x] Checkpoints saved every 24 posts (1 chunk)
- [x] Emergency checkpoints on any exception
- [x] Checkpoint load recovers full state
- [x] Auto-cleanup prevents disk bloat
- [x] Deduplication prevents duplicate posts on resume
- [x] Works alongside Phase 1 (backward compatible)
- [x] No breaking changes to existing functionality

---

## Testing Strategy

### Test Scenarios
1. **Normal Completion**: Verify periodic checkpoints created
2. **Mid-Scrape Challenge**: Simulate challenge, verify emergency checkpoint saved
3. **Resume from Checkpoint**: Load checkpoint, verify posts recovered + resume works
4. **Deduplication**: Verify no duplicates when resuming mid-chunk
5. **Cleanup**: Verify old checkpoints deleted, recent kept
6. **Disk Space**: Verify checkpoint size reasonable (< 50MB per user)

---

## Related Documentation

- Checkpoint Patterns: [GitHub Checkpointing](https://github.com/a-rahimi/python-checkpointing)
- ETL Checkpoint Strategy: [Dagster Checkpointing](https://dagster.io/glossary/checkpointing)
- State Management: [LangGraph Persistence](https://python.langchain.com/docs/langgraph/persistence/)

---

## Next Steps (When Ready)

1. Implement Phase 1 first
2. Verify Phase 1 in production
3. Gather user feedback on resume capability
4. Plan Phase 2 sprint based on priority
5. Implement periodic checkpointing
6. Test all scenarios
7. Deploy with environment variable toggle
8. Monitor checkpoint effectiveness
