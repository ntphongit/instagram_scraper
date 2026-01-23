# Proxy Support Best Practices Research
**Date:** 2026-01-23 | **Focus:** Python Web Scraping Proxy Implementation

## 1. Configuration Patterns

**Environment Variables (Recommended)**
- Store proxy URLs in `.env` file: `PROXY_LIST_FILE=proxies.txt`, `PROXY_TIMEOUT=10`
- Load via `python-dotenv`: `os.getenv('PROXY_LIST_FILE')`
- Keep credentials out of logs; never commit proxy URLs to git

**Config File Approach**
- JSON/YAML config: `{"proxies": ["http://ip:port", ...], "rotation_strategy": "sequential"}`
- Enables runtime reloading without env var changes
- Easier debugging than environment variables

**Proxy Pool Storage**
- CSV/text file with one proxy per line (simplest for parsing)
- Database table for dynamic proxy management
- Remote API endpoint for real-time proxy lists

## 2. Rotation Strategies

| Strategy | Use Case | Implementation |
|----------|----------|-----------------|
| **Sequential** | Round-robin through proxy list | Cycle index through list on each request |
| **Random** | Avoid patterns | `random.choice(proxy_list)` on each request |
| **Time-based** | Rotate every N seconds | Track timestamp, switch at interval |
| **Session-based** | Keep same proxy for session | Rotate only between sessions |
| **Failure-triggered** | Skip failed proxies | Remove proxy after 3 failures, readd after cooldown |

**Hybrid Approach:** Sequential rotation + remove after N consecutive failures + periodic refresh.

## 3. Error Handling for Proxy Failures

**Exception Handling Pattern**
```python
try:
    response = requests.get(url, proxies=proxies, timeout=10)
except (requests.exceptions.ProxyError,
        requests.exceptions.ConnectTimeout,
        requests.exceptions.ReadTimeout) as e:
    # Log error, rotate to next proxy
    # Don't crash; try next proxy in pool
```

**Failure Tracking**
- Count consecutive failures per proxy
- Remove proxy after threshold (e.g., 3 failures)
- Implement cooldown period before retry (exponential backoff)
- Log failed proxies separately for monitoring

**Timeout Management**
- Set explicit timeout (10-30 sec typical): `timeout=15`
- Prevents hanging on unresponsive proxies
- Independent from proxy rotation

## 4. Security Considerations

**Credential Protection**
- Never hardcode proxy URLs with credentials in source code
- Use `.env` + `.gitignore` for proxy auth credentials
- Sanitize error messages (don't leak proxy URLs in stack traces)
- Mask sensitive data in logs: `proxy = "http://***@ip:port"`

**Detection Avoidance**
- Rotate User-Agent headers alongside proxies (different browsers, OS)
- Add random delays between requests (2-5 sec)
- Avoid identical request patterns (headers, referer, cookies)
- Use residential proxies for high-security sites (cost vs. effectiveness trade-off)

**Proxy Source Verification**
- Use reputable proxy providers (Bright Data, Oxylabs, Smartproxy)
- Verify ethical sourcing of residential IPs
- Test proxy legitimacy before use (spot-check IPs for blacklist status)

## 5. Testing Proxy Connectivity

**Pre-flight Validation**
```python
def test_proxy(proxy_url, timeout=10):
    try:
        response = requests.get('http://httpbin.org/ip',
                              proxies={'http': proxy_url},
                              timeout=timeout)
        return response.status_code == 200
    except:
        return False
```

**Batch Testing**
- Test entire pool on startup
- Parallel testing with ThreadPoolExecutor/asyncio
- Remove dead proxies before operations begin
- Periodically revalidate during runtime

**Monitoring Strategy**
- Track success rate per proxy
- Alert on pool failure rate > threshold
- Log geolocation changes (detect proxy rotation)
- Monitor for IP bans (track HTTP 429/403 responses)

## 6. Implementation Recommendations for Instagram Scraper

1. **Start simple:** Sequential rotation from `.env` file → proxy list
2. **Error resilience:** Catch proxy exceptions, rotate on failure
3. **User-Agent rotation:** Pair with proxy rotation for detection avoidance
4. **Logging:** Track proxy success/failure without leaking credentials
5. **Validation:** Test pool connectivity before scraping operations
6. **Backoff:** Implement exponential backoff on repeated 403/429 errors

## References

- [Rotating Proxies in Scrapy: 2 Methods](https://www.webshare.io/academy-article/scrapy-rotating-proxies)
- [How to Rotate Proxies in Python Using Requests and AIOHTTP](https://oxylabs.io/blog/rotate-proxies-python)
- [DOs and DON'Ts of Web Scraping 2026](https://medium.com/@datajournal/dos-and-donts-of-web-scraping-e4f9b2a49431)
- [Python Web Scraping Using Proxies](https://packetstream.io/python-web-scraping-using-proxies/)

## Unresolved Questions
- Does Instagram detection differentiate between datacenter vs. residential proxies? (Requires testing)
- What proxy failure threshold triggers Instagram rate limiting? (Implementation dependent)
- Best user-agent rotation dataset for Instagram (static list vs. live source)?
