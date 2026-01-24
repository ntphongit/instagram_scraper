# Implementation Plan: Preserving Partial Results on Exception

**Goal**: Fix data loss when ChallengeRequired exception occurs during scraping

**Problem**: 84 posts + pagination cursor lost when exception raised inside `get_user_medias_paginated()` function

**Solution**: Instance-level state tracking (Pattern 1) + optional periodic checkpointing (Pattern 5 for Phase 2)

**Status**: Research Complete → Ready for Implementation Planning

---

## Overview

| Item | Value |
|------|-------|
| **Priority** | Critical (data loss) |
| **Complexity** | Medium |
| **Implementation Time** | 2-3 hours |
| **Risk Level** | Low (backward compatible) |
| **Testing Effort** | Medium (new exception scenarios) |

---

## Phases

### Phase 1: Instance-Level State Tracking (Immediate)
**Goal**: Make cursor + medias accessible to exception handlers

**Status**: Ready to implement

**Key Changes**:
- Convert `get_user_medias_paginated()` from function to method
- Create `InstagramScraperState` class to hold state
- Update exception handlers to access instance attributes
- Add safety check: skip media file if empty, always save cursor

**Files to Modify**:
- `scrape_user_posts.py` (main refactoring)
- `utils.py` (if needed for helper functions)

**Success Criteria**:
- Cursor preserved on ChallengeRequired exception
- Metadata saved with correct cursor for resume
- All test scenarios pass

---

### Phase 2: Periodic Checkpointing (Future)
**Goal**: Enable resume from any checkpoint, not just start

**Status**: Design complete, implementation deferred

**Key Changes**:
- Save checkpoint every 24 posts (per chunk)
- Auto-load latest checkpoint on startup
- Merge results with deduplication

**When**: After Phase 1 verified in production

---

## Recommended Pattern Details

**Pattern**: Instance-Level State Tracking

**Why for Instagram Scraper**:
1. ✅ Minimal refactoring (function → method)
2. ✅ Works with existing exception handlers
3. ✅ Cursor always accessible to handlers
4. ✅ No external dependencies
5. ✅ Proven pattern (Scrapy-like architecture)

**Implementation Approach**:
```
Old Structure:
  scrape_user_posts.py (script, function-based)
  exception handlers at bottom

New Structure:
  scrape_user_posts.py (script, class-based)
  class InstagramScraper(state management + methods)
  exception handlers access self.medias, self.next_cursor
```

---

## Next Steps

1. **For Planner Agent**: Create detailed phase files with implementation steps
2. **For Developer**: Convert `get_user_medias_paginated()` to class method
3. **For Tester**: Design test scenarios for exception + data preservation
4. **For Code Reviewer**: Review state management pattern vs. existing code

---

## Research Report

Full analysis available: `/plans/reports/researcher-260123-2315-partial-result-preservation.md`

**Key Findings**:
- Instance state survives function exceptions (unlike locals)
- Try-finally insufficient for this scenario
- Generator pattern good but requires major refactoring
- Context manager pattern overcomplicated
- Hybrid approach (instance + periodic checkpoints) ideal long-term
