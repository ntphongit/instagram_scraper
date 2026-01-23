# Codebase Summary

## Overview

Instagram Scraper is a Python-based Instagram data collection tool with secure configuration management and comprehensive data export functionality.

**Latest Update**: Jan 23, 2026 (Phase 1 Complete)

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
**Purpose**: Main entry point for Instagram post scraping

**Responsibility**: Orchestrate authentication, data collection, and export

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

# 4. Resume Support
is_continue_from_last_file = False
last_data_file = None
last_metadata_file = None

# 5. Logging Setup
logger = logging.getLogger()
```

**Environment Variables**:
| Variable | Default | Purpose |
|----------|---------|---------|
| `INSTAGRAM_USERNAME` | Required | Login username |
| `INSTAGRAM_PASSWORD` | Required | Login password |
| `INSTAGRAM_2FA_SECRET` | Empty | 2FA recovery key |
| `TARGET_USERNAME` | instagram | Account to scrape |
| `MAX_POSTS` | 300 | Rate limit |

**Dependencies**: dotenv, instagrapi, utils, logging, json

### utils.py
**Purpose**: Shared utilities for Instagram operations

**Key Functions**:

1. **instagram_login()**
   - Authenticate with Instagram API
   - Handle 2FA challenges
   - Return authenticated client

2. **save_medias_to_file(medias, filepath)**
   - Export collected media data
   - JSON format with timestamps
   - Handle encoding of complex objects

3. **save_metadata_to_file(medias, filepath)**
   - Export post metadata only
   - Lightweight alternative to full media export
   - Structured JSON output

4. **extract_hashtags(caption)**
   - Parse hashtags from post captions
   - Return list of hashtag strings
   - Handle edge cases (mentions, URLs, etc.)

5. **InstagramMediaEncoder**
   - Custom JSON encoder for media objects
   - Handle instagrapi media types
   - Serialize timestamps and complex fields

**Dependencies**: instagrapi, json, datetime

### research.py
**Purpose**: Research utilities and experimental features

**Status**: Development/testing

**Contents**: Utilities for feature research and testing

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
3. **No persistence**: Can't resume mid-session
4. **Rate limiting**: Instagram limits affect speed
5. **Detection**: Risk of temporary blocks if limits exceeded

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

Date: 2026-01-23
Phase: 1 (Complete)
Files Modified: scrape_user_posts.py created, requirements.txt updated, .env.example created
