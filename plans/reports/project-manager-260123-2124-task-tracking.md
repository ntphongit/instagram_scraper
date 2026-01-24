# Proxy Support Implementation - Task Tracking

**Plan:** Add Proxy Support to Instagram Scraper
**Total Tasks:** 20
**Total Effort:** 2 hours
**Created:** 2026-01-23 21:24

---

## Step 0: Add Proxy Support to Instagram Scraper - Phase 1

- [ ] Initialize Phase 1 implementation
- [ ] Allocate resources & timeline
- [ ] Activate required skills (Python, env vars, validation)

---

## Step 1: Analysis & Task Extraction

- [x] Read plan.md overview
- [x] Read phase-01-add-proxy-config.md
- [x] Read phase-02-update-login-function.md
- [x] Read phase-03-integrate-main-script.md
- [x] Read phase-04-documentation-and-testing.md
- [x] Extract 20 tasks across 4 phases
- [x] Identify dependencies & blockers
- [x] Generate analysis report
- [x] Create task tracking document

---

## Step 2: Implementation

### Step 2.1 - Update .env.example with PROXY_URL

**Phase:** 1
**Effort:** 5 min
**File:** `.env.example`
**Type:** Configuration

**Requirements:**
- Add PROXY_URL configuration template
- Include format examples (HTTP, HTTPS, SOCKS5)
- Add comments explaining optional nature
- Place after DELAY_MAX configuration

**Acceptance Criteria:**
- [ ] .env.example contains PROXY_URL section
- [ ] Comments explain optional proxy feature
- [ ] Examples show http://, https://, socks5://, and bare host:port formats
- [ ] Credentials masked in examples (use placeholders)

**Expected Output:**
```bash
# Proxy Configuration (optional)
# Supports HTTP, HTTPS, and SOCKS5 proxies
# Format: http://[username:password@]host:port
# Examples:
#   PROXY_URL=http://192.168.1.1:8080
#   PROXY_URL=http://user:pass@proxy.example.com:8080
#   PROXY_URL=socks5://127.0.0.1:1080
PROXY_URL=
```

---

### Step 2.2 - Create validate_proxy_url() function

**Phase:** 1
**Effort:** 10 min
**File:** `scrape_user_posts.py`
**Type:** Code Implementation
**Location:** After imports, before configuration section

**Requirements:**
- Accept PROXY_URL from environment (can be None or empty)
- Return None for empty/missing values
- Validate format: http://, https://, socks5://, or bare host:port
- Auto-prepend http:// for bare host:port format
- Log warning (not error) for invalid format
- Return normalized URL string or None

**Acceptance Criteria:**
- [ ] Function handles None input (returns None)
- [ ] Function handles empty string (returns None)
- [ ] Function handles whitespace-only string (returns None)
- [ ] Function accepts http://host:port format (returns normalized)
- [ ] Function accepts https://host:port format (returns normalized)
- [ ] Function accepts socks5://host:port format (returns normalized)
- [ ] Function accepts host:port format (returns http://host:port)
- [ ] Function rejects invalid format (logs warning, returns None)
- [ ] Function output can be safely passed to instagrapi.Client()

**Code Template:**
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
    valid_schemes = ('http://', 'https://', 'socks5://')

    if not proxy_url.startswith(valid_schemes):
        if ':' in proxy_url and '/' not in proxy_url:
            proxy_url = f'http://{proxy_url}'
        else:
            print(f"Warning: Invalid proxy URL format, ignoring")
            return None

    return proxy_url
```

---

### Step 2.3 - Implement masked proxy logging

**Phase:** 1
**Effort:** 5 min
**File:** `scrape_user_posts.py`
**Type:** Code Implementation
**Location:** After validate_proxy_url() function

**Requirements:**
- Detect credentials in proxy URL (look for @ character)
- Mask username:password with ***
- Format: scheme://***@host:port or scheme://host:port
- Handle both auth and non-auth URLs
- Return masked URL safe for logging

**Acceptance Criteria:**
- [ ] Function masks `http://user:pass@host:port` as `http://***@host:port`
- [ ] Function handles `http://host:port` (no credentials) as-is
- [ ] Function masks `https://user:pass@host:port` as `https://***@host:port`
- [ ] Function masks `socks5://user:pass@host:port` as `socks5://***@host:port`
- [ ] Function returns None for None input
- [ ] Masked output suitable for console display

**Code Template:**
```python
def mask_proxy_url(proxy_url):
    """Mask credentials in proxy URL for safe logging."""
    if not proxy_url:
        return None
    if '@' in proxy_url:
        scheme_end = proxy_url.find('://') + 3
        at_pos = proxy_url.find('@')
        return proxy_url[:scheme_end] + '***' + proxy_url[at_pos:]
    return proxy_url
```

---

### Step 2.4 - Load PROXY_URL in configuration section

**Phase:** 1
**Effort:** 10 min
**File:** `scrape_user_posts.py`
**Type:** Code Integration
**Location:** Configuration section, after delay configuration (line ~54)

**Requirements:**
- Load PROXY_URL from environment via os.getenv('PROXY_URL')
- Validate using validate_proxy_url()
- Store in proxy_url variable
- Log proxy status on startup (masked)
- Show "No proxy configured (direct connection)" if not set
- Show "Proxy configured: {masked}" if set

**Acceptance Criteria:**
- [ ] PROXY_URL loaded from environment
- [ ] validate_proxy_url() called on loaded value
- [ ] Result stored in proxy_url variable (can be None or string)
- [ ] Startup log shows appropriate message
- [ ] Credentials masked in log output
- [ ] No errors if PROXY_URL not set
- [ ] No errors if PROXY_URL is empty string

**Code Template:**
```python
# Proxy configuration (optional)
proxy_url = validate_proxy_url(os.getenv('PROXY_URL'))
if proxy_url:
    masked = mask_proxy_url(proxy_url)
    print(f"Proxy configured: {masked}")
else:
    print("No proxy configured (direct connection)")
```

---

### Step 2.5 - Add proxy_url parameter to instagram_login()

**Phase:** 2
**Effort:** 5 min
**File:** `utils.py`
**Type:** Code Modification
**Location:** Function signature (line 36-37)

**Requirements:**
- Add `proxy_url=None` parameter to function signature
- Position after secret_key_2fa parameter
- Default to None for backward compatibility
- Update docstring with parameter documentation

**Acceptance Criteria:**
- [ ] Function signature includes proxy_url=None
- [ ] Default value is None (backward compatible)
- [ ] Docstring documents proxy_url parameter
- [ ] Docstring includes format note (http://[user:pass@]host:port)
- [ ] Existing functionality unchanged

**Current Function Signature:**
```python
def instagram_login(username, password, secret_key_2fa=None):
```

**Target Function Signature:**
```python
def instagram_login(username, password, secret_key_2fa=None, proxy_url=None):
```

---

### Step 2.6 - Update Client initialization to use proxy

**Phase:** 2
**Effort:** 5 min
**File:** `utils.py`
**Type:** Code Modification
**Location:** Client creation (line 69)

**Requirements:**
- Modify Client instantiation to accept proxy parameter
- Use conditional: `Client(proxy=proxy_url) if proxy_url else Client()`
- Alternative: `Client(proxy=proxy_url)` (instagrapi accepts proxy=None)
- Maintain all existing initialization logic

**Acceptance Criteria:**
- [ ] Client created with proxy if proxy_url provided
- [ ] Client created without proxy if proxy_url is None
- [ ] Existing session/login logic unchanged
- [ ] No breaking changes to function behavior

**Current Code:**
```python
cl = Client()
```

**Target Code:**
```python
cl = Client(proxy=proxy_url) if proxy_url else Client()
```

**Alternative Target (simpler):**
```python
cl = Client(proxy=proxy_url)
```

---

### Step 2.7 - Add proxy logging in instagram_login()

**Phase:** 2
**Effort:** 5 min
**File:** `utils.py`
**Type:** Code Addition
**Location:** After Client initialization (line 69-70)

**Requirements:**
- Log proxy usage when proxy_url provided
- Use mask_proxy_url() for safe credential masking
- Log message: "Using proxy: {masked}"
- No logging if proxy_url is None
- Add mask_proxy_url() helper function to utils.py

**Acceptance Criteria:**
- [ ] mask_proxy_url() function added to utils.py
- [ ] Proxy usage logged with masked credentials
- [ ] No logging when proxy_url is None
- [ ] Log message includes masked proxy URL
- [ ] Credentials not visible in any log output

**Code Template:**
```python
def mask_proxy_url(proxy_url):
    """Mask credentials in proxy URL for safe logging."""
    if not proxy_url:
        return None
    if '@' in proxy_url:
        scheme_end = proxy_url.find('://') + 3
        at_pos = proxy_url.find('@')
        return proxy_url[:scheme_end] + '***' + proxy_url[at_pos:]
    return proxy_url

# In instagram_login() after Client creation:
if proxy_url:
    masked = mask_proxy_url(proxy_url)
    print(f"Using proxy: {masked}")
```

---

### Step 2.8 - Update instagram_login() docstring

**Phase:** 2
**Effort:** 5 min
**File:** `utils.py`
**Type:** Documentation
**Location:** Function docstring

**Requirements:**
- Document all parameters including proxy_url
- Include proxy format notes
- Document return value
- Keep existing documentation accurate

**Acceptance Criteria:**
- [ ] Docstring includes proxy_url parameter
- [ ] Format documented (http://[user:pass@]host:port)
- [ ] Optional nature documented
- [ ] No breaking changes to existing docstring structure

**Target Docstring:**
```python
"""
Attempts to login to Instagram using either the provided session information
or the provided username and password.

Args:
    username (str): Instagram username
    password (str): Instagram password
    secret_key_2fa (str, optional): 2FA secret key
    proxy_url (str, optional): Proxy URL (http://[user:pass@]host:port or socks5://host:port)

Returns:
    Client: Authenticated instagrapi Client instance
"""
```

---

### Step 2.9 - Update instagram_login() call in scrape_user_posts.py

**Phase:** 3
**Effort:** 5 min
**File:** `scrape_user_posts.py`
**Type:** Code Integration
**Location:** Login section (line ~200)

**Requirements:**
- Add proxy_url parameter to instagram_login() function call
- Pass the proxy_url variable loaded in config section (Step 2.4)
- Maintain existing parameters (username, password, secret_key_2fa)
- Use keyword argument format for clarity

**Acceptance Criteria:**
- [ ] instagram_login() call includes proxy_url parameter
- [ ] proxy_url variable passed from config section
- [ ] Existing parameters unchanged
- [ ] Call compiles without errors

**Current Code:**
```python
insta_client = instagram_login(username, password, secret_key_2fa=secret_key_2fa)
```

**Target Code:**
```python
insta_client = instagram_login(username, password,
                               secret_key_2fa=secret_key_2fa,
                               proxy_url=proxy_url)
```

---

### Step 2.10 - Verify proxy configuration flow

**Phase:** 3
**Effort:** 10 min
**File:** Testing
**Type:** Integration Testing
**Location:** Local environment

**Requirements:**
- Verify validate_proxy_url() function called in config section
- Verify proxy_url variable passed through to instagram_login()
- Verify flow with PROXY_URL set (valid format)
- Verify flow with PROXY_URL unset
- Verify flow with PROXY_URL invalid format
- Check startup logs for correct messages

**Acceptance Criteria:**
- [ ] No proxy configured → shows "No proxy configured (direct connection)"
- [ ] Valid proxy configured → shows "Proxy configured: http://***@host:port"
- [ ] Invalid proxy configured → shows "Warning: Invalid proxy URL format, ignoring"
- [ ] Configuration flow compiles and runs without errors
- [ ] proxy_url variable has correct type (None or str)
- [ ] instagram_login() receives proxy_url parameter

---

## Step 3: Testing

### Step 3.1 - Test: No Proxy Configured

**Phase:** 4
**Effort:** 5 min
**File:** Test execution
**Type:** Functional Testing
**Scenario:** Backward compatibility - scraper works without PROXY_URL

**Requirements:**
- Remove or comment out PROXY_URL in .env
- Run scraper with typical username/password
- Verify startup message: "No proxy configured (direct connection)"
- Verify scraper functions normally
- Verify no errors related to proxy

**Acceptance Criteria:**
- [ ] Scraper starts without errors
- [ ] Startup log shows "No proxy configured" message
- [ ] Scraper connects to Instagram without proxy
- [ ] Scraper completes successfully (retrieves data)
- [ ] Backward compatibility verified

**Test Steps:**
1. Set PROXY_URL= (empty) or remove from .env
2. Run: `python scrape_user_posts.py`
3. Observe startup logs
4. Verify scraper functionality

---

### Step 3.2 - Test: Valid Proxy Configured

**Phase:** 4
**Effort:** 10 min
**File:** Test execution
**Type:** Functional Testing
**Scenario:** Proxy routing works when PROXY_URL set

**Requirements:**
- Set PROXY_URL to valid proxy (if available for testing)
- Run scraper
- Verify startup message: "Proxy configured: http://***@host:port" (masked)
- Verify proxy URL credentials masked (not visible)
- Verify requests route through proxy
- Verify scraper completes successfully

**Acceptance Criteria:**
- [ ] Startup log shows "Proxy configured: http://***@host:port"
- [ ] Credentials masked with *** in log output
- [ ] Scraper connects through proxy
- [ ] Scraper completes successfully
- [ ] Full proxy URL never visible in logs or console

**Test Steps:**
1. Set PROXY_URL to valid proxy URL (with credentials if applicable)
2. Run: `python scrape_user_posts.py`
3. Observe startup logs (verify masking)
4. Monitor network traffic (verify routing through proxy)
5. Verify data retrieval success

**Note:** Test may require access to test proxy server. Can be skipped in environments without proxy access.

---

### Step 3.3 - Test: Invalid Proxy URL Format

**Phase:** 4
**Effort:** 5 min
**File:** Test execution
**Type:** Functional Testing
**Scenario:** Invalid proxy URL handled gracefully

**Requirements:**
- Set PROXY_URL to invalid value (e.g., "not-a-url" or "missing:port")
- Run scraper
- Verify warning message shown (not error)
- Verify scraper continues without proxy
- Verify graceful degradation

**Acceptance Criteria:**
- [ ] Startup log shows warning (not error)
- [ ] Scraper continues to run
- [ ] Falls back to direct connection (no proxy)
- [ ] Scraper completes successfully
- [ ] No unhandled exceptions

**Test Steps:**
1. Set PROXY_URL to invalid format (e.g., "not-a-url")
2. Run: `python scrape_user_posts.py`
3. Observe startup logs (should show warning)
4. Verify scraper continues and completes
5. Check that direct connection used

**Test Cases:**
- PROXY_URL=invalid-no-colon
- PROXY_URL=192.168.1.1 (no port)
- PROXY_URL=://host:port (invalid scheme)
- PROXY_URL=/path/to/proxy (looks like file path)

---

### Step 3.4 - Test: Unreachable Proxy

**Phase:** 4
**Effort:** 10 min
**File:** Test execution
**Type:** Error Handling Testing
**Scenario:** Unreachable proxy shows appropriate error

**Requirements:**
- Set PROXY_URL to unreachable proxy (e.g., localhost:9999 if not running)
- Run scraper
- Verify connection error from instagrapi
- Verify error handling and appropriate message
- Verify behavior (continue or fail gracefully)

**Acceptance Criteria:**
- [ ] Error message shown when proxy unreachable
- [ ] Error message includes helpful context
- [ ] Scraper exits gracefully (not crash)
- [ ] Error traceable to proxy issue (not Instagram login)

**Test Steps:**
1. Set PROXY_URL to unreachable proxy (e.g., http://127.0.0.1:9999)
2. Run: `python scrape_user_posts.py`
3. Observe error message
4. Verify error handling behavior
5. Check error clarity and usefulness

**Note:** This test verifies that instagrapi's built-in error handling works. Our code should let instagrapi exceptions propagate naturally.

---

## Step 4: Code Review

### Step 4.1 - Code Review: All Changes

**Phase:** 4
**Effort:** 15 min
**File:** Code review process
**Type:** Quality Assurance

**Requirements:**
- Review all code changes for correctness
- Verify no syntax errors or breaking changes
- Verify backward compatibility maintained
- Verify security best practices (credential masking)
- Verify code follows project standards
- Verify error handling appropriate

**Acceptance Criteria:**
- [ ] No syntax errors
- [ ] No breaking changes
- [ ] Backward compatible (PROXY_URL optional)
- [ ] Credentials masked in all logs
- [ ] Code follows project patterns
- [ ] Error handling appropriate
- [ ] Documentation updated
- [ ] Tests pass

**Review Checklist:**
- [ ] validate_proxy_url() correctly validates all formats
- [ ] mask_proxy_url() masks credentials properly
- [ ] instagram_login() accepts proxy parameter
- [ ] Client initialized with proxy correctly
- [ ] Proxy logging masked
- [ ] Main script loads and passes proxy
- [ ] .env.example updated
- [ ] Documentation complete
- [ ] All tests pass

---

## Step 5: Finalize

### Step 5.1 - Update documentation files

**Phase:** 4
**Effort:** 10 min
**Files:**
- `docs/setup-and-usage.md`
- `docs/CHANGELOG.md`

**Requirements:**
- Add "Proxy Configuration (Optional)" section to setup docs
- Include format table and examples
- Add CHANGELOG entry with feature description
- Document all supported proxy formats

**Acceptance Criteria:**
- [ ] setup-and-usage.md includes proxy section
- [ ] Proxy formats documented (HTTP, HTTPS, SOCKS5)
- [ ] Examples provided
- [ ] CHANGELOG updated
- [ ] Documentation clear and complete

**Documentation Updates Needed:**

**docs/setup-and-usage.md - Add Section:**
```markdown
## Proxy Configuration (Optional)

The scraper supports routing requests through a proxy server.

### Configuration

Add to your `.env` file:

```bash
# HTTP proxy with authentication
PROXY_URL=http://username:password@proxy.example.com:8080

# HTTP proxy without authentication
PROXY_URL=http://192.168.1.1:8080

# SOCKS5 proxy
PROXY_URL=socks5://127.0.0.1:1080
```

### Supported Formats

| Format | Example |
|--------|---------|
| HTTP with auth | `http://user:pass@host:port` |
| HTTP without auth | `http://host:port` |
| HTTPS | `https://host:port` |
| SOCKS5 | `socks5://host:port` |
| Bare host:port | `host:port` (auto-prefixed) |

### Notes

- Proxy is optional - scraper works without it
- Invalid proxy URL shows warning and continues without proxy
- Credentials in URL are masked in console output
```

**docs/CHANGELOG.md - Add Entry:**
```markdown
### Added
- Proxy support via `PROXY_URL` environment variable
  - Supports HTTP, HTTPS, and SOCKS5 proxies
  - Optional feature - works without proxy if not configured
  - Credentials masked in console output for security
```

---

### Step 5.2 - Final verification

**Phase:** 4
**Effort:** 5 min
**Type:** Final QA

**Requirements:**
- All 20 tasks completed
- All code changes tested
- All tests passing
- Documentation complete
- No outstanding issues

**Acceptance Criteria:**
- [ ] All tasks marked complete
- [ ] All code changes reviewed
- [ ] All tests passing
- [ ] Documentation updated
- [ ] Ready for commit and merge
- [ ] No unresolved blockers

---

## Summary Table

| Step | Task | Phase | Effort | Status |
|------|------|-------|--------|--------|
| 2.1 | Update .env.example | 1 | 5min | - |
| 2.2 | Create validate_proxy_url() | 1 | 10min | - |
| 2.3 | Implement masked logging | 1 | 5min | - |
| 2.4 | Load PROXY_URL in config | 1 | 10min | - |
| 2.5 | Add proxy_url parameter | 2 | 5min | - |
| 2.6 | Update Client init | 2 | 5min | - |
| 2.7 | Add proxy logging | 2 | 5min | - |
| 2.8 | Update docstring | 2 | 5min | - |
| 2.9 | Update login call | 3 | 5min | - |
| 2.10 | Verify proxy flow | 3 | 10min | - |
| 3.1 | Test: No proxy | 4 | 5min | - |
| 3.2 | Test: Valid proxy | 4 | 10min | - |
| 3.3 | Test: Invalid format | 4 | 5min | - |
| 3.4 | Test: Unreachable proxy | 4 | 10min | - |
| 4.1 | Code review | 4 | 15min | - |
| 5.1 | Update documentation | 4 | 10min | - |
| 5.2 | Final verification | 4 | 5min | - |
| **TOTAL** | **All Tasks** | **1-4** | **~2h** | **Pending** |

---

**Status:** Ready for implementation
**Next Action:** Begin Phase 1 (Steps 2.1-2.4)
