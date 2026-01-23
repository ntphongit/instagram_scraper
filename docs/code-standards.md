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

#### utils.py
- `instagram_login()`: Authenticate with Instagram
- `save_medias_to_file()`: Export media data
- `save_metadata_to_file()`: Export post metadata
- `extract_hashtags()`: Parse hashtags from captions
- `InstagramMediaEncoder`: JSON encoder for media objects

### Configuration Files

#### .env & .env.example
Environment variables for secure credential management:
```
INSTAGRAM_USERNAME=<account_username>
INSTAGRAM_PASSWORD=<account_password>
INSTAGRAM_2FA_SECRET=<2fa_secret_or_empty>
TARGET_USERNAME=<target_account>
MAX_POSTS=<number>
```

## Code Quality Guidelines

### Python Style
- Follow PEP 8 conventions
- Use meaningful variable and function names
- Add docstrings for complex functions
- Handle exceptions explicitly (don't catch all)

### Error Handling
```python
# Validate before attempting operations
if not username or not password:
    print("ERROR: Missing required environment variables")
    sys.exit(1)

# Specific exception handling
except LoginRequired:
    # Handle login failure
except ChallengeRequired:
    # Handle 2FA challenge
```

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
