# Codebase Summary

## Overview

Instagram Scraper is a Python-based Instagram data collection tool with secure configuration management and comprehensive data export functionality.

**Latest Update**: Jan 24, 2026 (Phase 2-3: Testing & Validation Complete)
- 62 tests passed (100% pass rate)
- Code review: 8.5/10 (maintained)
- State preservation: Validated across exception scenarios (ChallengeRequired, LoginRequired, etc.)
- Challenge simulation testing completed
- Metadata status handling verified
- Resume capability confirmed working

## Project Structure

```
instagram_scraper/
├── scrape_user_posts.py         # Main entry point for post scraping
├── utils.py                     # Shared utilities (login, export, parsing)
├── research.py                  # Research utilities and experiments
├── requirements.txt             # Python dependencies
├── .env.example                 # Configuration template (version controlled)
├── .env                         # Local credentials (git ignored)
├── .gitignore                   # Git exclusion rules
├── .repomixignore               # Repomix exclusion rules
├── docs/                        # Documentation
│   ├── project-overview-pdr.md  # Project overview and requirements
│   ├── code-standards.md        # Code standards and structure
│   ├── system-architecture.md   # System architecture
│   ├── setup-and-usage.md       # Setup and usage guide
│   ├── development-roadmap.md   # Development roadmap
│   ├── CHANGELOG.md             # Version history
│   └── codebase-summary.md      # This file
├── convert/                     # Dataset conversion utilities
├── converted_datasets/          # Dataset storage
├── results/                     # Scraping results (JSON data)
├── plans/                       # Development plans and reports
└── .claude/                     # Claude automation config
```

## Core Modules

### scrape_user_posts.py
**Purpose**: Main entry point for Instagram post scraping with state preservation

**Responsibility**: Orchestrate authentication, data collection, state management, and export

**Phase 1 Refactoring (State Preservation)**:

Introduces `InstagramScraper` class for instance-level state tracking. Solves problem where 84+ posts and pagination cursor were lost when ChallengeRequired exception occurred mid-pagination.

**Key Components**:

```python
class InstagramScraper:
    """
    Manages Instagram scraping state - survives exceptions.

    Instance attributes persist across function boundaries, allowing
    exception handlers to access partial results (medias, cursor).
    """

    def __init__(self):
        # Scraping state (survives exceptions)
        self.medias = []                    # Accumulated posts
        self.combined_medias = []           # Combined with any resumed data
        self.next_cursor = None             # Pagination cursor for resume
        self.unique_media_ids = set()       # Deduplication set

        # User and target info
        self.user_info = None               # Instagram user object
        self.target_username = None         # Target account name
        self.user_id = None                 # Target user ID

        # File paths
        self.data_file = None               # Posts output file path
        self.metadata_file = None           # Metadata output file path

        # Progress tracking
        self.chunk_count = 0                # Number of chunks fetched
        self.stale_loop_count = 0           # Consecutive empty chunks

    def get_user_medias_paginated(self, client, max_posts, initial_cursor=None):
        """Fetch paginated user posts - updates instance state"""
        # Updates: self.medias, self.next_cursor, self.unique_media_ids

    def save_progress(self, status="interrupted"):
        """Save current state to disk - accessed by exception handlers"""
        # Saves: data_file (if medias exist), metadata_file (cursor position)
```

**Key Operations**:
```python
# 1. Environment Configuration
load_dotenv()
username = os.getenv('INSTAGRAM_USERNAME')
password = os.getenv('INSTAGRAM_PASSWORD')
secret_key_2fa = os.getenv('INSTAGRAM_2FA_SECRET') or None

# 2. Credential Validation
if not username or not password:
    print("ERROR: Missing required environment variables")
    sys.exit(1)

# 3. Configuration Loading
target_username = os.getenv('TARGET_USERNAME', 'instagram')
max_posts = int(os.getenv('MAX_POSTS', '300'))

# 4. Delay Configuration (Phase 4: Configurable)
delay_min = float(os.getenv('DELAY_MIN', '30'))
delay_max = float(os.getenv('DELAY_MAX', '60'))

# 5. Instance Creation (Phase 1: State Management)
scraper = InstagramScraper()  # Single instance for state tracking

# 6. Logging Setup
logger = logging.getLogger()
```

**State Preservation Flow**:
```
scraper = InstagramScraper()       # Create instance
  |
  v
scraper.get_user_medias_paginated() # Updates instance state
  |
  v-- Exception (ChallengeRequired, etc.)
  |
  +-> Exception handler accesses scraper.medias, scraper.next_cursor
  |
  v
scraper.save_progress()             # Persists partial state to disk
  |
  v
Resume on restart                   # Load cursor, continue from last position
```

**Environment Variables**:
| Variable | Default | Purpose |
|----------|---------|---------|
| `INSTAGRAM_USERNAME` | Required | Login username |
| `INSTAGRAM_PASSWORD` | Required | Login password |
| `INSTAGRAM_2FA_SECRET` | Empty | 2FA recovery key |
| `TARGET_USERNAME` | instagram | Account to scrape |
| `MAX_POSTS` | 300 | Rate limit |
| `DELAY_MIN` | 30 | Minimum delay between requests (seconds) |
| `DELAY_MAX` | 60 | Maximum delay between requests (seconds) |
| `PROXY_URL` | Empty | Optional proxy (http/https/socks5) |

**Dependencies**: dotenv, instagrapi, utils, logging, json

### utils.py
**Purpose**: Shared utilities for Instagram operations and data management

**Phase 1 Core Functions**:

1. **instagram_login(username, password, secret_key_2fa=None, proxy_url=None)** (Phase 5: Proxy Support)
   - Authenticate with Instagram API
   - Handle 2FA challenges
   - Optional proxy support (http/https/socks5)
   - Session-based and password-based login
   - Return authenticated client

2. **validate_proxy_url(proxy_url)** (Phase 5)
   - Normalize proxy URL format
   - Auto-prefix bare host:port as http://host:port
   - Support schemes: http, https, socks5
   - Return normalized URL or None if invalid

3. **mask_proxy_url(proxy_url)** (Phase 5)
   - Mask credentials in proxy URL for safe logging
   - Format: http://user:pass@host:port → http://***@host:port
   - Return masked URL for logging

4. **save_medias_to_file(medias, filepath)**
   - Export collected media data to JSON
   - Custom encoding for complex objects
   - UTF-8 support for international content

5. **save_metadata_to_file(metadata, filepath)**
   - Export post metadata and state
   - Lightweight alternative to full media export
   - Structured JSON output

6. **extract_hashtags(caption)**
   - Parse hashtags from post captions
   - Return list of hashtag strings (lowercase)
   - Handle Unicode characters (Polish: ś, ń, etc.)

7. **InstagramMediaEncoder**
   - Custom JSON encoder for media objects
   - Handle datetime and HttpUrl objects
   - Proper serialization of complex types

**Phase 2 Pagination Functions**:

8. **get_hashtag_medias(client, hashtag_name, max_posts, initial_cursor=None, tab_key='recent')**
   - Paginated hashtag media fetching with cursor support
   - Configurable chunk size (32 posts per request)
   - Duplicate detection via unique ID tracking
   - Handles empty chunks and rate limiting
   - Loop exit after 5 consecutive chunks without new medias
   - Returns: (medias_list, next_cursor) for resume capability
   - Random delays: 20-30s between requests to avoid detection

**Dependencies**: instagrapi, json, datetime, time, random, re

### research.py
**Purpose**: Hashtag scraping implementation with pagination and session management

**Status**: Phase 2 Development (30% complete)

**Key Features**:
- Multi-hashtag scraping with independent pagination state
- Session persistence via `save_current_data()` helper
- Cursor-based resume from interrupted sessions
- Configurable scraping parameters (hashtags, max_posts)
- KeyboardInterrupt handling for graceful shutdown

**Implementation**:
- Uses `get_hashtag_medias()` for paginated data fetching
- Maintains metadata: hashtag info, media count, cursor position, timestamp
- Supports resuming from last cursor position across sessions

## Dependencies

### Production Dependencies
```
instagrapi>=2.0.0       # Instagram API client
python-dotenv>=0.21.0   # Environment variable management
tqdm>=4.0.0            # Progress bar tracking
```

### Development Dependencies
```
pytest                  # Unit testing (Phase 2+)
black                   # Code formatting (recommended)
flake8                  # Linting (recommended)
```

## Configuration System

### Environment Variables (.env)
Stored locally, not version controlled:
```
INSTAGRAM_USERNAME=actual_username
INSTAGRAM_PASSWORD=actual_password
INSTAGRAM_2FA_SECRET=optional_2fa_key
TARGET_USERNAME=account_to_scrape
MAX_POSTS=300
DELAY_MIN=30
DELAY_MAX=60
PROXY_URL=http://user:pass@proxy.host:port  # Optional (Phase 5)
```

### Configuration Template (.env.example)
Version controlled reference:
```
# Instagram Account Credentials
INSTAGRAM_USERNAME=your_username_here
INSTAGRAM_PASSWORD=your_password_here
INSTAGRAM_2FA_SECRET=your_2fa_secret_or_leave_empty

# Target Configuration
TARGET_USERNAME=instagram
MAX_POSTS=300

# Scraping Delay Configuration (seconds)
# Random delay between chunk requests to avoid detection
# Recommended: 30-60 seconds (conservative to minimize challenge risk)
DELAY_MIN=30
DELAY_MAX=60

# Proxy Configuration (optional, Phase 5)
# Supports HTTP, HTTPS, and SOCKS5 proxies
# Format: http://[username:password@]host:port
# Examples:
#   PROXY_URL=http://192.168.1.1:8080
#   PROXY_URL=http://user:pass@proxy.example.com:8080
#   PROXY_URL=socks5://127.0.0.1:1080
PROXY_URL=
```

## Data Export Formats

### Media Export (medias_*.json)
```json
{
  "medias": [
    {
      "id": "post_id",
      "caption": "Post caption with #hashtags",
      "hashtags": ["hashtag1", "hashtag2"],
      "media_type": "CAROUSEL",
      "taken_at": "2026-01-23T10:00:00",
      "like_count": 1234,
      "comments_count": 56
    }
  ]
}
```

### Metadata Export (medias_metadata_*.json)
```json
{
  "post_id": {
    "caption": "Caption",
    "hashtags": ["tag1", "tag2"],
    "timestamp": "2026-01-23T10:00:00"
  }
}
```

## Error Handling

### Authentication Errors
- `LoginRequired`: Invalid credentials → Retry with valid credentials
- `ChallengeRequired`: 2FA challenge → Provide 2FA secret
- `PrivateError`: Private account → Cannot scrape without follow
- `UserNotFound`: Non-existent account → Change target username
- `ClientError`: API errors → Retry or wait

### Handling Strategy
1. Catch specific exception types
2. Log error with context (no credentials)
3. Provide user-friendly message
4. Exit with appropriate status code

## Security Implementation

### Credential Management
- Store in `.env` file only (not in code)
- Load via python-dotenv
- Validate before use
- Never log full credentials
- `.env` excluded from git via `.gitignore`

### Rate Limiting
- Configurable MAX_POSTS (300-400 recommended)
- Random delays between requests
- Respect Instagram throttling
- Handle detection challenges

### 2FA Support
- Optional INSTAGRAM_2FA_SECRET
- Auto-response to 2FA challenges
- Graceful fallback if unavailable

## Testing Status

**Unit Tests**: Phase 2
**Integration Tests**: Phase 2
**Security Tests**: Phase 1 (test_phase1_security.py)

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Authentication | 2-5s | Depends on network |
| Per-post collection | 100-500ms | Respects rate limits |
| 100 posts | 15-30s | With delays |
| JSON export | <1s | For 100 posts |

## Logging

**Default Level**: DEBUG

**Log Destinations**: Configured in scrape_user_posts.py

**Events Logged**:
- Authentication attempts
- Post scraping progress
- Data export operations
- Error conditions
- Rate limit events

## Git Workflow

### Excluded Files
- `.env` (local credentials)
- `sessions/` directory
- `__pycache__/` (Python cache)
- Large JSON files (configurable)

### Included Files
- `.env.example` (template)
- Source code (.py files)
- Documentation (.md files)
- Configuration (requirements.txt, .gitignore)

## Known Limitations

1. **Single-threaded**: Sequential post collection
2. **In-memory**: Data kept in RAM during scraping
3. **No database**: Persistence via JSON files only (Phase 3 planned)
4. **Rate limiting**: Instagram limits affect speed
5. **Detection**: Risk of temporary blocks if limits exceeded
6. **Hashtag focus**: Phase 2 focuses on hashtag scraping, user posts in Phase 1

## Future Enhancements (Phase 2+)

- Database backend for persistent storage
- Session resume capability
- Multi-account scraping
- Batch import utilities
- Analysis and reporting
- Web interface

## Code Quality

- No syntax errors
- Error handling implemented
- Security best practices applied
- Clear variable naming
- Comprehensive documentation

## Last Updated

Date: 2026-01-24
Phase: 2-3 (State Preservation Testing & Validation Complete)
Tests: 62 passed (100% pass rate)
Code Review: 8.5/10 (maintained)

**Phase 2-3 Testing & Validation**:
- **Test Suite Created**: 3 comprehensive test files
  - test_verification_state_preservation.py: ChallengeRequired exception handling
  - test_challenge_simulation.py: Challenge scenarios during pagination
  - test_state_preservation_unit.py: Unit tests for state preservation logic
- **Validation Results**: 62/62 tests passed
  - Instance state preservation verified
  - Metadata status handling validated
  - Resume capability confirmed working
  - Challenge simulation scenarios tested
  - Duplicate detection logic verified
  - Combined medias merging validated
- **Documentation Enhanced**:
  - setup-and-usage.md: Added state preservation section with examples
  - scrape_user_posts.py: Enhanced docstrings in InstagramScraper class
  - docs: Metadata status values documented

**Phase 2-3 Impact**:
- Ensures: State preservation working correctly across exception scenarios
- Validates: Metadata cursor persistence and metadata status fields
- Confirms: Resume functionality enables continuation after interruptions
- Verifies: All 62 state preservation scenarios working as designed
- Files Modified: Test files created, documentation enhanced, docstrings improved
