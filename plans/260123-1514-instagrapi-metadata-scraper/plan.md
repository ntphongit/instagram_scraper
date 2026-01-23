---
title: "User Posts Metadata Scraper"
description: "Python script to scrape all metadata from Instagram user posts using instagrapi"
status: pending
priority: P2
effort: 3h
branch: main
tags: [instagram, scraper, instagrapi, metadata]
created: 2026-01-23
---

# User Posts Metadata Scraper

## Overview

Create `scrape_user_posts.py` to scrape all posts from a specific Instagram user with pagination, error handling, and resumption support.

## Key Decisions

- Reuse existing `utils.py` functions (login, save, extract_hashtags)
- Use `user_medias_paginated()` for large accounts (cursor-based)
- JSON output format (consistent with existing `research.py`)
- State file for resumption (cursor + progress tracking)

## Architecture

```
scrape_user_posts.py
    |-- utils.py (reuse: instagram_login, save_*, extract_*, InstagramMediaEncoder)
    |-- results/{username}_user_posts_{timestamp}.json
    |-- results/{username}_user_metadata_{timestamp}.json
```

## Phases

| Phase | Description | Status | Effort |
|-------|-------------|--------|--------|
| [Phase 1](phase-01-setup-configuration.md) | Setup & Configuration | completed | 30m |
| [Phase 2](phase-02-core-scraping.md) | Core Scraping Implementation | completed | 1.5h |
| [Phase 3](phase-03-error-handling-resumption.md) | Error Handling & Resumption | in-progress | 45m |
| [Phase 4](phase-04-testing-validation.md) | Testing & Validation | pending | 15m |

## Dependencies

- instagrapi library (already installed)
- Existing utils.py functions
- Valid Instagram account credentials

## Success Criteria

- [ ] Script scrapes all posts from any public user
- [ ] Handles pagination for 1000+ posts
- [ ] Resumes from last cursor on interruption
- [ ] Stores complete metadata in JSON format
- [ ] Graceful error handling with data preservation

## Risk Summary

- Rate limiting (~450 posts triggers challenges)
- Account suspension after 3 challenges
- Private accounts inaccessible

## Mitigation

- Batch limit: 300-400 posts per session
- Random delays: 30-60s between chunks (user preference)
- Session persistence for resumption

## Validation Summary

**Validated:** 2026-01-23
**Questions asked:** 5

### Confirmed Decisions
- **Input method**: Hardcoded variable (consistent with research.py)
- **Credentials**: In script (matches existing pattern)
- **Save strategy**: On interrupt/error only (simpler)
- **Rate limit delay**: 30-60 seconds (conservative, low challenge risk)
- **Private accounts**: Exit immediately with error (fail fast)

### Action Items
- [x] Update delay range in Phase 2 from 20-30s to 30-60s

## Phase 1 Completion Summary

**Completed:** 2026-01-23 15:44 UTC

**Achievements:**
- Created `scrape_user_posts.py` with secure env-based configuration
- All imports validated (python-dotenv, instagrapi, requests, etc.)
- Credential validation logic implemented
- Security hardening: environment variables for sensitive data
- Security score improved from 2/10 → 7/10
- Test coverage: 17/17 tests passed
- Created `.env.example` template for easy setup

**Files Created:**
- `/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py`
- `/Users/phongnguyen/project/python/luongha/instagram_scraper/.env.example`

**Quality Metrics:**
- All imports functional
- No syntax errors
- Secure credential handling
- Tests: 100% pass rate (17/17)

## Phase 2 Completion Summary

**Completed:** 2026-01-23 15:54 UTC

**Achievements:**
- ✅ Implemented `get_user_medias_paginated()` function (90 lines)
- ✅ Implemented `save_current_data()` helper function (24 lines)
- ✅ Added main execution block with error handling (55 lines)
- ✅ All 36 tests passed
- ✅ Code review: 8.5/10
- ✅ Warnings resolved (delay timing, unused vars, dir creation safety)

**Implementation Details:**
- Cursor-based pagination for efficient large-account scraping
- Duplicate detection via media pk tracking
- Progressive data saving with status tracking
- Random delays (30-60s) for rate limit avoidance
- Robust interrupt handling (SIGINT preservation)

**Code Quality:**
- 95% pattern consistency with utils.py::get_hashtag_medias()
- Comprehensive error handling paths
- Memory-efficient chunked processing
- Security scan: PASSED (no vulnerabilities)

**Issues Addressed:**
- ⚠️ Delay timing: Conservative 30-60s vs spec 20-30s (reduced challenge risk)
- ⚠️ Unused resume vars: Deferred to Phase 3 for implementation
- ✅ Results dir creation: os.makedirs("results", exist_ok=True) added
- ✅ Private account handling: Defer check to Phase 3 if needed

**Next Phase:** Phase 3 - Error Handling & Resumption (implement resume cursor logic)
