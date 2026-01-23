---
title: "Add Proxy Support to Instagram Scraper"
description: "Enable optional proxy configuration via PROXY_URL environment variable for network routing"
status: in-progress
priority: P2
effort: 2h
branch: main
tags: [proxy, networking, configuration, security]
created: 2026-01-23
completed_phases: 1/4
last_updated: 2026-01-23T21:23:00Z
---

# Add Proxy Support to Instagram Scraper

## Overview

Add single proxy support to the Instagram scraper via `PROXY_URL` environment variable. Proxy is optional - scraper works without it if not configured.

## Research Insights

- instagrapi accepts proxy via `Client(proxy="http://user:pass@host:port")`
- Runtime switching available via `client.set_proxy()`
- HTTP/HTTPS and SOCKS5 protocols supported
- Auto-prepends `http://` if scheme missing

## Phases

| Phase | Description | Status | Effort |
|-------|-------------|--------|--------|
| [Phase 1](./phase-01-add-proxy-config.md) | Environment configuration & validation | ✅ Complete | 30m |
| [Phase 2](./phase-02-update-login-function.md) | Modify utils.py instagram_login | ✅ Complete | 30m |
| [Phase 3](./phase-03-integrate-main-script.md) | Update scrape_user_posts.py | ✅ Complete | 30m |
| [Phase 4](./phase-04-documentation-and-testing.md) | Documentation & testing | ⚠️ Partial | 30m |

## Dependencies

- instagrapi >= 2.0.0 (already installed, has built-in proxy support)
- python-dotenv (already installed)

## Files to Modify

- `utils.py` - Add proxy parameter to `instagram_login()`
- `scrape_user_posts.py` - Load PROXY_URL and pass to login
- `.env.example` - Add PROXY_URL template

## Out of Scope (YAGNI)

- Proxy rotation / pool management
- Automatic proxy switching on failures
- Proxy health monitoring
- Multiple proxy support

## Success Criteria

1. Scraper works with valid PROXY_URL configured
2. Scraper works without PROXY_URL (backward compatible)
3. Invalid proxy URL shows clear error message
4. Documentation updated with proxy usage

## Validation Summary

**Validated:** 2026-01-23
**Questions asked:** 5

### Confirmed Decisions

| Decision | User Choice |
|----------|-------------|
| Error behavior for invalid/unreachable proxy | Continue without proxy (graceful degradation) |
| Code location for validate_proxy_url() | scrape_user_posts.py (with other config) |
| Proxy connectivity pre-flight test | No test - let instagrapi handle it |
| Future proxy rotation | Not needed - single proxy sufficient |
| SOCKS5 support | Basic support via URL format |

### Action Items

- [x] Plan aligns with user preferences - no changes needed

## Implementation Notes

### Code Review Findings (2026-01-23)

**Review Report:** [code-reviewer-260123-2140-proxy-support.md](../reports/code-reviewer-260123-2140-proxy-support.md)

**Score:** 8/10

**Architectural Deviations:**
- `validate_proxy_url()` placed in `utils.py` instead of `scrape_user_posts.py` (Phase 1 plan)
  - **Rationale:** Promotes reusability (tests import it), consistent with `mask_proxy_url()` placement
  - **Decision:** Approved - superior architecture

**Issues Found:**
- **H1 (High):** Code duplication - masking logic in 2 places
- **H3 (Medium):** Missing edge case handling for malformed URLs
- **M4 (Medium):** Hardcoded resume file paths (lines 74-75) - remove before commit

**Status:**
- Phases 1-3: ✅ Complete
- Phase 4: ⚠️ Partial (.env.example done, docs verification needed)

**Pre-Commit Actions Required:**
1. Remove duplicate masking logic in `scrape_user_posts.py:59-64`
2. Remove/comment hardcoded resume paths
3. Format long import statement
4. Verify docs updates (setup-and-usage.md, CHANGELOG.md)
