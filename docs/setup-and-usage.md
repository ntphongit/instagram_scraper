# Setup & Usage Guide

## Prerequisites

- Python 3.8+
- Instagram account with credentials
- Optional: 2FA secret (if account uses 2FA)

## Installation

### 1. Clone Repository
```bash
git clone <repository_url>
cd instagram_scraper
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the template:
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
INSTAGRAM_USERNAME=your_username
INSTAGRAM_PASSWORD=your_password
INSTAGRAM_2FA_SECRET=           # Leave empty if no 2FA
TARGET_USERNAME=instagram       # Default target account
MAX_POSTS=300                  # Recommended: 300-400
```

**Important**: Never commit `.env` file with real credentials.

## Usage

### Basic Scraping

```bash
python scrape_user_posts.py
```

This will:
1. Load credentials from `.env`
2. Validate required settings
3. Authenticate to Instagram
4. Scrape posts from TARGET_USERNAME
5. Export data to JSON files

### Configuration Options

| Variable | Default | Purpose |
|----------|---------|---------|
| `INSTAGRAM_USERNAME` | Required | Login username |
| `INSTAGRAM_PASSWORD` | Required | Login password |
| `INSTAGRAM_2FA_SECRET` | Empty | 2FA recovery key |
| `TARGET_USERNAME` | instagram | Account to scrape |
| `MAX_POSTS` | 300 | Max posts to collect |
| `DELAY_MIN` | 30 | Minimum delay between requests (seconds) |
| `DELAY_MAX` | 60 | Maximum delay between requests (seconds) |
| `PROXY_URL` | Empty | Optional proxy URL |

### Output Files

```
medias_{timestamp}.json
  └── All post data (media, captions, metadata)

medias_metadata_{timestamp}.json
  └── Post metadata only
```

## Error Handling

### Missing Credentials
```
ERROR: Missing required environment variables
Please create a .env file with INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD
See .env.example for reference
```
**Fix**: Update `.env` with valid username and password.

### Login Failed
```
ChallengeRequired or LoginRequired error
```
**Fix**:
- Verify credentials are correct
- Check if account is blocked temporarily
- Add 2FA secret if enabled on account
- Try again in 24 hours if detection challenge

### Private Account
```
PrivateError: Target account is private
```
**Fix**: Either follow the account or change TARGET_USERNAME.

## Security Best Practices

1. **Never Share `.env`**: Contains sensitive credentials
2. **Use App Passwords**: Consider using Instagram app-specific password
3. **Enable 2FA**: Recommended if available
4. **Monitor Activity**: Check your Instagram security logs
5. **Rate Limits**: Don't exceed 400 posts per session to avoid temporary blocks

## Troubleshooting

### Connection Issues
- Check internet connection
- Verify Instagram isn't down
- Wait before retrying (may be rate limited)

### Authentication Failures
- Verify username and password
- Check if account has 2FA enabled
- Ensure 2FA_SECRET is correct if enabled
- Try disabling 2FA temporarily if issues persist

### Slow Performance
- Instagram is rate limiting (expected)
- Reduce MAX_POSTS value
- Add delays between requests
- Try at different times of day

## Advanced Configuration

### Resume from Last Checkpoint
Check `scrape_user_posts.py` for `is_continue_from_last_file` option.

### Custom Target Users
Modify .env:
```
TARGET_USERNAME=username_to_scrape
```

### Batch Processing
Create multiple `.env` files and run script multiple times:
```bash
# env1
python scrape_user_posts.py

# env2 (after .env modification)
python scrape_user_posts.py
```

## State Preservation & Resume

The scraper automatically preserves partial results when interrupted by Instagram challenges, errors, or manual interruption.

### Automatic State Saving

If scraping is interrupted due to:
- `ChallengeRequired`: Instagram verification challenge
- `LoginRequired`: Session expired
- `KeyboardInterrupt`: Manual Ctrl+C
- Other exceptions during scraping

The scraper will:
1. Save all accumulated posts to `results/{username}_user_posts_{timestamp}.json`
2. Save metadata with `next_cursor` to `results/{username}_user_metadata_{timestamp}.json`
3. Set `status` field to indicate interruption type

### Resume from Saved State

To continue scraping from where you left off:

1. Locate the latest metadata file in `results/` directory
2. Edit `scrape_user_posts.py` (around line 73):
   ```python
   is_continue_from_last_file = True
   last_data_file = "results/{username}_user_posts_{timestamp}.json"
   last_metadata_file = "results/{username}_user_metadata_{timestamp}.json"
   ```
3. Run the script again:
   ```bash
   python scrape_user_posts.py
   ```

The scraper will:
- Load existing posts from saved file
- Resume pagination from saved cursor
- Fetch new posts and merge with existing
- Remove duplicates automatically
- Save combined results to new files

### Metadata Status Values

| Status | Meaning | Resume? |
|--------|---------|---------|
| `completed` | Normal completion | No (already complete) |
| `challenge_required` | Instagram verification needed | Yes (after challenge resolved) |
| `login_required` | Session expired | Yes (with fresh login) |
| `interrupted` | Manual stop (Ctrl+C) | Yes |

### Example Workflow

```bash
# First attempt (interrupted by ChallengeRequired)
python scrape_user_posts.py
# Output: Saved 84 posts with cursor to results/

# Resolve challenge on Instagram app/web

# Resume scraping
# (Edit script with is_continue_from_last_file = True)
python scrape_user_posts.py
# Output: Loaded 84 existing posts, fetched 116 new, total 200 posts
```

## Proxy Configuration (Optional)

The scraper supports routing requests through a proxy server.

### Configuration

Add to your `.env` file:

```bash
# HTTP proxy with authentication
PROXY_URL=http://username:password@proxy.example.com:8080

# HTTP proxy without authentication
PROXY_URL=http://192.168.1.1:8080

# SOCKS5 proxy
PROXY_URL=socks5://127.0.0.1:1080
```

### Supported Formats

| Format | Example |
|--------|---------|
| HTTP with auth | `http://user:pass@host:port` |
| HTTP without auth | `http://host:port` |
| HTTPS | `https://host:port` |
| SOCKS5 | `socks5://host:port` |
| Bare host:port | `host:port` (auto-prefixed with http://) |

### Notes

- Proxy is optional - scraper works without it
- Invalid proxy URL shows warning and continues without proxy
- Credentials in URL are masked in console output for security

## Data Analysis

Output JSON can be analyzed with Python:
```python
import json

with open('medias_TIMESTAMP.json') as f:
    data = json.load(f)

for media in data['medias']:
    print(f"Caption: {media['caption']}")
    print(f"Hashtags: {media['hashtags']}")
```
