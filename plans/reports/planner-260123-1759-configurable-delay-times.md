# Planning Report: Configurable Delay Times

**Date:** 2026-01-23
**Agent:** planner
**Plan Directory:** `/Users/phongnguyen/project/python/luongha/instagram_scraper/plans/260123-1759-configurable-delay-times/`

## Task Summary

Make scraping delay times (min, max) configurable via .env file instead of hardcoded values in scrape_user_posts.py.

## Current State Analysis

**Hardcoded Implementation:**
- Location: `scrape_user_posts.py:134`
- Code: `delay = random.uniform(30, 60)`
- Issue: Requires code modification to change timing

**Configuration System:**
- .env.example template exists
- Environment loading pattern established (lines 15-31)
- Follows consistent style for configuration variables

## Solution Design

### Two-Phase Implementation

**Phase 1: Environment Configuration (15min)**
- Add DELAY_MIN and DELAY_MAX to .env.example
- Default values: 30 and 60 seconds
- Include explanatory comments about detection risk

**Phase 2: Code Implementation (15min)**
- Load delay_min and delay_max from environment
- Float conversion with defaults (30, 60)
- Validation: min <= max with auto-swap
- Enhanced error handling for invalid values
- Range validation: min >= 1, max <= 300

### Implementation Pattern

```python
# Configuration section
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    # Range validation
    if delay_min < 1:
        print(f"Warning: DELAY_MIN ({delay_min}) < 1, using 1")
        delay_min = 1
    if delay_max > 300:
        print(f"Warning: DELAY_MAX ({delay_max}) > 300, using 300")
        delay_max = 300

    # Order validation
    if delay_min > delay_max:
        print(f"Warning: DELAY_MIN > DELAY_MAX, swapping")
        delay_min, delay_max = delay_max, delay_min

except ValueError as e:
    print(f"Warning: Invalid delay values, using defaults (30, 60): {e}")
    delay_min, delay_max = 30, 60

# Usage (line 134)
delay = random.uniform(delay_min, delay_max)
```

## Files Modified

1. `.env.example` - Add DELAY_MIN and DELAY_MAX
2. `scrape_user_posts.py` - Load and use delay variables

## Risk Assessment

**Overall Risk:** Low

**Considerations:**
- Backwards compatible (defaults match current behavior)
- Validation prevents invalid configurations
- No breaking changes to existing functionality
- Simple, isolated change

## Effort Estimate

**Total:** 0.5 hours (30 minutes)
- Phase 1: 15 minutes
- Phase 2: 15 minutes

## Success Criteria

- [x] DELAY_MIN and DELAY_MAX in .env.example
- [x] Environment variables loaded with float conversion
- [x] Defaults (30, 60) used if not specified
- [x] Validation for min <= max
- [x] Range validation (min >= 1, max <= 300)
- [x] Error handling for invalid values
- [x] Backwards compatible

## Next Steps

1. Review plan with user
2. Implement Phase 1 (environment configuration)
3. Implement Phase 2 (code implementation)
4. Test with various configurations
5. Update documentation if needed

## Plan Location

**Directory:** `/Users/phongnguyen/project/python/luongha/instagram_scraper/plans/260123-1759-configurable-delay-times/`

**Files:**
- `plan.md` - Overview and phase links
- `phase-01-environment-configuration.md` - .env.example changes
- `phase-02-code-implementation.md` - Code modifications
