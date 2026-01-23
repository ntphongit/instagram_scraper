# Phase 1: Setup & Configuration

## Context Links

- [Research: Instagrapi API](research/researcher-01-instagrapi-api.md)
- [Research: Scraping Practices](research/researcher-02-scraping-practices.md)
- Existing: `utils.py`, `research.py`

## Overview

- **Priority**: High (foundation)
- **Status**: ⚠️ blocked - critical issues found
- **Effort**: 30m
- **Review**: [Code Review Report](../reports/code-reviewer-260123-1526-phase01-step2.md)

Setup script structure, imports, and configuration variables for user post scraping.

## Key Insights

- Reuse `instagram_login()` from utils.py (handles session persistence + 2FA)
- Follow same pattern as `research.py` for consistency
- User methods: `user_id_from_username()`, `user_medias_paginated()`, `user_info()`

## Requirements

### Functional
- Accept username as input (CLI arg or variable)
- Support configurable max_posts limit
- Enable continue-from-last-state mode

### Non-functional
- Consistent code style with existing codebase
- Clear logging output

## Architecture

```python
# Script structure
scrape_user_posts.py
├── Imports (instagrapi, utils, etc.)
├── Configuration variables
├── Helper functions
│   └── get_user_medias_paginated()
│   └── save_current_data()
└── Main execution block
```

## Related Code Files

**Modify**: None
**Create**: `scrape_user_posts.py`
**Reference**: `utils.py`, `research.py`

## Implementation Steps

1. Create `scrape_user_posts.py` with imports:
   ```python
   from utils import instagram_login, save_medias_to_file, save_metadata_to_file, extract_hashtags, InstagramMediaEncoder
   from instagrapi.exceptions import LoginRequired, ChallengeRequired, UserNotFound
   import datetime
   import sys
   import json
   import time
   import random
   ```

2. Add configuration block:
   ```python
   # === CONFIGURATION ===
   username = "luubichhauay9467"
   password = "d9ampLSIW789"
   secret_key_2fa = None

   # Target user to scrape
   target_username = "instagram"  # Change to target user

   # Scraping parameters
   max_posts = 300  # Recommended: 300-400 to avoid challenges

   # Resume configuration
   is_continue_from_last_file = False
   last_data_file = None
   last_metadata_file = None
   ```

3. Add logging setup:
   ```python
   import logging
   logger = logging.getLogger()
   ```

## Todo List

- [x] Create scrape_user_posts.py file
- [x] Add all required imports
- [x] Define configuration variables
- [x] Add logging setup
- [ ] **CRITICAL:** Fix hardcoded credentials (move to .env)
- [ ] **CRITICAL:** Add exception handling for UserNotFound/ClientError/PrivateError
- [ ] Add helper function: get_user_medias_paginated()
- [ ] Add helper function: save_current_data()
- [ ] Remove unused imports (time, random, unused exceptions)
- [ ] Pass security review (score 2/10 → target 8/10)

## Success Criteria

- [x] Script file created with proper structure
- [x] All imports resolve without errors
- [x] Configuration variables defined
- [x] File follows existing code style
- [ ] ❌ No hardcoded credentials in source
- [ ] ❌ Proper exception handling implemented
- [ ] ❌ Helper functions implemented
- [ ] ❌ Security review passed (current: 2/10)

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Missing imports | Low | Low | Test imports immediately |
| Config typos | Low | Medium | Copy from research.py |

## Security Considerations

- Credentials stored in script (same as research.py)
- Session files saved to `sessions/` directory
- No credentials in output files

## Code Review Findings (2026-01-23)

**Score:** 2/10 | **Critical:** 2 | **Warnings:** 1 | **Suggestions:** 2

### Critical Issues (MUST FIX)
1. Hardcoded credentials in source (OWASP A07 violation)
2. Missing exception handling for UserNotFound/ClientError/PrivateError

### Warnings
1. Implementation incomplete - missing helper functions per architecture

### Action Items
1. Move credentials to .env file (add to .gitignore)
2. Implement exception handling
3. Add get_user_medias_paginated() function
4. Add save_current_data() function
5. Remove unused imports

## Next Steps

**BLOCKED:** Cannot proceed to Phase 2 until:
- [ ] Critical security issues resolved
- [ ] Helper functions implemented
- [ ] Code review score ≥ 8/10

Once fixed, proceed to Phase 2: Core Scraping Implementation
