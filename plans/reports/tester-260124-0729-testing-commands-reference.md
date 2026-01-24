# Testing Commands Reference
**Date:** 2026-01-24 | **Session:** Regression Testing Phases 2-3

---

## Quick Test Execution

### Run All Executable Tests (Currently Passing)
```bash
python3 -m pytest test_proxy_support.py test_phase1_structural.py -v
```
**Result:** 62 tests pass in 0.15 seconds
**Status:** Zero regressions detected

### Run Individual Test Files

**Proxy Support Tests (40 tests, 0.13s)**
```bash
python3 -m pytest test_proxy_support.py -v
```

**Phase 1 Structural Tests (22 tests, 0.02s)**
```bash
python3 -m pytest test_phase1_structural.py -v
```

**Proxy Scenarios (0 tests - no pytest functions)**
```bash
python3 -m pytest test_proxy_scenarios.py -v
```

---

## Blocked Tests (Require Module Fix First)

These tests timeout due to module-level code calling instagram_login():

```bash
# These will timeout after 15+ seconds
python3 -m pytest test_phase1_instance_state.py -v
python3 -m pytest test_phase1_runtime.py -v
python3 -m pytest test_state_preservation_unit.py -v
python3 -m pytest test_challenge_simulation.py -v
python3 -m pytest test_verification_state_preservation.py -v
```

---

## Syntax & Import Validation

### Validate Python Syntax
```bash
python3 -m py_compile scrape_user_posts.py
```
**Result:** ✓ Valid (no syntax errors)

### Test Module Import (With Credentials)
```bash
python3 -c "
import os
os.environ['INSTAGRAM_USERNAME']='test'
os.environ['INSTAGRAM_PASSWORD']='test'
from scrape_user_posts import InstagramScraper
print('Import successful')
"
```
**Note:** This will attempt login and fail, confirming module-level code execution

---

## Coverage Reports

### Generate Coverage for Proxy Tests
```bash
python3 -m pytest test_proxy_support.py --cov=utils --cov-report=html
```

### Full Coverage (After Module Fix)
```bash
python3 -m pytest test_*.py --cov=scrape_user_posts --cov=utils --cov-report=html
```

---

## Test Discovery

### List All Available Tests
```bash
python3 -m pytest --collect-only test_*.py
```

### Count Tests by File
```bash
for f in test_*.py; do
  echo "$f: $(python3 -m pytest --collect-only -q $f 2>/dev/null | tail -1)"
done
```

---

## Detailed Test Output

### Verbose Output with Full Stack Traces
```bash
python3 -m pytest test_proxy_support.py -vv --tb=long
```

### Show Only Test Names
```bash
python3 -m pytest test_proxy_support.py -v --tb=no
```

### Quiet Mode (Summary Only)
```bash
python3 -m pytest test_proxy_support.py -q
```

### Show Print Output During Tests
```bash
python3 -m pytest test_proxy_support.py -v -s
```

---

## Debugging Individual Tests

### Run Single Test Class
```bash
python3 -m pytest test_proxy_support.py::TestValidateProxyUrl -v
```

### Run Single Test Method
```bash
python3 -m pytest test_proxy_support.py::TestValidateProxyUrl::test_no_proxy_configured_none -v
```

### Run with Python Debugger (pdb)
```bash
python3 -m pytest test_proxy_support.py --pdb
```

### Run with Print Statements Visible
```bash
python3 -m pytest test_proxy_support.py -v -s
```

---

## Performance Testing

### Measure Test Execution Time
```bash
python3 -m pytest test_proxy_support.py -v --durations=10
```

### Run Tests with Timeout (15 seconds)
```bash
python3 -m pytest test_proxy_support.py -v --timeout=15
```

---

## Fixing the Module-Level Code Issue

### View Current Code
```bash
tail -100 scrape_user_posts.py | head -50
grep -n "if __name__" scrape_user_posts.py  # Should be empty (problem!)
```

### Apply Fix
Wrap lines 376-495 in `if __name__ == '__main__':`

**Before:**
```python
try:
    scraper = None
    insta_client = instagram_login(...)
    # ... rest of main code
```

**After:**
```python
if __name__ == '__main__':
    try:
        scraper = None
        insta_client = instagram_login(...)
        # ... rest of main code
```

### Verify Fix Applied
```bash
grep -n "if __name__" scrape_user_posts.py  # Should show line number
```

### Run Tests After Fix
```bash
python3 -m pytest test_*.py -v
# Expected: 112+ tests passing
```

---

## Continuous Integration Commands

### Run All Tests (CI-friendly Output)
```bash
python3 -m pytest test_*.py -v --tb=short --junit-xml=test-results.xml
```

### Exit on First Failure
```bash
python3 -m pytest test_*.py -x  # Stops at first failure
```

### Run Failed Tests Only (Requires previous run)
```bash
python3 -m pytest test_*.py --lf  # last failed
```

### Rerun All Tests
```bash
python3 -m pytest test_*.py --ff  # failed first, then others
```

---

## Parallel Test Execution (Optional)

### Install pytest-xdist
```bash
pip install pytest-xdist
```

### Run Tests in Parallel (4 workers)
```bash
python3 -m pytest test_*.py -n 4
```

---

## Reports Generated

All reports saved in `/Users/phongnguyen/project/python/luongha/instagram_scraper/plans/reports/`

1. **tester-260124-0729-regression-test-suite.md** (282 lines)
   - Detailed analysis of all test results
   - Root cause analysis
   - Recommendations and next steps

2. **tester-260124-0729-test-results-summary.txt** (156 lines)
   - Quick reference summary
   - Pass/fail counts
   - Blocked test details

3. **tester-260124-0729-testing-commands-reference.md** (This file)
   - Command reference for common testing tasks
   - Debugging commands
   - CI/CD integration commands

---

## Troubleshooting

### Tests Hanging/Timeout
**Cause:** Module-level instagram_login() call
**Solution:** Wrap main code in `if __name__ == '__main__':`
**Verification:** `grep -n "if __name__" scrape_user_posts.py` should find line

### Import Errors
**Cause:** Missing dependencies
**Solution:** `pip install -r requirements.txt` or check venv
**Verify:** `python3 -c "import pytest; print('OK')"`

### Permission Errors
**Cause:** Read-only files or wrong permissions
**Solution:** `chmod +x test_*.py` or `chmod 644 test_*.py`

### Module Not Found Errors
**Cause:** sys.path not set correctly
**Solution:** Run from project root: `cd /Users/phongnguyen/project/python/luongha/instagram_scraper`

---

## Test Categories

### Proxy Support Tests (40)
- URL validation and normalization
- Credential masking
- Backward compatibility
- Environment integration

### Structural Tests (22)
- Class definition and attributes
- Method signatures
- Exception handlers
- Code quality

### Runtime Tests (~50, currently blocked)
- Instance state management
- Pagination logic
- State preservation on exceptions
- Challenge simulation

---

## Expected Test Results Summary

### Current (Before Module Fix)
- Passing: 62/62 executable tests
- Blocked: ~50 tests (5 files with timeout)
- Status: ZERO REGRESSIONS ✓

### After Module Fix
- Expected: 112+ tests passing
- Execution time: ~20 seconds
- Complete regression validation ✓

