# Phase 2: Update Login Function

## Context Links

- Parent Plan: [plan.md](./plan.md)
- Previous Phase: [phase-01-add-proxy-config.md](./phase-01-add-proxy-config.md)
- Research: [researcher-01-instagrapi-proxy.md](./research/researcher-01-instagrapi-proxy.md)

## Overview

| Attribute | Value |
|-----------|-------|
| Priority | P1 |
| Status | Complete |
| Effort | 30 minutes |
| Completed | 2026-01-23 |

Modify `instagram_login()` in utils.py to accept and configure proxy.

## Completion Notes

**Phase 2 completed as part of Phase 1 implementation.**

All Phase 2 requirements were implemented in Phase 1:
- `mask_proxy_url()` helper function added to utils.py (lines 7-16)
- `instagram_login()` signature updated with `proxy_url=None` parameter (line 36)
- Docstring updated with proxy_url documentation (lines 37-47)
- Client initialization modified to pass proxy: `Client(proxy=proxy_url) if proxy_url else Client()` (line 69)
- Proxy usage logging with masked URL added (lines 70-72)

No additional work required for this phase.

## Key Insights

- instagrapi Client accepts `proxy` parameter in constructor
- `Client(proxy="http://user:pass@host:port")`
- Proxy applies to both public and private API requests
- Can also use `client.set_proxy()` after initialization

## Requirements

### Functional
- FR-1: Add `proxy_url` parameter to `instagram_login()`
- FR-2: Pass proxy to instagrapi Client on initialization
- FR-3: Maintain backward compatibility (proxy_url defaults to None)

### Non-Functional
- NFR-1: Minimal code changes to existing function
- NFR-2: No breaking changes to function signature

## Architecture

```
instagram_login(username, password, secret_key_2fa=None, proxy_url=None)
       │
       ▼
  cl = Client(proxy=proxy_url) if proxy_url else Client()
       │
       ▼
  [existing session/login logic unchanged]
```

## Related Code Files

### Files to Modify
- `utils.py` - Update `instagram_login()` function

### Current Code (Line 36-48)

```python
def instagram_login(username, password, secret_key_2fa=None):
    """
    Attempts to login to Instagram using either the provided session information
    or the provided username and password.
    """
    login_via_session = False
    login_via_pw = False
    code_2fa = None
    session_file = "sessions/" + username + "_user_session.json"
    session = None

    # load session
    cl = Client()
```

## Implementation Steps

1. **Update function signature** - Add `proxy_url=None` parameter
2. **Update docstring** - Document new proxy_url parameter
3. **Modify Client initialization** - Pass proxy to Client constructor
4. **Add proxy logging** - Log proxy usage (masked credentials)

### Target Code

```python
def instagram_login(username, password, secret_key_2fa=None, proxy_url=None):
    """
    Attempts to login to Instagram using either the provided session information
    or the provided username and password.

    Args:
        username (str): Instagram username
        password (str): Instagram password
        secret_key_2fa (str, optional): 2FA secret key
        proxy_url (str, optional): Proxy URL (http://[user:pass@]host:port)

    Returns:
        Client: Authenticated instagrapi Client instance
    """
    login_via_session = False
    login_via_pw = False
    code_2fa = None
    session_file = "sessions/" + username + "_user_session.json"
    session = None

    # Initialize client with optional proxy
    cl = Client(proxy=proxy_url) if proxy_url else Client()

    if proxy_url:
        # Log proxy usage with masked credentials
        masked = mask_proxy_url(proxy_url)
        print(f"Using proxy: {masked}")
```

### Add Helper Function

```python
def mask_proxy_url(proxy_url):
    """Mask credentials in proxy URL for safe logging."""
    if not proxy_url:
        return None
    if '@' in proxy_url:
        # Format: scheme://user:pass@host:port -> scheme://***@host:port
        scheme_end = proxy_url.find('://') + 3
        at_pos = proxy_url.find('@')
        return proxy_url[:scheme_end] + '***' + proxy_url[at_pos:]
    return proxy_url
```

## Todo List

- [x] Add `mask_proxy_url()` helper function to utils.py
- [x] Add `proxy_url=None` parameter to `instagram_login()` signature
- [x] Update docstring with proxy_url documentation
- [x] Modify `cl = Client()` to `cl = Client(proxy=proxy_url) if proxy_url else Client()`
- [x] Add proxy usage logging with masked URL

## Success Criteria

- [x] Function accepts proxy_url parameter
- [x] Proxy passed to instagrapi Client
- [x] Works without proxy (backward compatible)
- [x] Proxy URL logged with masked credentials

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Breaking existing code | Low | High | Default proxy_url=None |
| Proxy connection failure | Medium | Medium | Handled by instagrapi exceptions |

## Security Considerations

- Always mask credentials before logging
- Proxy URL may contain sensitive authentication data

## Next Steps

After completion, proceed to [Phase 3: Integrate Main Script](./phase-03-integrate-main-script.md)
