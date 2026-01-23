# Instagram Scraping Best Practices & Data Handling Report

## 1. Error Handling Strategy

**Rate Limiting & Detection**
- Implement exponential backoff: start with 1s delay, cap at 60s
- Track HTTP status codes (429=rate limit, 401/403=auth/block, 500=temp error)
- Rotate through 20-50 residential IPs (200 req/hour per IP limit)
- Respect ~4,800 profiles/day per IP ceiling

**Account Block Prevention**
- Mimic human behavior: randomize request delays (2-8s between requests)
- Avoid datacenter IPs (AWS, Google Cloud, DigitalOcean instantly blocked)
- Use high-quality mobile 4G proxies with sticky sessions
- Log all failures; pause scraping on 3+ consecutive 429/403 responses

**Retry Logic**
```python
try:
    response = client.request()
except Exception as e:
    if e.status == 429:
        wait_with_exponential_backoff()
    elif e.status in [401, 403]:
        rotate_proxy_and_account()
    elif e.status == 500:
        retry_after_delay()
```

## 2. Data Storage Formats

**Recommended: SQLite + JSON**
- Use SQLite for persistence + query flexibility
- Store metadata as JSON columns for nested data (captions, hashtags, locations)
- Benefits: zero external DB, portable, better than CSV for relationships

**Schema Pattern**
```sql
CREATE TABLE posts (
  id TEXT PRIMARY KEY,
  user_id TEXT,
  metadata JSON,  -- {caption, hashtags, location, timestamp}
  created_at TIMESTAMP,
  updated_at TIMESTAMP,
  error_count INTEGER DEFAULT 0
);
CREATE INDEX idx_user_id ON posts(user_id);
```

**CSV as Export Only**: Use CSV for reporting/export, not primary storage

**Reference**: [SQLite JSON Best Practices](https://www.beekeeperstudio.io/blog/sqlite-json)

## 3. Pagination Handling

- Use cursor-based pagination (not offset) for large accounts
- Track `end_cursor` from each response; store in metadata
- Resume from last cursor if interrupted (idempotency key: `post_id`)
- Batch process: fetch 12-25 posts/request, pause 3-5s between batches
- For followers/following: paginate in chunks of 50, pause 2-3s between

## 4. Proxy & Delay Configuration

**Recommended Setup**
- Residential proxies only; rotate per 500-1000 requests
- Sticky sessions (same IP for single user session, 24h rotation)
- Base delay: 3-5s between requests; randomize ±30%
- Account cooldown: 24h after 3+ blocks before retry

**Code Pattern**
```python
delay = random.uniform(3, 5)
if request_count % 500 == 0:
    rotate_proxy()
time.sleep(delay)
```

## 5. Legal & Ethical Considerations

**ToS Violation Risk**
- Instagram TOS prohibits automated scraping (explicit)
- California court ruling: public data scraping legally permissible if non-logged-in
- **Risk Level**: High—Meta actively enforces via IP blocks

**Safe Zone**
- Scrape only publicly visible data (no follower lists, private accounts, children's accounts)
- Add metadata: timestamp, source, usage intent
- Comply with data retention policies (delete after 90 days)

**Mitigation**
- Use official Instagram Graph API for business accounts (limited but legal)
- Include user-agent rotation
- Document ethical review in logs

**References**:
- [Instagram Scraping Legal 2025](https://sociavault.com/blog/instagram-scraping-legal-2025)
- [Court Rules on Meta Scraping](https://www.zyte.com/blog/california-court-meta-ruling/)

## Key Recommendations

1. **Use instagrapi with wrapper**: Add circuit breaker pattern for auto-pause on blocks
2. **SQLite + JSON**: Single-file persistence, no DB setup; query JSON with `json_extract()`
3. **Aggressive throttling**: 3-5s delays + proxy rotation = safer than fast scraping
4. **Session persistence**: Save last cursor/state to resume without data duplication
5. **Audit trail**: Log IP, proxy, timestamp, status code for every request

---

**Unresolved Questions**:
- Account pool size needed for target scale? (Depends on daily request volume)
- Backup storage strategy for long-term archival? (Recommend external encrypted backup)
