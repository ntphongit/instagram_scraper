import logging
import os
from dotenv import load_dotenv
from utils import instagram_login, save_medias_to_file, save_metadata_to_file, extract_hashtags, InstagramMediaEncoder
from instagrapi.exceptions import LoginRequired, ChallengeRequired, UserNotFound, ClientError, PrivateError
import datetime
import sys
import json
import time
import random

# Load environment variables from .env file
load_dotenv()

# === CONFIGURATION ===
username = os.getenv('INSTAGRAM_USERNAME')
password = os.getenv('INSTAGRAM_PASSWORD')
secret_key_2fa = os.getenv('INSTAGRAM_2FA_SECRET') or None

# Validate required credentials
if not username or not password:
    print("ERROR: Missing required environment variables")
    print("Please create a .env file with INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD")
    print("See .env.example for reference")
    sys.exit(1)

# Target user to scrape
target_username = os.getenv('TARGET_USERNAME', 'instagram')

# Scraping parameters
max_posts = int(os.getenv('MAX_POSTS', '300'))  # Recommended: 300-400 to avoid challenges

# Resume configuration
is_continue_from_last_file = False
last_data_file = None
last_metadata_file = None

# Setup logging
logger = logging.getLogger()
