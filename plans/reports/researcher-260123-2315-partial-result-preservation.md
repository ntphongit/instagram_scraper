# Research Report: Preserving Partial Results During Exceptions in Python Pagination/Scraping

**Research Focus**: Best practices for preserving accumulated data and cursor state when exceptions occur during long-running scraping operations

**Context**: Instagram scraper loses 84 fetched posts + pagination cursor when `ChallengeRequired` exception occurs

**Date**: 2026-01-23 23:15 | **Token Efficient**: Yes | **Concise**: Yes

---

## Executive Summary

**Core Problem**: Function-scoped variables destroyed before exception handler can access them, causing complete data loss.

**Recommended Pattern**: **Instance/Class-level state tracking** with **try-finally preservation** + **checkpoint incremental saves**

**Why This Works**:
- State persists across exception boundaries (instance attributes survive function returns)
- Partial results visible to exception handlers
- Enables true resumability from last checkpoint
- Scales from simple to complex scenarios

---

## 5 Core Patterns Analyzed

### Pattern 1: Instance-Level State Tracking (RECOMMENDED FOR THIS PROJECT)

**Concept**: Store progress in class/object attributes, not function locals.

**Advantages**:
- State survives function exceptions
- Exception handler accesses current state directly
- Simple to implement and debug
- Works with existing code structure

**Disadvantages**:
- Requires some refactoring (function → class method)
- Slightly more memory overhead

**Code Example**:
```python
class InstagramScraper:
    def __init__(self):
        self.medias = []
        self.next_cursor = None
        self.last_successful_cursor = None
        self.chunk_count = 0

    def get_user_medias_paginated(self, client, user_id, max_posts):
        """Pagination with instance-level state tracking"""
        try:
            while len(self.medias) < max_posts:
                self.last_successful_cursor = self.next_cursor

                # This is the risky operation
                chunk, self.next_cursor = client.user_medias_paginated(
                    user_id, amount=24, end_cursor=self.next_cursor
                )

                self.medias.extend(chunk)
                self.chunk_count += 1

        except ChallengeRequired:
            # Exception raised, but self.medias and cursors still accessible
            return  # Let outer handler access self state

    def save_progress(self, path):
        """Save current progress - can be called from exception handler"""
        if self.medias:
            save_to_file(self.medias, path)

        # CRITICAL: Save cursor for resumption even if medias empty
        metadata = {
            'posts_count': len(self.medias),
            'next_cursor': self.next_cursor,
            'chunks_processed': self.chunk_count
        }
        save_metadata(metadata, path)

# Usage
scraper = InstagramScraper()
try:
    scraper.get_user_medias_paginated(client, user_id, max_posts)
    scraper.save_progress('results/normal_completion.json')
except ChallengeRequired:
    scraper.save_progress('results/challenge_checkpoint.json')
```

**Why This Works for Instagram Scraper**:
- Replace `get_user_medias_paginated()` function with class method
- `self.medias` and `self.next_cursor` persist during exception
- Exception handler directly accesses `self.medias` (no need to check `locals()`)
- Cursor always available for resumption
- Minimal code changes to existing exception handlers

---

### Pattern 2: Try-Finally with Cursor Preservation

**Concept**: Guarantee state save before exception propagates.

**Advantages**:
- Simple, works with procedural code
- No class refactoring needed
- Explicit cleanup logic
- Good for one-time saves

**Disadvantages**:
- Requires modifying existing function structure
- Multiple save operations needed (wasteful)
- Still needs outer exception handler for file path access

**Code Example**:
```python
def get_user_medias_paginated(client, user_id, max_posts):
    """Scraping with try-finally state preservation"""
    medias = []
    next_cursor = None
    last_cursor = None  # Track last known good state

    try:
        while len(medias) < max_posts:
            last_cursor = next_cursor  # Save before risky operation

            chunk, next_cursor = client.user_medias_paginated(
                user_id, amount=24, end_cursor=next_cursor
            )
            medias.extend(chunk)

    finally:
        # This ALWAYS runs, even on exception
        # Return partial results to caller
        return medias, last_cursor  # Use last_cursor, not next_cursor

# Problem: Can't use both return and raise
# Solution: Catch and re-raise after return
def get_user_medias_paginated(client, user_id, max_posts):
    medias = []
    next_cursor = None
    exception_to_raise = None

    try:
        while len(medias) < max_posts:
            chunk, next_cursor = client.user_medias_paginated(...)
            medias.extend(chunk)
    except Exception as e:
        exception_to_raise = e  # Capture for re-raise
    finally:
        # Guaranteed to run
        pass  # Caller must handle returned data

    if exception_to_raise:
        raise exception_to_raise

    return medias, next_cursor
```

**When to Use**: Quick fix for existing functions without major refactoring.

---

### Pattern 3: Generator-Based Checkpointing (FOR STREAMING/LARGE DATASETS)

**Concept**: Yield results incrementally, checkpoint state between yields.

**Advantages**:
- Memory efficient (no massive lists)
- Natural checkpoint points at each yield
- Easy to persist between yields
- Perfect for resumable operations

**Disadvantages**:
- More complex to implement
- Not ideal if full dataset needed in memory
- Requires generator state management

**Code Example**:
```python
def paginated_media_generator(client, user_id, max_posts, checkpoint_path=None):
    """Scraping as generator with checkpoint persistence"""
    medias = []
    next_cursor = None

    # Resume from checkpoint if exists
    if checkpoint_path and os.path.exists(checkpoint_path):
        state = json.load(open(checkpoint_path))
        next_cursor = state.get('next_cursor')
        print(f"Resuming from cursor: {next_cursor}")

    try:
        while len(medias) < max_posts:
            chunk, next_cursor = client.user_medias_paginated(
                user_id, amount=24, end_cursor=next_cursor
            )

            for media in chunk:
                medias.append(media)
                yield media  # Yield one result at a time

            # Save checkpoint after each chunk
            if checkpoint_path:
                checkpoint = {
                    'next_cursor': next_cursor,
                    'total_fetched': len(medias)
                }
                with open(checkpoint_path, 'w') as f:
                    json.dump(checkpoint, f)

    except ChallengeRequired:
        # Save checkpoint on exception
        if checkpoint_path:
            checkpoint = {
                'next_cursor': next_cursor,
                'total_fetched': len(medias),
                'interrupted': True
            }
            with open(checkpoint_path, 'w') as f:
                json.dump(checkpoint, f)
        raise

# Usage
for media in paginated_media_generator(client, user_id, 200, 'checkpoint.json'):
    process_media(media)  # Each media processed as it arrives
    # Checkpoint already saved before next chunk
```

**When to Use**: Large-scale scraping where resumability critical + memory efficiency matters.

---

### Pattern 4: Context Manager for Checkpoint Guarantee

**Concept**: Use Python's `with` statement to guarantee state saves.

**Advantages**:
- Pythonic and readable
- __exit__ always called (even on exception)
- Clean separation of concerns
- Ideal for resource management

**Disadvantages**:
- Requires context manager implementation
- Adds abstraction layer
- External resource dependencies

**Code Example**:
```python
from contextlib import contextmanager

class CheckpointedScraper:
    def __init__(self, checkpoint_path):
        self.checkpoint_path = checkpoint_path
        self.medias = []
        self.next_cursor = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # This runs ALWAYS, even on exception
        if exc_type is not None:
            print(f"Exception: {exc_type.__name__}")

        # Save checkpoint
        checkpoint = {
            'medias': len(self.medias),
            'cursor': self.next_cursor,
            'error': exc_type.__name__ if exc_type else None
        }

        with open(self.checkpoint_path, 'w') as f:
            json.dump(checkpoint, f)

        # Return False to propagate exception
        return False  # Don't suppress exception

    def scrape(self, client, user_id, max_posts):
        while len(self.medias) < max_posts:
            chunk, self.next_cursor = client.user_medias_paginated(...)
            self.medias.extend(chunk)

# Usage
with CheckpointedScraper('checkpoint.json') as scraper:
    scraper.scrape(client, user_id, 200)
    # Checkpoint saved automatically on exit (success or exception)
```

**When to Use**: Complex workflows where resource cleanup + state save guaranteed.

---

### Pattern 5: Hybrid Approach - Instance State + Periodic Checkpointing

**Concept**: Combine instance-level tracking + periodic incremental saves.

**Advantages**:
- Resilient to any exception type
- Resume from last checkpoint (not start)
- Balance memory/disk tradeoff
- Production-grade robustness

**Disadvantages**:
- Most complex implementation
- Multiple files on disk
- Merging logic needed on resume

**Code Example**:
```python
class RobustInstagramScraper:
    def __init__(self, checkpoint_dir='checkpoints'):
        self.checkpoint_dir = checkpoint_dir
        os.makedirs(checkpoint_dir, exist_ok=True)

        self.medias = []
        self.next_cursor = None
        self.checkpoint_interval = 24  # Save every 24 posts (1 chunk)
        self.posts_since_checkpoint = 0

    def save_checkpoint(self, reason='periodic'):
        """Save incremental checkpoint"""
        checkpoint_file = os.path.join(
            self.checkpoint_dir,
            f'checkpoint_{len(self.medias)}_posts_{reason}.json'
        )

        data = {
            'posts': self.medias,
            'cursor': self.next_cursor,
            'count': len(self.medias),
            'timestamp': datetime.now().isoformat(),
            'reason': reason
        }

        with open(checkpoint_file, 'w') as f:
            json.dump(data, f)

        self.posts_since_checkpoint = 0
        print(f"Checkpoint saved: {checkpoint_file}")

    def load_latest_checkpoint(self):
        """Restore from latest checkpoint"""
        checkpoints = sorted(glob.glob(
            os.path.join(self.checkpoint_dir, 'checkpoint_*.json')
        ))

        if checkpoints:
            latest = checkpoints[-1]
            with open(latest) as f:
                data = json.load(f)

            self.medias = data.get('posts', [])
            self.next_cursor = data.get('cursor')
            self.posts_since_checkpoint = 0
            print(f"Loaded checkpoint: {latest} ({len(self.medias)} posts)")
            return True

        return False

    def scrape(self, client, user_id, max_posts):
        """Main scraping with periodic checkpointing"""
        try:
            while len(self.medias) < max_posts:
                chunk, self.next_cursor = client.user_medias_paginated(
                    user_id, amount=24, end_cursor=self.next_cursor
                )

                self.medias.extend(chunk)
                self.posts_since_checkpoint += len(chunk)

                # Periodic checkpoint
                if self.posts_since_checkpoint >= self.checkpoint_interval:
                    self.save_checkpoint(reason='periodic')

                time.sleep(random.uniform(30, 60))

        except ChallengeRequired:
            # Save emergency checkpoint
            self.save_checkpoint(reason='challenge_required')
            raise

        except Exception as e:
            # Save emergency checkpoint
            self.save_checkpoint(reason=f'error_{type(e).__name__}')
            raise

        finally:
            # Final checkpoint on success
            self.save_checkpoint(reason='completed')

# Usage
scraper = RobustInstagramScraper()
try:
    scraper.load_latest_checkpoint()  # Resume if exists
    scraper.scrape(client, user_id, 200)
except ChallengeRequired:
    print("Resume from checkpoint after verification")
except Exception as e:
    print(f"Resume from checkpoint: {e}")
```

**When to Use**: Production systems where no data loss acceptable, resumability critical.

---

## Pattern Comparison Matrix

| Aspect | Instance State | Try-Finally | Generator | Context Manager | Hybrid |
|--------|----------------|-------------|-----------|-----------------|--------|
| **Implementation Effort** | Low-Medium | Low | Medium-High | Medium | High |
| **Refactoring Required** | Medium | Low | High | Medium | High |
| **Exception Safety** | Excellent | Good | Excellent | Excellent | Excellent |
| **Memory Efficiency** | Good | Good | Excellent | Good | Good |
| **Resumability** | Manual | Manual | Native | Manual | Automatic |
| **Code Complexity** | Simple | Simple | Complex | Medium | Complex |
| **Production Ready** | Yes | Yes* | Yes | Yes | Yes |
| **Instagram Scraper Fit** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |

\* = Requires manual state extraction in exception handlers

---

## Instagram Scraper: Specific Recommendations

### Immediate Fix (Pattern 1: Instance State)

**Rationale**:
- Minimal refactoring needed
- Works with existing exception handlers
- Cursor always accessible
- Proven resilience

**Implementation Steps**:
1. Convert `get_user_medias_paginated()` from function to class method
2. Move `medias`, `next_cursor` to instance attributes
3. Update exception handlers to access `self.medias` and `self.next_cursor`
4. No changes to file save logic

**Code Location Changes**:
```python
# Before (function-based)
medias = []
next_cursor = None

def get_user_medias_paginated(client, user_id, max_posts):
    global medias, next_cursor  # Fragile
    ...

# After (class-based)
class InstagramScraper:
    def __init__(self):
        self.medias = []
        self.next_cursor = None

    def get_user_medias_paginated(self, client, user_id, max_posts):
        # self.medias and self.next_cursor always accessible
        ...
```

### Long-term Enhancement (Pattern 5: Hybrid)

**Phase 2 Recommendation**:
- Implement periodic checkpointing (every 24 posts)
- Store checkpoints in `results/checkpoints/` directory
- Auto-resume from latest checkpoint on restart
- True progressive saves, not all-or-nothing

---

## Key Findings from Research

### Python Exception Handling Best Practices

1. **State Access During Exception**: Exception handlers run in same scope as try block, but local variables are destroyed when function returns. Instance attributes survive.

2. **Try-Finally Guarantees**: Finally block ALWAYS executes, but only after normal/exception control flow. Useful for cleanup, not for returning partial results.

3. **Generator Checkpointing**: Python generators can be paused/resumed, making them ideal for streaming scraping. Each yield is a natural checkpoint.

4. **Context Manager Pattern**: `__exit__` method always called (except if `__init__`/`__enter__` fail), ensuring state save even on exception.

### Web Scraping Pagination Best Practices

1. **Cursor Persistence**: Critical for resumability. Save after each successful chunk.

2. **Partial Result Caching**: Modern scrapers (e.g., checkpoints library) save intermediate results to enable continuation on failure.

3. **Incremental Saves**: Better than all-or-nothing saves. Enables finer-grained resume points.

4. **Deduplication Tracking**: Keep set of processed IDs in memory to avoid duplicates on resume.

### Data Pipeline Checkpointing Patterns

1. **Checkpoint After Each Step**: Enables resume from any point, not just beginning.

2. **Timestamp Tracking**: Include scrape timestamp in checkpoint for debugging/ordering.

3. **State Metadata**: Store not just data but scraping metadata (chunks processed, cursor, timestamp).

4. **Recovery Strategy**: Decide upfront if resuming means skip earlier checkpoints or merge results.

---

## Critical Insights from Current Implementation

**Current Problem** (from debugging report):
- `get_user_medias_paginated()` stores cursor locally
- ChallengeRequired exception raised inside function
- Cursor lost because function doesn't return
- Exception handler cannot access local variable `next_cursor`

**Why Instance State Fixes This**:
- `self.next_cursor` persists at instance level
- Exception doesn't destroy instance attributes
- Exception handler accesses `self.next_cursor` directly
- No need to check `if 'next_cursor' in locals()`

---

## Trade-off Analysis

### Instance State vs. Try-Finally
- **Instance State**: Better for complex scrapers, cleaner exception handlers
- **Try-Finally**: Better for simple, one-off scripts, less refactoring

### Generator vs. Instance State
- **Generator**: Better for memory efficiency, natural checkpoints
- **Instance State**: Better for API like instagrapi that returns chunks

### Periodic Checkpoints vs. Per-Chunk Saves
- **Periodic**: Good for scraping where chunks slow (rate limited)
- **Per-Chunk**: Better where every chunk matters (expensive API)

---

## Recommended Solution for Instagram Scraper

**Short-term (Next Implementation)**:
1. Use **Pattern 1: Instance-Level State Tracking**
2. Refactor to `InstagramScraper` class
3. Move exception handlers inside class
4. No file structure changes

**Medium-term (Phase 2)**:
1. Add incremental checkpointing
2. Save every 24 posts to `results/checkpoints/`
3. Auto-resume on restart
4. Clean up old checkpoints

**Long-term (Production Hardening)**:
1. Implement **Pattern 5: Hybrid Approach**
2. Full resumability from any interruption
3. Checkpoint metadata for debugging
4. Parallel checkpoint cleanup

---

## Code Quality Guidelines

From project standards:
- YAGNI: Don't implement full hybrid now, start with instance state
- KISS: Instance state pattern is simplest that works
- DRY: No duplicate checkpoint logic, centralize in class method

---

## Unresolved Questions

1. **Can `user_info` fetch raise ChallengeRequired?** (Line 290) - May need guard earlier
2. **Should automatic retry follow challenge?** - Exponential backoff + wait time consideration
3. **Do LoginRequired/PrivateError have same scope issue?** - Should review all exception handlers
4. **Should partial medias save to separate file?** - Current design assumes full or nothing
5. **What's acceptable checkpoint frequency?** - Every chunk? Every N posts? Trade memory vs. disk I/O

---

## Sources

Research compiled from:
- [How to Handle Web Scraping Pagination in Python](https://decodo.com/blog/web-scraping-pagination)
- [Exception Handling Strategies for Robust Web Scraping in Python](https://scrapingant.com/blog/python-exception-handling)
- [Python Context Managers with Real Python](https://realpython.com/python-with-statement/)
- [Python Checkpointing Patterns](https://github.com/a-rahimi/python-checkpointing)
- [Generator-Based Resumable Streams](https://airbyte.readthedocs.io/en/latest/connector-development/cdk-python/resumable-full-refresh-stream/)
- [Checkpointing in ETL Pipelines](https://www.palantir.com/docs/foundry/pipeline-builder/management-checkpoints/)
- [Python Generators for Web Scraping](https://www.trickster.dev/post/understanding-python-generators-for-scraping-and-automation/)
- [Partial Result Caching Libraries](https://github.com/ResidentMario/checkpoints)
