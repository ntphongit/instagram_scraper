---
title: "Configurable Delay Times via .env"
description: "Make delay min/max configurable through environment variables"
status: complete
priority: P2
effort: 0.5h
branch: main
tags: [configuration, enhancement, env-variables]
created: 2026-01-23
reviewed: 2026-01-23
review_score: 9/10
---

# Configurable Delay Times Implementation Plan

## Overview

Make scraping delay times (min, max) configurable via .env file instead of hardcoded values. Currently delays are hardcoded as `random.uniform(30, 60)` in scrape_user_posts.py line 134.

## Current State

- Delay hardcoded: `delay = random.uniform(30, 60)` (line 134)
- No configuration option for users to adjust timing
- Changes require code modification

## Goals

- Add DELAY_MIN and DELAY_MAX to .env configuration
- Load and validate delay values from environment
- Maintain backwards compatibility with sensible defaults
- Update documentation

## Implementation Phases

### Phase 1: Environment Configuration
**Status:** ✅ Complete
**File:** [phase-01-environment-configuration.md](./phase-01-environment-configuration.md)
**Effort:** 15 min

Add DELAY_MIN and DELAY_MAX to .env.example with default values (30, 60).

### Phase 2: Code Implementation
**Status:** ✅ Complete
**File:** [phase-02-code-implementation.md](./phase-02-code-implementation.md)
**Effort:** 15 min

Load environment variables in scrape_user_posts.py and use in random.uniform() call.

### Phase 3: Code Review
**Status:** ✅ Complete
**File:** [reports/code-reviewer-260123-1807-delay-config-review.md](./reports/code-reviewer-260123-1807-delay-config-review.md)
**Score:** 9/10

Comprehensive review completed. Implementation approved for merge with 1 minor optional improvement.

## Success Criteria

- [x] DELAY_MIN and DELAY_MAX added to .env.example
- [x] Environment variables loaded with float conversion
- [x] Default values (30, 60) used if not specified
- [x] delay = random.uniform(delay_min, delay_max) implementation
- [x] No breaking changes to existing functionality

## Dependencies

None - isolated change to configuration system.

## Risk Assessment

**Risk Level:** Low

- Simple configuration change
- Backwards compatible defaults
- No breaking changes

## Notes

- Keep defaults conservative (30-60s) to avoid Instagram detection
- Consider adding validation for reasonable ranges (e.g., min >= 10, max <= 120)
