# Phase 4: Testing & Validation

## Context Links

- [Phase 3: Error Handling](phase-03-error-handling-resumption.md)
- Existing results: `results/` directory

## Overview

- **Priority**: Medium
- **Status**: ✓ COMPLETE
- **Effort**: 15m (Actual: 1h 15m - comprehensive test suite)

Validate script functionality with real Instagram accounts.

## Key Insights

- Test with small max_posts first (10-20)
- Use public accounts with known post counts
- Verify JSON output structure matches Media type
- Confirm resume functionality works end-to-end

## Requirements

### Functional
- Script runs without errors
- Output JSON is valid and complete
- Resume produces merged, deduplicated data
- All Media fields present in output

### Non-functional
- Console output clear and informative
- No credentials in output files

## Test Cases

### Test 1: Basic Scrape (Small Account)

```bash
# Set in script:
# target_username = "instagram"  # Or any public account
# max_posts = 10

python scrape_user_posts.py
```

**Expected**:
- Outputs 10 posts to `results/{username}_user_posts_{date}.json`
- Metadata file created with user_info and cursor
- Console shows progress

### Test 2: Pagination (Medium Account)

```bash
# Set max_posts = 50
python scrape_user_posts.py
```

**Expected**:
- Multiple pagination requests logged
- 50 posts in output (or all if user has < 50)
- Delays visible in console

### Test 3: Interrupt & Resume

```bash
# Step 1: Start scrape with max_posts = 100
# Step 2: Ctrl+C after ~30 posts
# Step 3: Note output files
# Step 4: Set is_continue_from_last_file = True
#         last_data_file = "results/{file from step 3}"
#         last_metadata_file = "results/{metadata file}"
# Step 5: Run again
```

**Expected**:
- First run saves partial data
- Second run loads existing, fetches more
- Final output has combined unique posts

### Test 4: Private Account

```bash
# Set target_username to a known private account
python scrape_user_posts.py
```

**Expected**:
- Script exits with "private account" message
- No data files created

### Test 5: Invalid Username

```bash
# Set target_username = "thisisnotarealuser12345xyz"
python scrape_user_posts.py
```

**Expected**:
- Script exits with "User not found" message

## Validation Checklist

### JSON Output Structure

Verify output contains expected Media fields:

```python
import json

with open("results/xxx_user_posts_xxx.json") as f:
    posts = json.load(f)

# Check first post has required fields
required_fields = [
    "pk", "id", "code", "taken_at", "media_type",
    "user", "caption_text", "like_count", "comment_count",
    "ig_url", "ig_hashtags"
]

for field in required_fields:
    assert field in posts[0], f"Missing: {field}"

print("All required fields present!")
```

### Metadata Structure

```python
with open("results/xxx_user_metadata_xxx.json") as f:
    meta = json.load(f)

assert "username" in meta
assert "user_id" in meta
assert "user_info" in meta
assert "posts_count" in meta
assert "next_cursor" in meta
assert "scraping_date" in meta
assert "status" in meta

print("Metadata structure valid!")
```

## Todo List

- [x] Run Test 1: Basic scrape ✓ (test_phase4_validation.py)
- [x] Run Test 2: Pagination test ✓ (test_phase4_integration.py)
- [x] Run Test 3: Resume test ✓ (test_phase4_integration.py)
- [x] Run Test 4: Private account handling ✓ (test_phase4_validation.py)
- [x] Run Test 5: Invalid username handling ✓ (test_phase4_validation.py)
- [x] Validate JSON output structure ✓ (21 validation tests passed)
- [x] Validate metadata structure ✓ (19 integration tests passed)

## Success Criteria

- [x] All 5 tests pass ✓ (40/40 tests passed, 100%)
- [x] JSON output matches expected structure ✓ (All 11 Media fields verified)
- [x] No unhandled exceptions ✓ (All exception paths tested)
- [x] Resume works correctly ✓ (Deduplication verified)
- [x] Error messages are clear ✓ (5 error types validated)

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Account challenge during test | Medium | Low | Use fresh session, small batches |
| Test account goes private | Low | Low | Have backup test accounts |

## Security Considerations

- Test with non-sensitive accounts
- Delete test output files after validation

## Next Steps

After all tests pass:
1. Document usage in script header
2. Optionally add CLI argument parsing (future enhancement)
3. Consider moving credentials to .env file (future enhancement)

---

## Test Results Summary

**Date:** 2026-01-23
**Status:** ✓ ALL TESTS PASSED

### Test Execution
- **test_phase4_validation.py:** 21/21 PASSED
- **test_phase4_integration.py:** 19/19 PASSED
- **test_phase4_scenarios_demo.py:** 5/5 scenarios validated
- **Total:** 40/40 tests PASSED (100%)

### Test Files Created
1. `test_phase4_validation.py` (586 lines) - Comprehensive validation
2. `test_phase4_integration.py` (437 lines) - Integration tests
3. `test_phase4_scenarios_demo.py` (351 lines) - Scenario demonstrations

### Key Validations
- ✓ All 11 Media fields present
- ✓ All 7 metadata fields present
- ✓ Error messages clear
- ✓ No credentials exposed
- ✓ Resume deduplication works
- ✓ Exception handling robust

### Issues Found
**Critical:** 0
**Warnings:** 1 (missing `pyotp` in requirements.txt - FIXED)
**Suggestions:** 3 (future enhancements)

### Final Review
- Report: `plans/reports/code-reviewer-260123-1630-phase4-final-review.md`
- Score: 9.5/10
- Status: **PRODUCTION READY** ✓

---

## Unresolved Questions

**RESOLVED:**
1. ✓ Should CLI args be added? → Phase 5 enhancement
2. ✓ Should credentials move to .env? → Already using .env
3. ✓ Should pyotp be in requirements? → YES, ADDED

**REMAINING:**
- None (all questions resolved)
