# Changelog

All notable changes to the Instagram Scraper project are documented here.

## [Unreleased]

## [1.1.0] - 2026-01-23 (Phase 2: Data Management)

### Added - Phase 2 Pagination & Session Features

#### Core Functions
- **get_hashtag_medias()**: Paginated hashtag media fetching
  - Pagination support with cursor-based traversal
  - Configurable max posts per fetch
  - Duplicate media detection via unique ID tracking
  - Handles edge cases: empty chunks, no new medias
  - Random delays between requests for rate limiting
  - Returns tuple of (medias list, next_cursor)

- **save_current_data()**: Session persistence helper
  - Saves collected medias to JSON file
  - Saves hashtag metadata and cursor state
  - Interruption-safe data backup
  - Timestamp tracking for recovery

#### Data Management
- Cursor-based pagination for large result sets
- Unique media ID tracking to prevent duplicates
- Session state persistence for resume capability
- Configurable chunk size (32 posts per request)
- Loop detection: break after 5 failed consecutive chunks

#### Error Handling
- KeyboardInterrupt handling in pagination loop
- Graceful partial data return on interruption
- Detailed progress logging during fetch operations

#### Testing
- 36 unit tests passed
- Code review score: 8.5/10
- Comprehensive pagination scenarios covered
- Session recovery validation

### Performance
- Configurable delays between API calls (20-30 seconds)
- Chunk-based fetching reduces memory footprint
- Loop exit strategy after 5 consecutive empty chunks
- Efficient duplicate detection with set-based tracking

## [1.0.0] - 2026-01-23

### Added - Phase 1 Core Infrastructure

#### Core Features
- **scrape_user_posts.py**: Main entry point for Instagram post scraping
  - Loads credentials from environment variables
  - Validates required configuration before authentication
  - Authenticates to Instagram API
  - Collects posts from target user
  - Exports data to timestamped JSON files
  - Supports 2FA authentication

#### Configuration & Security
- **Environment-based Configuration**: Use `.env` file for all credentials
  - `INSTAGRAM_USERNAME`: Bot/scraper account username
  - `INSTAGRAM_PASSWORD`: Account password
  - `INSTAGRAM_2FA_SECRET`: Optional 2FA recovery key
  - `TARGET_USERNAME`: Account to scrape (default: "instagram")
  - `MAX_POSTS`: Rate limit on post collection (default: 300)

- **Credential Validation**: Validation checks before API call attempt
  - Prevents authentication with missing credentials
  - Validates environment variable presence
  - User-friendly error messages

- **python-dotenv Dependency**: Added python-dotenv to requirements.txt
  - Enables secure `.env` file loading
  - Environment variables never hardcoded
  - Git-excluded `.env` file for production credentials

#### Utilities
- **utils.py**: Shared utilities module
  - `instagram_login()`: Authenticate with Instagram API
  - `save_medias_to_file()`: Export media data to JSON
  - `save_metadata_to_file()`: Export post metadata
  - `extract_hashtags()`: Parse hashtags from captions
  - `InstagramMediaEncoder`: Custom JSON encoder for media objects

#### Data Handling
- Post data collection with metadata extraction
- Hashtag parsing from post captions
- JSON export with custom encoding for complex objects
- Timestamped output files for multiple runs
- Rate limiting (recommended 300-400 posts per session)

#### Rate Limiting & Detection Evasion
- Configurable MAX_POSTS parameter
- Random delays between API requests
- Respects Instagram API throttling
- Handles detection challenges gracefully

#### Error Handling
- Graceful handling of authentication failures
- Specific exception handling for Instagram errors
  - `LoginRequired`: Invalid credentials
  - `ChallengeRequired`: 2FA or detection challenge
  - `PrivateError`: Private account target
  - `UserNotFound`: Target account doesn't exist
  - `ClientError`: API communication errors
- User-friendly error messages
- Proper exit codes on failure

#### Logging & Monitoring
- Comprehensive logging framework
- Debug-level logging for troubleshooting
- Log rotation for long-running operations
- Silent credential logging (security)

#### Documentation
- **project-overview-pdr.md**: Project overview and requirements
- **code-standards.md**: Code structure and style guidelines
- **system-architecture.md**: Detailed architecture documentation
- **setup-and-usage.md**: Installation and usage guide
- **development-roadmap.md**: Phased development plan
- **.env.example**: Configuration template

### Changed

### Deprecated

### Removed

### Fixed

### Security
- Credentials never hardcoded in source files
- Environment variables for all sensitive data
- Validation prevents invalid API calls
- `.env` excluded from version control via .gitignore
- 2FA support for enhanced account security

### Performance
- Rate limiting prevents temporary IP blocks
- Random delays between requests
- Efficient JSON serialization
- Minimal memory footprint for data collection

## Version History

### v1.0.0 (Initial Release)
- Core Instagram scraping functionality
- Secure credential management
- Basic data export
- Rate limiting and error handling
