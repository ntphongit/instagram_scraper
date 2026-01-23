# Code Review: Phase 3 Implementation

**File**: `scrape_user_posts.py`
**Phase**: Error Handling & Resumption
**Date**: 2026-01-23
**Reviewer**: code-reviewer (a862164)

---

## Score: 7/10

**Critical issues**: 1
**Warnings**: 3
**Suggestions**: 2

---

## Scope

- **Files reviewed**: `scrape_user_posts.py`
- **Lines analyzed**: ~318 (139 lines added/modified)
- **Focus**: Phase 3 changes (exponential backoff, resume logic, exception handlers)
- **Tests**: Reported 31/31 passed

---

## Overall Assessment

Phase 3 implementation successfully adds robust error handling and resume capability. Code is functional and handles edge cases well. However, contains YAGNI violations, potential security exposure, and variable scope issues.

**Strengths**:
- Comprehensive exception handling with actionable user guidance
- Exponential backoff prevents API abuse
- Resume logic with deduplication works correctly
- Data preservation on interruption

**Weaknesses**:
- Resume feature unused (YAGNI violation)
- Hardcoded default `is_continue_from_last_file=False`
- Variable scope bugs in exception handlers
- Sensitive data potentially logged in error messages

---

## Critical Issues

### 1. Variable Scope Bug in Exception Handlers (Lines 288-316)

**Severity**: Critical
**Impact**: Runtime NameError if exception occurs before variables initialized

**Problem**:
```python
except ChallengeRequired:
    if 'medias' in locals() or 'combined_medias' in locals():
        data = combined_medias if 'combined_medias' in locals() else medias
        save_current_data(data, user_info, next_cursor, target_username, data_file, metadata_file, ...)
```

Exception handlers assume `user_info`, `next_cursor`, `target_username`, `data_file`, `metadata_file` exist in scope. If `ChallengeRequired` raised during login (line 170), these vars undefined → crash.

**Fix**:
Check all vars before use:
```python
if 'medias' in locals() and 'user_info' in locals() and 'data_file' in locals():
    data = combined_medias if 'combined_medias' in locals() else medias
    save_current_data(...)
```

**Test case missing**: Exception raised before `user_info = insta_client.user_info(user_id)` executed.

---

## High Priority Findings

### 2. YAGNI Violation: Unused Resume Feature (Lines 33-36, 180-237)

**Severity**: High
**Type**: Over-engineering

**Problem**:
68 lines of resume logic added but never used:
```python
is_continue_from_last_file = False  # Hardcoded False
last_data_file = None
last_metadata_file = None
```

No CLI args, no env vars, no user interface to enable resume. Dead code increases maintenance burden.

**Impact**:
- 21% of file is untested code path
- Cognitive overhead for future developers
- Violates KISS/YAGNI principles

**Recommendation**:
- **Option A (Minimal)**: Remove resume block entirely. Re-add when needed with CLI arg (`--resume`)
- **Option B (Keep)**: Add env var `RESUME_FROM_FILE=path/to/metadata.json` to make feature discoverable

**Tests missing**: No test covers resume path despite 68-line implementation.

---

### 3. Exponential Backoff Math Error (Line 80)

**Severity**: Medium-High
**Type**: Logic error

**Problem**:
```python
wait_time = (2 ** retry_count) * 30  # 60s, 120s, 240s
```

Comment says `60s, 120s, 240s` but actual values:
- Retry 1: 2^1 × 30 = **60s** ✓
- Retry 2: 2^2 × 30 = **120s** ✓
- Retry 3: 2^3 × 30 = **240s** ✓

Math is correct. But retry loop exits at `retry_count >= 3`, so 240s wait never happens (loop exits after 120s wait).

**Actual waits**: 60s, 120s (then exit).

**Fix**:
```python
max_retries = 4  # Allow 3 actual retries: 60s, 120s, 240s
```

Or adjust comment:
```python
wait_time = (2 ** retry_count) * 30  # 60s, 120s (then exit)
```

---

### 4. Security: Potential Credential Leakage (Line 313)

**Severity**: High
**Type**: Security

**Problem**:
```python
except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {e}")
```

Generic exception prints full error message. If `ClientError` contains API response with sensitive data (tokens, session IDs), this exposes it to console logs.

**Example scenario**:
```python
ClientError: {"session_id": "abc123", "user_token": "xyz789"}
```

**Fix**:
```python
print(f"\n[ERROR] {type(e).__name__}")
logger.debug(f"Full error: {e}")  # Debug-only logging
```

Only print exception type to user. Log full message at DEBUG level for troubleshooting.

---

## Medium Priority Improvements

### 5. Inconsistent Error Checking (Lines 244-259)

**Type**: Code quality

**Issue**: Fresh scrape checks `user_info.is_private` (line 248) but resume path doesn't (line 202). Private accounts could be retried indefinitely in resume mode.

**Fix**: Add private check to resume path:
```python
user_info = insta_client.user_info(user_id)
if user_info.is_private:
    print(f"Error: @{target_username} is private")
    sys.exit(1)
```

---

### 6. Magic Numbers (Lines 58-60, 80, 134)

**Type**: Maintainability

**Issues**:
- `max_posts_per_chunk = 24` (line 58): Why 24? Instagram returns 12-24, so use 12 (safe) or 50 (aggressive).
- `max_stale_loops = 5` (line 59): Why 5? Arbitrary.
- `(2 ** retry_count) * 30` (line 80): Why 30? Should be named constant.
- `random.uniform(30, 60)` (line 134): Config says "30-60s more conservative than spec's 20-30s". Move to config section.

**Fix**: Extract to config constants:
```python
# Scraping parameters
MAX_POSTS_PER_CHUNK = 24
MAX_STALE_LOOPS = 5
RETRY_BASE_DELAY = 30  # seconds
CHUNK_DELAY_MIN = 30
CHUNK_DELAY_MAX = 60
```

---

### 7. Duplicate Code in Exception Handlers (Lines 288-316)

**Type**: DRY violation

**Pattern repeated 5 times**:
```python
if 'medias' in locals() or 'combined_medias' in locals():
    data = combined_medias if 'combined_medias' in locals() else medias
    save_current_data(data, user_info, next_cursor, ...)
```

**Refactor**:
```python
def safe_save_on_error(status):
    """Save data if available before exit"""
    if 'medias' not in locals() and 'combined_medias' not in locals():
        return
    if 'user_info' not in locals() or 'data_file' not in locals():
        return
    data = locals().get('combined_medias', locals().get('medias'))
    save_current_data(data, user_info, next_cursor, target_username, data_file, metadata_file, status)

# Usage:
except ChallengeRequired:
    print("\n[CHALLENGE] Instagram requires verification!")
    safe_save_on_error("challenge_required")
    sys.exit(1)
```

**Note**: `locals()` doesn't work in exception handlers. Need to pass vars explicitly or use class-based state.

---

## Low Priority Suggestions

### 8. Missing Type Hints

**Impact**: Low (Python dynamic typing)

Add type hints for clarity:
```python
def get_user_medias_paginated(
    client: Client,
    user_id: str,
    max_posts: int,
    initial_cursor: Optional[str] = None
) -> tuple[list[dict], Optional[str]]:
```

---

### 9. Logging vs Print Statements

**Issue**: Mixed use of `print()` and `logger` (logger configured but unused in new code).

**Recommendation**: Use logger consistently:
```python
logger.info(f"Fetched {len(chunk_medias)} posts, total: {len(medias)}/{max_posts}")
logger.warning(f"Rate limited. Waiting {wait_time}s")
logger.error(f"[ERROR] {type(e).__name__}")
```

Benefits: Log levels, file output, filtering.

---

## Positive Observations

1. **Excellent user guidance**: Exception messages include actionable steps (lines 283-287)
2. **Deduplication logic**: Merge strategy prevents duplicate posts (lines 218-220)
3. **Graceful degradation**: Data saved on ANY interruption (KeyboardInterrupt, errors)
4. **Retry logic**: Exponential backoff prevents API abuse
5. **Status tracking**: Metadata includes scraping status (completed, interrupted, error)

---

## Recommended Actions

**Priority 1 (Must fix before production)**:
1. Fix variable scope bugs in exception handlers (add existence checks)
2. Remove/sanitize sensitive data from error logs (line 313)
3. Add private account check to resume path

**Priority 2 (Technical debt)**:
4. Remove unused resume feature OR add CLI/env interface
5. Fix exponential backoff max_retries math
6. Extract magic numbers to config constants
7. Refactor duplicate exception handler code

**Priority 3 (Nice to have)**:
8. Add type hints
9. Use logger instead of print()

---

## Metrics

- **Type Coverage**: N/A (Python dynamic)
- **Test Coverage**: Unknown (pytest not installed)
- **Code Duplication**: 5 identical blocks (exception handlers)
- **Cyclomatic Complexity**: Moderate (nested try-except, while loops)
- **Dead Code**: 68 lines (resume feature)

---

## Architecture Compliance

**Follows Phase 3 spec**: ✓ Yes
**YAGNI principle**: ✗ Resume feature unused
**KISS principle**: ✗ Over-engineered for current use
**DRY principle**: ✗ Exception handler duplication

---

## Security Audit

| Check | Status | Notes |
|-------|--------|-------|
| SQL Injection | N/A | No SQL |
| XSS | N/A | No web output |
| Sensitive data exposure | ⚠️ Warning | Error messages may leak tokens |
| Input validation | ✓ Pass | Username validated |
| Credential handling | ✓ Pass | Loaded from .env |
| Rate limiting | ✓ Pass | Exponential backoff |

---

## Test Completeness

**Reported**: 31/31 tests passed
**Missing test cases**:
1. Exception raised before variables initialized (variable scope bug)
2. Resume from file (entire code path untested)
3. Rate limit with 3+ retries (backoff math)
4. Private account in resume mode
5. Corrupt metadata JSON (test exists but not verified)

---

## Next Steps

1. Update Phase 3 plan status to "completed with warnings"
2. Create Phase 3.1 plan for critical fixes (variable scope, security)
3. Decision needed: Remove resume feature or add interface?
4. Add missing test cases before Phase 4

---

## Plan Status Update

**Phase 3 TODO items**: All completed ✓
**Success Criteria**:
- ✓ Script resumes from cursor (implemented but unused)
- ✓ Data merged without duplicates
- ✓ ChallengeRequired handled gracefully
- ✓ Data saved before exit
- ✓ Rate limit triggers backoff

**Overall Phase Status**: ⚠️ Completed with warnings (critical bugs present)

---

## Unresolved Questions

1. Should resume feature be removed (YAGNI) or made usable (CLI arg)?
2. Why 31 tests passed if resume path untested? Test suite scope?
3. Is pytest installed in correct venv? (`python -m pytest` failed)
4. Should `max_retries=3` be `4` to match comment (60s, 120s, 240s)?
5. Are Instagram API error messages safe to log (security review needed)?
