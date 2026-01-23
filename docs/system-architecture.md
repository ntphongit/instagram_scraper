# System Architecture

## Overview

Instagram Scraper is a command-line tool that authenticates to Instagram and collects user post data with secure credential management.

## Architecture Diagram

```
User (CLI)
    |
    v
scrape_user_posts.py (Main Entry Point)
    |
    +-- Environment Configuration Layer
    |   ├── Load .env file (python-dotenv)
    |   ├── Validate credentials
    |   └── Proxy validation (optional)
    |
    +-- Instance Creation (Phase 1)
    |   └── scraper = InstagramScraper()  # State management
    |
    +-- Network Layer (Phase 5: Proxy Support)
    |   ├── HTTP/HTTPS/SOCKS5 proxy support
    |   ├── Credential masking for safe logging
    |   └── Backward compatible (direct connection default)
    |
    +-- Authentication Layer
    |   ├── utils.instagram_login()
    |   ├── Handle 2FA if enabled
    |   ├── Route through proxy if configured
    |   └── Connect to Instagram API
    |
    +-- State Management Layer (Phase 1: InstagramScraper)
    |   ├── scraper.target_username, scraper.user_id
    |   ├── scraper.medias, scraper.next_cursor (persistent)
    |   ├── scraper.data_file, scraper.metadata_file (output paths)
    |   └── Instance attributes survive exceptions
    |
    +-- Data Collection Layer
    |   ├── scraper.get_user_medias_paginated()
    |   ├── Updates: scraper.medias, scraper.next_cursor
    |   ├── Fetch user profile
    |   ├── Iterate through posts with pagination
    |   ├── Extract media and metadata
    |   └── Respect rate limits
    |
    +-- Data Processing Layer
    |   ├── extract_hashtags()
    |   ├── Encode media objects
    |   └── Prepare for export
    |
    +-- Exception Handling + State Preservation (Phase 1)
    |   ├── ChallengeRequired → scraper.save_progress()
    |   ├── LoginRequired → scraper.save_progress()
    |   ├── KeyboardInterrupt → scraper.save_progress()
    |   ├── Accesses: scraper.medias, scraper.next_cursor (never lost)
    |   └── Persists: Posts file, cursor in metadata
    |
    +-- Data Export Layer
    |   ├── scraper.save_progress()
    |   ├── save_medias_to_file(scraper.medias)
    |   ├── save_metadata_to_file() with next_cursor
    |   └── Output JSON files
    |
    v
Output Files (JSON) + Resume Capability
    ├── medias_*.json (partial or complete)
    ├── medias_metadata_*.json (includes next_cursor)
    └── Can resume from next_cursor on restart
```

## Component Details

### 0. State Management (Phase 1: InstagramScraper Class)
**Responsibility**: Maintain scraping state across exceptions and function boundaries

**Architecture**:
```python
class InstagramScraper:
    """Instance attributes persist across exception boundaries"""

    # Scraping state - survives exceptions
    self.medias: List[dict]           # Accumulated post data
    self.combined_medias: List[dict]  # Posts + resumed data
    self.next_cursor: str | None      # Pagination cursor
    self.unique_media_ids: Set[int]   # Deduplication

    # User context
    self.user_info: UserObject        # Instagram user
    self.target_username: str         # Target account
    self.user_id: int                 # User PK

    # Persistence
    self.data_file: str               # Output: medias_*.json
    self.metadata_file: str           # Output: medias_metadata_*.json

    # Progress
    self.chunk_count: int             # Chunks fetched
    self.stale_loop_count: int        # Empty chunk counter
```

**Methods**:
1. `get_user_medias_paginated(client, max_posts, initial_cursor=None)`
   - Fetches posts with pagination
   - Updates: self.medias, self.next_cursor
   - Handles: Rate limits (exponential backoff), stale loops, interrupts

2. `save_progress(status="interrupted")`
   - Persists: medias to data_file, cursor to metadata_file
   - Triggered by: Exception handlers, KeyboardInterrupt
   - Ensures: No data loss even when exceptions occur

**Why This Solves the Problem**:
- Before (Phase 0): get_user_medias_paginated() returned tuple, assigned to locals
  - On exception: locals destroyed, return values lost
  - Result: 84 posts lost, cursor lost

- After (Phase 1): get_user_medias_paginated() updates instance state
  - On exception: Instance attributes already updated, survive exception
  - Result: All accumulated posts accessible in handler, cursor preserved

### 1. Configuration Management
**Responsibility**: Load and validate configuration from environment

**Components**:
- `.env` file (local, not version controlled)
- `python-dotenv` library
- Validation logic in `scrape_user_posts.py`

**Configuration Elements**:
- Authentication: INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD, INSTAGRAM_2FA_SECRET
- Targeting: TARGET_USERNAME, MAX_POSTS
- Rate Limiting: DELAY_MIN, DELAY_MAX (configurable random delays)
- Network: PROXY_URL (optional, Phase 5)

**Security**:
- Credentials never hardcoded
- `.env` excluded from git
- Proxy credentials masked in logs
- Validation before use

### 2. Authentication Service (Phase 5: Proxy Support)
**Responsibility**: Securely authenticate with Instagram API, optionally through proxy

**Components**:
- `utils.instagram_login()` function
- `instagrapi` client
- 2FA support via `INSTAGRAM_2FA_SECRET`
- Proxy support: HTTP/HTTPS/SOCKS5
- Credential masking for logging

**Flow**:
```
Credentials & Proxy from .env
    |
    v
Validate proxy URL
    |
    v
instagram_login(proxy_url)
    |
    +-- Initialize client with optional proxy
    |
    +-- Load or create session
    |
    +-- Attempt auth (via proxy if configured)
    |
    +-- If 2FA enabled
    |   └-- Use secret key for challenge
    |
    v
Authenticated Client
```

**Proxy Support** (Phase 5):
- Format: `http://[user:pass@]host:port` or `socks5://host:port`
- Auto-prefixes bare `host:port` as `http://host:port`
- Credentials masked in logs: `http://***@host:port`
- Gracefully ignored if invalid format
- Backward compatible (no proxy = direct connection)

### 3. Data Collection Engine
**Responsibility**: Fetch and process Instagram data

**Components**:
- Post iteration loop
- Media metadata extraction
- Hashtag parsing
- Configurable rate limiting

**Rate Limiting** (Phase 4: Configurable):
- Default max 300-400 posts per session
- Configurable random delays: DELAY_MIN to DELAY_MAX seconds
- Default: 30-60 seconds between requests
- Respects Instagram API limits
- Prevents temporary blocks and detection challenges

### 4. Data Export System
**Responsibility**: Persist collected data to files

**Components**:
- `save_medias_to_file()`: Media data export
- `save_metadata_to_file()`: Metadata export
- `InstagramMediaEncoder`: JSON serialization

**Output Format**:
```json
{
  "medias": [
    {
      "id": "...",
      "caption": "...",
      "hashtags": ["tag1", "tag2"],
      "media_type": "...",
      "taken_at": "..."
    }
  ]
}
```

## Data Flow

### Scraping Flow
```
Start
  |
  v
Load .env & Validate
  |
  v-- If invalid: Exit with error
  |
  +-- If valid
      |
      v
   Authenticate
      |
      v-- If failed: Exit with error
      |
      +-- If successful
          |
          v
       Fetch Target User
          |
          v
       Iterate Posts (up to MAX_POSTS)
          |
          v
       Extract Data
          |
          v
       Process (Hashtags, Encoding)
          |
          v
       Export to Files
          |
          v
       End
```

## Error Handling Strategy (Phase 1: State Preservation)

### Exception Types (5 Total) with State Preservation
1. **LoginRequired**: Invalid credentials
   - User provides wrong username/password
   - State: Instance attributes (medias, cursor) preserved via scraper instance
   - Action: save_progress() to disk, prompt for credential verification
2. **ChallengeRequired**: 2FA or detection challenge (PRIMARY FOCUS)
   - Instagram detects suspicious activity or requires 2FA
   - State: All accumulated posts + pagination cursor saved to disk
   - Action: save_progress() with cursor, use INSTAGRAM_2FA_SECRET or exit gracefully
3. **PrivateError**: Target account is private
   - Target user account is private
   - State: Instance state available in scraper object
   - Action: save_progress(), skip with informative message
4. **UserNotFound**: Target user doesn't exist
   - Target username invalid or deleted
   - State: Instance state available in scraper object
   - Action: save_progress(), verify username and retry
5. **ClientError**: API communication errors
   - Network issues, service unavailable, rate limits
   - State: Instance state preserved during retry logic
   - Action: Implement exponential backoff + retry

### Exponential Backoff Retry Mechanism
**Rate Limit Handling**:
- Detects HTTP 429 (Too Many Requests) responses
- Automatic retry with exponential backoff
- Formula: `wait_time = (2 ^ retry_count) * 30 seconds`

**Retry Progression**:
- Attempt 1: Wait 60 seconds (2^1 * 30)
- Attempt 2: Wait 120 seconds (2^2 * 30)
- Attempt 3: Wait 240 seconds (2^3 * 30)
- Max retries: 3 attempts total

**Benefits**:
- Prevents temporary IP blocks
- Handles brief service outages
- Provides user feedback on retry status
- Optional jitter for distributed loads

### Resume Capability (Phase 1: Instance-Level State Recovery)
**State Management**:
- InstagramScraper class holds all scraping state as instance attributes
- medias: List of accumulated post dictionaries
- next_cursor: Pagination cursor for resuming from last successful position
- unique_media_ids: Set for deduplication
- user_info: Target user Instagram object
- file_path attributes: For direct access in exception handlers

**State Preservation Flow (Phase 1 Solution)**:
```
scraper = InstagramScraper()           # Instance created before any risky ops
    |
    v
scraper.get_user_medias_paginated()    # Updates: scraper.medias, scraper.next_cursor
    |
    v-- Exception occurs (ChallengeRequired, LoginRequired, etc.)
    |
    +-> Exception handler has access to scraper.medias (never lost)
    |
    +-> Exception handler has access to scraper.next_cursor (never lost)
    |
    v
scraper.save_progress(status="challenge_required")  # Persists partial state
    |
    +-> medias saved to data_file (if non-empty)
    |
    +-> metadata saved with next_cursor for resume
    |
    v
User resolves issue (2FA, credentials, etc.)
    |
    v
Restart script with same target_username
    |
    v
Load cursor from metadata JSON
    |
    v
Resume get_user_medias_paginated(initial_cursor=loaded_cursor)
    |
    v
Continue from last successful position
```

**Key Improvement (Phase 1)**:
Previously, local variables in get_user_medias_paginated() were destroyed on exception before assignment to caller scope. Now instance attributes are always accessible, solving the "lost 84 posts" bug.

### Error Handling Flow
1. Catch specific exceptions
2. Determine if retryable (ClientError) or terminal
3. For retryable: Apply exponential backoff
4. For terminal: Log details (no credential exposure)
5. Provide user-friendly error message
6. Exit with appropriate status code

## Security Architecture

### Credential Protection
1. **Storage**: Environment variables only
2. **Validation**: Check before use
3. **Logging**: Never log full credentials or proxy credentials
4. **Proxy Masking**: Credentials shown as `***` in logs
5. **Deletion**: Clear from memory after use

### Proxy Security (Phase 5)
1. **Credential Masking**: `http://user:pass@host:port` → `http://***@host:port` in logs
2. **Validation**: Supports schemes: http, https, socks5
3. **Optional**: Backward compatible, gracefully ignored if invalid
4. **Environment Variable**: PROXY_URL never logged with exposed credentials

### Rate Limiting & Detection Evasion
1. Configurable post limits (300-400 recommended)
2. Random delays between requests
3. Respect Instagram API throttling
4. Handle detection challenges gracefully
5. Proxy rotation support via environment variable

### 2FA Support
- Optional 2FA secret via environment
- Used to auto-respond to authentication challenges
- Fallback to manual input if needed

## Scalability Considerations

### Current Capabilities (Phase 3)
- Single-threaded execution with retry resilience
- Per-session credential storage
- In-memory data processing with cursor tracking
- Session persistence/resumption via cursor state
- Graceful handling of interruptions
- Rate limit recovery via exponential backoff

### Future Scaling
- Parallel account handling
- Database backend for results
- Distributed scraping with centralized state
- Multi-region deployment with load balancing

## Dependencies Map

```
scrape_user_posts.py
  ├── utils.py
  │   └── instagrapi
  ├── dotenv
  ├── logging
  ├── json
  ├── datetime
  └── random
```

## Version Control & Deployment

### Git Structure
```
/
├── .gitignore (excludes .env, sessions, cache)
├── .env.example (template)
├── scrape_user_posts.py
├── utils.py
├── research.py
├── requirements.txt
└── docs/
```

### Deployment
1. Clone repository
2. Copy `.env.example` to `.env`
3. Add credentials to `.env`
4. `pip install -r requirements.txt`
5. `python scrape_user_posts.py`
