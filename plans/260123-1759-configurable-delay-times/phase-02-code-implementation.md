---
phase: 2
title: "Code Implementation"
status: pending
priority: P2
effort: 15min
---

# Phase 2: Code Implementation

## Context Links

- Parent Plan: [plan.md](./plan.md)
- Previous Phase: [phase-01-environment-configuration.md](./phase-01-environment-configuration.md)
- Related Docs: [docs/code-standards.md](../../docs/code-standards.md)

## Overview

**Date:** 2026-01-23
**Priority:** P2
**Status:** Pending
**Implementation Status:** Not started
**Review Status:** Not reviewed

Load DELAY_MIN and DELAY_MAX from environment variables in scrape_user_posts.py and use them in the delay calculation.

## Key Insights

- Current delay: `delay = random.uniform(30, 60)` on line 134
- Configuration section is lines 15-31
- Need float conversion for environment variables
- Must provide backwards-compatible defaults (30, 60)
- Validation should ensure min <= max

## Requirements

### Functional Requirements
- Load DELAY_MIN from environment with default 30
- Load DELAY_MAX from environment with default 60
- Convert to float type
- Validate min <= max
- Use in random.uniform() call on line 134

### Non-Functional Requirements
- No breaking changes to existing functionality
- Maintain code style consistency
- Follow existing environment variable loading patterns
- Error handling for invalid values

## Architecture

**File Modified:** `scrape_user_posts.py`

**Sections Modified:**
1. Configuration section (lines 15-31) - Add delay variable loading
2. Pagination function (line 134) - Use delay variables

**Implementation Pattern:**
```python
# Configuration section (~line 31)
delay_min = float(os.getenv('DELAY_MIN', '30'))
delay_max = float(os.getenv('DELAY_MAX', '60'))

# Validation
if delay_min > delay_max:
    print(f"Warning: DELAY_MIN ({delay_min}) > DELAY_MAX ({delay_max}), swapping values")
    delay_min, delay_max = delay_max, delay_min

# Usage in get_user_medias_paginated (~line 134)
delay = random.uniform(delay_min, delay_max)
```

## Related Code Files

**Files to Modify:**
- `scrape_user_posts.py`
  - Lines 15-31: Configuration section
  - Line 134: Delay calculation

**Files to Reference:**
- `.env.example` - New configuration variables

## Implementation Steps

1. **Add configuration loading (after line 31)**
   ```python
   # Delay configuration (Phase X)
   delay_min = float(os.getenv('DELAY_MIN', '30'))
   delay_max = float(os.getenv('DELAY_MAX', '60'))

   # Validate delay ranges
   if delay_min > delay_max:
       print(f"Warning: DELAY_MIN ({delay_min}) > DELAY_MAX ({delay_max}), swapping values")
       delay_min, delay_max = delay_max, delay_min
   ```

2. **Update delay calculation (line 134)**
   - Find: `delay = random.uniform(30, 60)`
   - Replace with: `delay = random.uniform(delay_min, delay_max)`

3. **Update comment (line 133)**
   - Update comment to reference configuration
   - Example: "Delay between chunks (configurable via DELAY_MIN/DELAY_MAX)"

## Todo List

- [ ] Add delay_min and delay_max loading to configuration section
- [ ] Add validation for min <= max with auto-swap
- [ ] Update line 134 to use delay_min and delay_max variables
- [ ] Update comment on line 133 to reference .env configuration
- [ ] Test with default values (no .env changes)
- [ ] Test with custom values in .env

## Success Criteria

- delay_min and delay_max loaded from environment
- Default values (30, 60) used when not specified
- Validation swaps values if min > max
- Line 134 uses random.uniform(delay_min, delay_max)
- No syntax errors
- Backwards compatible (works without .env changes)

## Risk Assessment

**Risk Level:** Low

**Potential Issues:**
1. Invalid float values in .env (e.g., "abc")
2. Negative delay values
3. Extremely large values causing issues

**Mitigation:**
1. Use try-except for float conversion with fallback to defaults
2. Add range validation (min >= 1, max <= 300)
3. Log warning for unusual values

**Enhanced Implementation:**
```python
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
        print(f"Warning: DELAY_MIN ({delay_min}) > DELAY_MAX ({delay_max}), swapping")
        delay_min, delay_max = delay_max, delay_min

except ValueError as e:
    print(f"Warning: Invalid delay values, using defaults (30, 60): {e}")
    delay_min, delay_max = 30, 60
```

## Security Considerations

- No security impact (timing configuration only)
- Validation prevents extremely small delays that could trigger Instagram detection
- Range limits prevent resource exhaustion from large delays

## Next Steps

After completion:
- Test with various delay configurations
- Update documentation if needed
- Consider adding to README.md usage examples
