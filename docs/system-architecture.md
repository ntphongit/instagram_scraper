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
    |   └── Validate credentials
    |
    +-- Authentication Layer
    |   ├── utils.instagram_login()
    |   ├── Handle 2FA if enabled
    |   └── Connect to Instagram API
    |
    +-- Data Collection Layer
    |   ├── Fetch user profile
    |   ├── Iterate through posts
    |   ├── Extract media and metadata
    |   └── Respect rate limits
    |
    +-- Data Processing Layer
    |   ├── extract_hashtags()
    |   ├── Encode media objects
    |   └── Prepare for export
    |
    +-- Data Export Layer
    |   ├── save_medias_to_file()
    |   ├── save_metadata_to_file()
    |   └── Output JSON files
    |
    v
Output Files (JSON)
    ├── medias_*.json
    └── medias_metadata_*.json
```

## Component Details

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

**Security**:
- Credentials never hardcoded
- `.env` excluded from git
- Validation before use

### 2. Authentication Service
**Responsibility**: Securely authenticate with Instagram API

**Components**:
- `utils.instagram_login()` function
- `instagrapi` client
- 2FA support via `INSTAGRAM_2FA_SECRET`

**Flow**:
```
Credentials from .env
    |
    v
instagram_login()
    |
    +-- Basic auth attempt
    |
    +-- If 2FA enabled
    |   └-- Use secret key for challenge
    |
    v
Authenticated Client
```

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

## Error Handling Strategy (Phase 3 Enhanced)

### Exception Types (5 Total)
1. **LoginRequired**: Invalid credentials
   - User provides wrong username/password
   - Action: Prompt for credential verification
2. **ChallengeRequired**: 2FA or detection challenge
   - Instagram detects suspicious activity or requires 2FA
   - Action: Use INSTAGRAM_2FA_SECRET or exit gracefully
3. **PrivateError**: Target account is private
   - Target user account is private
   - Action: Skip with informative message
4. **UserNotFound**: Target user doesn't exist
   - Target username invalid or deleted
   - Action: Verify username and retry
5. **ClientError**: API communication errors
   - Network issues, service unavailable, rate limits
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

### Resume Capability (Session Recovery)
**Cursor Persistence**:
- Stores next_cursor in metadata JSON
- Recovers on session restart
- Prevents duplicate processing

**Automatic Recovery Flow**:
```
Session interrupted (KeyboardInterrupt)
    |
    v
Save current state (medias + cursor)
    |
    v
User restarts session
    |
    v
Load last cursor from metadata
    |
    v
Resume from last successful position
```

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
3. **Logging**: Never log full credentials
4. **Deletion**: Clear from memory after use

### Rate Limiting & Detection Evasion
1. Configurable post limits (300-400 recommended)
2. Random delays between requests
3. Respect Instagram API throttling
4. Handle detection challenges gracefully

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
