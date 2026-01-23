# Instagrapi Research Report

## Overview

Instagrapi is an unofficial Instagram Private API wrapper for Python (5.8k GitHub stars, Python 3.9+). It operates without Selenium using reverse-engineered API endpoints for both web and mobile requests to avoid detection.

## 1. Authentication Methods

### Username/Password Login
```python
from instagrapi import Client

cl = Client()
cl.login("username", "password")
```

### 2FA Handling
- Library supports 2FA via `secret_key_2fa` parameter
- **Current limitation**: Project notes show 2FA causes login failures even with secret key
- Workaround: Disable 2FA on accounts used for scraping
- Challenge resolution: Library includes challenge resolver for Instagram security prompts

### Session Persistence & Reuse
```python
# Save session after login
cl.dump_settings("session.json")

# Load existing session
cl = Client()
cl.load_settings("session.json")
cl.login(USERNAME, PASSWORD)  # Reuses cached session
```
Sessions stored as JSON files enable credential reuse without re-authentication.

## 2. User Media Retrieval Methods

### Primary Methods
- **`user_medias(user_id, amount)`**: Returns list of User media objects (non-paginated)
- **`user_medias_paginated(user_id, amount, end_cursor)`**: Paginated version with cursor support for large datasets
- Both return media objects containing metadata

### Project Experience
- Tested up to 500 posts per hashtag successfully
- 1500+ posts trigger "login_required" errors
- Recommended batch size: 300-500 posts to avoid challenges
- After first challenge: scale down to 400 posts max

## 3. Media Metadata Available

Media objects include:
- `caption`: Post text content
- `taken_at`: Timestamp (Unix format)
- `like_count`: Total likes
- `comment_count`: Total comments
- `media_type`: Photo/Video/Carousel/Reel/IGTV
- `location`: Geolocation data if tagged
- `hashtags`: Extracted from caption
- `user`: Owner info (username, user_id, full_name)
- `ig_id`: Instagram media ID

Hashtag metadata includes:
- `name`: Hashtag text
- `id`: Instagram ID
- `media_count`: Total posts tagged
- `search_surface`: Popularity indicator

## 4. Rate Limiting & Anti-Bot Avoidance

### Library Strategy
- Dynamically switches between Web API and Mobile API requests
- Mimics browser/mobile client behavior
- Implements intelligent request pacing (not documented, observed)

### Project Findings
- Challenge patterns:
  - ~450 posts per account triggers first challenge
  - 3 challenges within session causes suspension
  - Bans typically temporary (hours-days)
- Mitigation strategy: Use multiple accounts, rotate sessions, respect batch limits

### Key Limitation
- Library NOT production-ready for large-scale scraping
- Maintainers recommend **HikerAPI SaaS** for millions daily requests
- Best suited for research/testing with moderate request volume

## 5. Session Management

### Storage Mechanism
- Settings saved as JSON with authentication tokens
- Location: Custom path or default session files
- Allows parallel session management with different accounts

### Implementation Example
```python
# Multiple account sessions
for username in accounts:
    cl = Client()
    session_file = f"sessions/{username}.json"
    try:
        cl.load_settings(session_file)
    except:
        cl.login(username, password)
        cl.dump_settings(session_file)
```

## Critical Constraints

1. **2FA Breaking**: Causes authentication failure - disable if needed
2. **Challenge Sensitivity**: 450+ posts per account triggers challenges
3. **Not Production-Grade**: Frequent API changes break functionality
4. **Detection Risk**: Instagram actively detects/blocks unofficial API usage
5. **Account Risk**: Scraping can result in temporary/permanent bans

## Recommendations

- **Batch Processing**: Limit to 300-500 posts per session
- **Session Rotation**: Use multiple accounts, spread across time
- **Error Handling**: Implement retry logic for ChallengeRequired/LoginRequired exceptions
- **Monitoring**: Track challenge frequency to predict account suspension
- **Alternative**: Consider official Instagram Graph API for business accounts

## Sources

- GitHub: https://github.com/subzeroid/instagrapi
- Project implementation: research.py, utils.py in current repository
