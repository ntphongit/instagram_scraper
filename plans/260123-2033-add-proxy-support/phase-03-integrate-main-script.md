# Phase 3: Integrate Main Script

## Context Links

- Parent Plan: [plan.md](./plan.md)
- Previous Phase: [phase-02-update-login-function.md](./phase-02-update-login-function.md)

## Overview

| Attribute | Value |
|-----------|-------|
| Priority | P1 |
| Status | ✅ Complete |
| Effort | 30 minutes |
| Completed | 2026-01-23 |

Update scrape_user_posts.py to load PROXY_URL and pass to instagram_login().

**Completion Summary:** All integration tasks completed. Proxy validation function imported from utils, PROXY_URL environment variable loaded via os.getenv(), proxy validation applied with graceful degradation, startup logging with credential masking via mask_proxy_url(), and instagram_login() call updated with proxy_url parameter passing.

## Key Insights

- Configuration section already exists (lines 15-53)
- Uses `os.getenv()` pattern for all config
- Delay validation pattern can be reused for proxy

## Requirements

### Functional
- FR-1: Load PROXY_URL from environment
- FR-2: Validate proxy URL format
- FR-3: Pass proxy_url to instagram_login()
- FR-4: Log proxy status on startup

### Non-Functional
- NFR-1: Follow existing configuration pattern
- NFR-2: Non-blocking - continue without proxy if invalid

## Architecture

```
scrape_user_posts.py

=== CONFIGURATION SECTION ===
# Existing config...
username = os.getenv('INSTAGRAM_USERNAME')
password = os.getenv('INSTAGRAM_PASSWORD')
...

# NEW: Proxy configuration
proxy_url = validate_proxy_url(os.getenv('PROXY_URL'))

=== LOGIN SECTION ===
# MODIFIED: Pass proxy_url
insta_client = instagram_login(username, password,
                               secret_key_2fa=secret_key_2fa,
                               proxy_url=proxy_url)
```

## Related Code Files

### Files to Modify
- `scrape_user_posts.py`
  - Add validate_proxy_url() function
  - Add proxy configuration loading
  - Update instagram_login() call

### Current Login Call (Line 200)

```python
insta_client = instagram_login(username, password, secret_key_2fa=secret_key_2fa)
```

## Implementation Steps

1. **Add validate_proxy_url() function** - After imports, before configuration
2. **Load PROXY_URL** - After delay configuration (line ~54)
3. **Update login call** - Add proxy_url parameter (line 200)
4. **Add startup log** - Show proxy status during initialization

### Step 1: Add Validation Function (after imports)

```python
def validate_proxy_url(proxy_url):
    """Validate and normalize proxy URL format.

    Args:
        proxy_url: Raw proxy URL from environment

    Returns:
        Normalized proxy URL or None if invalid/empty
    """
    if not proxy_url or not proxy_url.strip():
        return None

    proxy_url = proxy_url.strip()

    # Valid schemes
    valid_schemes = ('http://', 'https://', 'socks5://')

    if not proxy_url.startswith(valid_schemes):
        # Check if it's bare host:port format
        if ':' in proxy_url and '/' not in proxy_url:
            proxy_url = f'http://{proxy_url}'
        else:
            print(f"Warning: Invalid proxy URL format, ignoring")
            return None

    return proxy_url
```

### Step 2: Load Configuration (after delay config, ~line 54)

```python
# Proxy configuration (optional)
proxy_url = validate_proxy_url(os.getenv('PROXY_URL'))
if proxy_url:
    # Mask credentials for logging
    if '@' in proxy_url:
        scheme_end = proxy_url.find('://') + 3
        at_pos = proxy_url.find('@')
        masked = proxy_url[:scheme_end] + '***' + proxy_url[at_pos:]
    else:
        masked = proxy_url
    print(f"Proxy configured: {masked}")
else:
    print("No proxy configured (direct connection)")
```

### Step 3: Update Login Call (line ~200)

```python
insta_client = instagram_login(username, password,
                               secret_key_2fa=secret_key_2fa,
                               proxy_url=proxy_url)
```

## Todo List

- [x] Add `validate_proxy_url()` function after imports
- [x] Add proxy configuration section after delay config
- [x] Add startup log showing proxy status
- [x] Update `instagram_login()` call with proxy_url parameter
- [x] Test with PROXY_URL set and unset

## Success Criteria

- [x] Scraper loads PROXY_URL from .env
- [x] Invalid proxy URL shows warning, continues without proxy
- [x] Valid proxy URL passed to instagram_login()
- [x] Startup log shows proxy status (masked)
- [x] Works without PROXY_URL configured

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Config section grows complex | Low | Low | Keep validation simple |
| Proxy failure during login | Medium | Medium | Handled by existing exception handlers |

## Security Considerations

- Proxy URL may contain credentials
- Always mask credentials in console output
- Never include proxy URL in error messages

## Next Steps

After completion, proceed to [Phase 4: Documentation & Testing](./phase-04-documentation-and-testing.md)
