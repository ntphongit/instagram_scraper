# Code Standards & Codebase Structure

## Codebase Organization

### Root Level Files

| File | Purpose |
|------|---------|
| `scrape_user_posts.py` | Main entry point for post scraping |
| `research.py` | Research utilities and experimental features |
| `utils.py` | Shared utilities (login, file operations, data encoding) |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for environment variables |

### Key Modules

#### scrape_user_posts.py
- Entry point for scraping Instagram user posts
- Loads and validates environment configuration
- Orchestrates authentication and data collection
- Exports results to JSON files

**Key Functions:**
- Environment loading (python-dotenv)
- Credential validation
- Target user configuration
- Rate limiting parameters

#### research.py (Phase 2+)
- Hashtag-based scraping research and implementation
- Main execution flow with pagination support
- Uses `get_hashtag_medias()` for paginated fetching
- Implements `save_current_data()` for session persistence
- Cursor-based resume from interrupted sessions
- Multi-hashtag support with independent pagination

#### utils.py (Phase 1, 2, 3 & 5)
**Core Authentication (Phase 5: Proxy Support):**
- `instagram_login()`: Authenticate with Instagram, handle sessions, optional proxy
- `validate_proxy_url()`: Normalize proxy URL, auto-prefix bare host:port
- `mask_proxy_url()`: Mask credentials for safe logging

**Phase 2: Pagination & Data Management**
- `get_hashtag_medias()`: Paginated hashtag media fetching
  - Args: client, hashtag_name, max_posts, initial_cursor, tab_key
  - Returns: (medias_list, next_cursor) tuple
  - Features: Duplicate detection, configurable chunk size, retry logic
- `save_current_data()`: Session persistence helper (in research.py)
  - Args: medias, hashtag_info, next_cursor, hashtag_name, results_file, results_metadata_file
  - Saves medias and metadata for session recovery

**Phase 3: Error Handling & Resilience**
- Comprehensive exception handling (see Error Handling section)
- Exponential backoff on rate limits
- Resume capability via cursor persistence
- All functions include try-catch blocks for robustness

**Data Export:**
- `save_medias_to_file()`: Export media data to JSON
- `save_metadata_to_file()`: Export post metadata and state
- `extract_hashtags()`: Parse hashtags from captions
- `extract_mentions()`: Parse mentions from captions
- `InstagramMediaEncoder`: JSON encoder for media/datetime objects

### Configuration Files

#### .env & .env.example
Environment variables for secure credential management:
```
INSTAGRAM_USERNAME=<account_username>
INSTAGRAM_PASSWORD=<account_password>
INSTAGRAM_2FA_SECRET=<2fa_secret_or_empty>
TARGET_USERNAME=<target_account>
MAX_POSTS=<number>
DELAY_MIN=<minimum_delay_seconds>
DELAY_MAX=<maximum_delay_seconds>
PROXY_URL=<optional_proxy_url>
```

**Phase 5: Proxy Support**
- PROXY_URL optional, backward compatible
- Supports: http://host:port, https://host:port, socks5://host:port
- With credentials: http://user:pass@host:port
- Credentials masked in logs for security

## Code Quality Guidelines

### Python Style
- Follow PEP 8 conventions
- Use meaningful variable and function names
- Add docstrings for complex functions
- Handle exceptions explicitly (don't catch all)

### Error Handling

#### Phase 3: Comprehensive Exception Handling

**5 Exception Types**:
1. **LoginRequired** - Invalid credentials
2. **ChallengeRequired** - 2FA/detection challenge
3. **PrivateError** - Private account target
4. **UserNotFound** - Account doesn't exist
5. **ClientError** - API communication errors

```python
# Validate before attempting operations
if not username or not password:
    print("ERROR: Missing required environment variables")
    sys.exit(1)

# Specific exception handling with retry
max_retries = 3
retry_count = 0
while retry_count < max_retries:
    try:
        result = client.get_hashtag_medias(hashtag)
        break
    except Exception as e:
        retry_count += 1
        if retry_count >= max_retries:
            raise
        # Exponential backoff: 2^retry * 30 seconds
        wait_time = (2 ** retry_count) * 30
        print(f"Retrying in {wait_time}s (attempt {retry_count}/{max_retries})")
        time.sleep(wait_time)
```

#### Exponential Backoff Pattern
- Formula: `wait_time = (2 ^ retry_count) * 30`
- Retries: 60s, 120s, 240s
- Max attempts: 3
- Prevents rate limiting and API throttling

### Security Best Practices
1. Never commit `.env` files with real credentials
2. Use environment variables for all secrets
3. Validate credentials before use
4. Log important events without exposing secrets
5. Respect rate limits to avoid temporary blocks

### File Operations
- Validate file paths before access
- Use datetime for timestamped filenames
- Implement progress tracking for long operations
- Handle encoding properly for special characters

## Dependencies

### Current (Phase 1)
- `instagrapi>=2.0.0` - Instagram API client
- `python-dotenv>=0.21.0` - Environment variable management
- `tqdm>=4.0.0` - Progress bars

### Testing
- `pytest` (for future test suite)

## Development Workflow

1. **Development**: Write code following guidelines above
2. **Testing**: Run test suite before commit
3. **Validation**: Ensure no hardcoded credentials
4. **Commit**: Use conventional commit messages
5. **Documentation**: Update docs if behavior changes

## Logging

```python
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
# Add handlers for file and console output
```

Use logging for:
- Authentication events
- Scraping progress
- Error conditions
- Data export operations

## Performance Considerations

- **Rate Limiting**: Default 300-400 posts per session
- **Delays**: Add random delays between API calls to avoid detection
- **Memory**: Stream large datasets when possible
- **Timeouts**: Set reasonable timeouts for API calls
