# Instagrapi Proxy Support Research

## Findings Summary

Instagrapi has built-in proxy support with straightforward configuration mechanisms.

## Configuration Methods

### 1. Initialization Parameter
```python
client = Client(proxy="http://username:password@host:port")
```
- Accepts proxy URL as string during Client instantiation
- Parameter: `proxy: str | None = None`

### 2. Runtime Update
```python
client.set_proxy("http://username:password@host:port")
```
- Dynamic proxy switching via `set_proxy()` method
- Returns `True` on success, `False` if proxy is None

## Proxy URL Format & Features

### URL Structure
- Format: `http://[username:password@]host:port`
- Scheme handling: Auto-prepends `http://` if scheme not provided
- Example with auth: `http://user:pass@192.168.1.1:8080`
- Example without auth: `192.168.1.1:8080` (auto-prefixed to `http://192.168.1.1:8080`)

### Protocol Support
- **HTTP/HTTPS**: Both use same proxy URL
- **SOCKS5**: URL format `socks5://host:port` (supported via requests library)
- **Authentication**: Username:password embedded in URL

## Implementation Details

### Proxy Storage & Application
```python
# Client class attribute
proxy = None

# set_proxy() method applies to both session types
self.public.proxies = self.private.proxies = {
    "http": proxy_href,
    "https": proxy_href,
}
```

### Proxy Usage in Requests
- Applied via `proxies` parameter in all HTTP requests
- Used in both public API requests and private/authenticated requests
- Example: `self.private.request(url, params=params, proxies=self.private.proxies)`

## Error Handling Pattern

```python
try:
    client.login(username, password)
except ProxyError, HTTPError, GenericRequestError, ClientConnectionError:
    # Network-level errors - switch proxy
    client.set_proxy(next_proxy())
except SentryBlock, RateLimitError, ClientThrottledError:
    # Instagram rate limiting - switch proxy
    client.set_proxy(next_proxy())
```

## Best Practices (from examples)

1. **Proxy Rotation**: Use random selection from proxy pool
2. **Error Recovery**: Switch proxies on network/rate-limit failures
3. **No Persistence**: Can call `set_proxy(None)` to disable proxies

## Key Insights

- Proxy support is lightweight and uses requests library's built-in `proxies` parameter
- No special proxy authentication beyond URL-embedded credentials
- Can dynamically switch proxies mid-execution without reinitialization
- Designed for proxy rotation strategies (handling rate limits, bans)

## Limitations & Gaps

- No proxy authentication beyond basic username:password
- No SOCKS5 explicit testing in codebase examples
- No proxy pool management built-in (must implement in consuming code)
- No connection timeout configuration specific to proxies

## Integration Path for Instagram Scraper

1. Add `PROXY_URL` to `.env` configuration
2. Optionally implement proxy pool with rotation logic
3. Pass proxy to Client during initialization
4. Implement error handling for proxy failures with switching mechanism
