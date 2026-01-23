# Code Review: scrape_user_posts.py (Phase 1, Step 2)

**Reviewed:** /Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py
**Date:** 2026-01-23 15:26
**Scope:** Phase 1 Step 2 - Setup & Configuration

---

## Score: 2/10

**Critical issues:** 2
**Warnings:** 1
**Suggestions:** 2

---

## Critical Issues

### 1. **SECURITY: Hardcoded credentials exposed** (scrape_user_posts.py:11-12)
```python
username = "luubichhauay9467"
password = "d9ampLSIW789"
```
**Impact:** Credentials visible in source code, high risk if committed to git
**Violation:** OWASP A07:2021 - Identification and Authentication Failures
**Fix:** Move to environment variables or config file (excluded from git)

### 2. **SECURITY: Missing exception handling** (scrape_user_posts.py:2)
**Impact:** Imports `UserNotFound`, `ClientError`, `PrivateError` but never catches them
**Issue:** Script will crash ungracefully on these common errors
**Violation:** YAGNI (imports unused exceptions), poor error handling
**Fix:** Add try-except blocks or remove unused imports

---

## Warnings

### 1. **ARCHITECTURE: Inconsistent with research.py pattern** (scrape_user_posts.py:1-28)
**Issue:** File only contains configuration, missing actual implementation
**Expected:** Per phase plan, should have helper functions `get_user_medias_paginated()` and `save_current_data()`
**Context:** research.py has complete implementation with helper functions
**Impact:** Phase 1 incomplete, blocks Phase 2

---

## Suggestions

### 1. **DRY: Configuration pattern duplication**
Both research.py and scrape_user_posts.py repeat same credential config
**Recommendation:** Extract to shared config module or env vars

### 2. **KISS: Import cleanup needed** (scrape_user_posts.py:2-8)
Imports `time`, `random` without usage
Imports exceptions never caught (`UserNotFound`, `ClientError`, `PrivateError`)
**Recommendation:** Remove unused imports

---

## Positive Observations

✓ Syntax valid (py_compile passed)
✓ Follows import structure from research.py
✓ Logging setup correct
✓ Configuration variables clearly documented

---

## Recommended Actions

**Priority 1 (Critical):**
1. **DO NOT COMMIT** this file with hardcoded credentials
2. Move credentials to `.env` file (add to .gitignore)
3. Add exception handling for UserNotFound/ClientError/PrivateError

**Priority 2 (Phase completion):**
4. Add missing helper functions per phase plan
5. Remove unused imports (time, random, unused exceptions)

**Priority 3 (Architecture):**
6. Extract shared config to separate module

---

## Phase Status Update

**Phase 1 - Step 2 Status:** ❌ Incomplete

**Todo List Progress:**
- [x] Create scrape_user_posts.py file
- [x] Add all required imports
- [x] Define configuration variables
- [x] Add logging setup
- [ ] **BLOCKED:** Missing helper functions (get_user_medias_paginated, save_current_data)
- [ ] **BLOCKED:** Security issues must be resolved before Phase 2

**Next Steps:**
1. Fix critical security issues (credentials)
2. Complete helper function implementation
3. Add proper exception handling
4. Re-run code review
5. Then proceed to Phase 2

---

## Metrics

- **Type Coverage:** N/A (Python, not typed)
- **Lines of Code:** 28
- **Syntax Errors:** 0
- **Import Errors:** 0
- **Security Issues:** 2 critical
- **Compliance:** ❌ Fails OWASP, YAGNI principles

---

## Unresolved Questions

1. Why is implementation incomplete? Phase plan requires helper functions
2. Should credentials be moved to shared config or env vars? (env vars preferred)
3. Are `time` and `random` imports needed for future implementation?
