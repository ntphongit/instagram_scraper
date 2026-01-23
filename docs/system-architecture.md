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
- Rate limiting

**Rate Limiting**:
- Default max 300-400 posts per session
- Random delays between requests
- Respects Instagram API limits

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

## Error Handling Strategy

### Authentication Errors
- `LoginRequired`: Credentials invalid
- `ChallengeRequired`: 2FA or detection challenge
- `PrivateError`: Target account is private
- `UserNotFound`: Target user doesn't exist

### Handling
1. Catch specific exceptions
2. Log error details (without exposing credentials)
3. Provide user-friendly error message
4. Exit with appropriate status code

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

### Current Limitations
- Single-threaded execution
- Per-session credential storage
- In-memory data processing

### Future Scaling
- Session persistence/resumption
- Parallel account handling
- Database backend for results
- Distributed scraping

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
