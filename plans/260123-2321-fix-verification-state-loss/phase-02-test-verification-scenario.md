# Phase 2: Test Verification Scenario

**Status**: pending
**Effort**: 20min
**Priority**: High
**Depends On**: Phase 1

---

## Context Links

- Implementation: `./phase-01-instance-state-refactoring.md`
- Target File: `/scrape_user_posts.py`
- Test Files: `/test_proxy_support.py` (reference pattern)

---

## Overview

Verify ChallengeRequired exception preserves state. Test both simulated and real scenarios.

---

## Test Scenarios

### Scenario 1: Simulated ChallengeRequired

**Purpose**: Verify exception handler saves partial data

**Method**: Inject mock raise after N posts fetched

```python
# Temporary test code in get_user_medias_paginated
if len(self.medias) >= 50:  # After 50 posts
    raise ChallengeRequired("Simulated for testing")
```

**Expected**:
- Metadata file created with `status: "challenge_required"`
- `posts_count` = 50 (or however many accumulated)
- `next_cursor` = valid cursor string (not null)
- Posts file created with 50 posts

### Scenario 2: Resume from Saved Cursor

**Purpose**: Verify saved cursor enables resume

**Method**:
1. Run Scenario 1 (creates partial data)
2. Set `is_continue_from_last_file = True`
3. Set `last_metadata_file` to saved metadata path
4. Run scraper again

**Expected**:
- Resumes from saved cursor (not from start)
- New posts appended to existing
- Final count > original 50 posts

### Scenario 3: Real ChallengeRequired (Optional)

**Purpose**: Verify in production conditions

**Method**:
- Set high `MAX_POSTS=500`
- Use account that triggers challenges
- Observe behavior when challenge occurs

**Expected**: Same as Scenario 1

---

## Verification Checklist

Run after implementation:

```bash
# 1. Syntax check
python -m py_compile scrape_user_posts.py

# 2. Normal fresh scrape (small)
MAX_POSTS=24 python scrape_user_posts.py

# 3. Check output files
ls -la results/

# 4. Verify metadata format
cat results/*_metadata_*.json | python -m json.tool
```

---

## Todo List

- [ ] Run syntax check
- [ ] Test fresh scrape (normal flow)
- [ ] Test simulated ChallengeRequired (inject raise)
- [ ] Verify metadata has correct cursor
- [ ] Verify posts file has accumulated posts
- [ ] Test resume from saved cursor
- [ ] Remove test injection code
- [ ] Final fresh scrape test

---

## Success Criteria

- [ ] Simulated ChallengeRequired saves partial data
- [ ] Metadata `next_cursor` is valid (not null)
- [ ] Metadata `posts_count` matches actual posts
- [ ] Resume scrape continues from cursor
- [ ] No regression in normal scraping flow
