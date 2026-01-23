from instagrapi import Client
from instagrapi.exceptions import LoginRequired
import pyotp
import os
import json
import re
import datetime
from pydantic import HttpUrl
import time
import random


# Custom JSON encoder to handle datetime and HttpUrl objects
class InstagramMediaEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime.datetime):
            return obj.isoformat()
        if isinstance(obj, HttpUrl):
            return str(obj)
        return super().default(obj)


def get_2fa_code(secret_key):
    """
    Generate a TOTP code for two-factor authentication

    Args:
        secret_key (str): The secret key provided during 2FA setup

    Returns:
        str: Current 2FA code
    """
    totp = pyotp.TOTP(secret_key)
    return totp.now()


def validate_proxy_url(proxy_url):
    """Validate and normalize proxy URL format.

    Args:
        proxy_url: Raw proxy URL from environment

    Returns:
        Normalized proxy URL or None if invalid/empty
    """
    if not proxy_url or not proxy_url.strip():
        return None

    proxy_url = proxy_url.strip()

    # Valid schemes
    valid_schemes = ('http://', 'https://', 'socks5://')

    if not proxy_url.startswith(valid_schemes):
        # Check if it's bare host:port format
        if ':' in proxy_url and '/' not in proxy_url:
            proxy_url = f'http://{proxy_url}'
        else:
            print("Warning: Invalid proxy URL format, ignoring")
            return None

    return proxy_url


def mask_proxy_url(proxy_url):
    """Mask credentials in proxy URL for safe logging.

    Args:
        proxy_url (str): Proxy URL potentially containing credentials

    Returns:
        str: Masked proxy URL with credentials hidden
    """
    if not proxy_url:
        return None
    if '@' in proxy_url:
        # Format: scheme://user:pass@host:port -> scheme://***@host:port
        scheme_end = proxy_url.find('://') + 3
        at_pos = proxy_url.find('@')
        return proxy_url[:scheme_end] + '***' + proxy_url[at_pos:]
    return proxy_url

def instagram_login(username, password, secret_key_2fa=None, proxy_url=None):
    """
    Attempts to login to Instagram using either the provided session information
    or the provided username and password.

    Args:
        username (str): Instagram username
        password (str): Instagram password
        secret_key_2fa (str, optional): 2FA secret key
        proxy_url (str, optional): Proxy URL (http://[user:pass@]host:port)

    Returns:
        Client: Authenticated instagrapi Client instance
    """
    login_via_session = False
    login_via_pw = False
    code_2fa = None
    session_file = "sessions/" + username + "_user_session.json"
    session = None

    # Initialize client with optional proxy
    cl = Client(proxy=proxy_url) if proxy_url else Client()

    if proxy_url:
        # Log proxy usage with masked credentials
        masked = mask_proxy_url(proxy_url)
        print(f"Using proxy: {masked}")

    # Check file exists
    if os.path.exists(session_file):
        session = cl.load_settings(session_file)

    if secret_key_2fa:
        code_2fa = get_2fa_code(secret_key_2fa)

    if session:
        try:
            print("Use session to login to username %s, session file: %s" % (username, session_file))
            cl.set_settings(session)
            if code_2fa:
                cl.login(username, password, verification_code=code_2fa)
            else:
                cl.login(username, password)

            # check if session is valid
            try:
                cl.get_timeline_feed()

                return cl
            except LoginRequired:
                print("Session is invalid, need to login via username and password")

                old_session = cl.get_settings()

                # use the same device uuids across logins
                cl.set_settings({})
                cl.set_uuids(old_session["uuids"])

                if code_2fa:
                    cl.login(username, password, verification_code=code_2fa)
                else:
                    cl.login(username, password)
                
                # Remove the session file if it exists
                if os.path.exists(session_file):
                    os.remove(session_file)

                # Save the session file
                cl.dump_settings(session_file)
                login_via_session = True

                return cl
        except Exception as e:
            print("Couldn't login user using session information: %s" % e)

    if not login_via_session:
        try:
            print("Attempting to login via username and password. username: %s and code_2fa: %s" % (username, code_2fa) )
            if code_2fa:
                if cl.login(username, password, verification_code=code_2fa):
                    # Save the session file
                    cl.dump_settings(session_file)
                    login_via_pw = True

                    return cl
            else:
                if cl.login(username, password):
                    # Save the session file
                    cl.dump_settings(session_file)
                    login_via_pw = True

                    return cl
        except Exception as e:
            print("Couldn't login user using username and password: %s" % e)

    if not login_via_pw and not login_via_session:
        raise Exception("Couldn't login user with either password or session")

    return cl

def get_hashtag_medias(client, hashtag_name, max_posts, initial_cursor=None, tab_key='recent'):
    """
    Fetch a specific number of media items for a Instagramhashtag
    
    Args:
        client: Instagram client
        hashtag_name (str): Hashtag to fetch media for (without #)
        max_posts (int): Maximum number of posts to fetch
        initial_cursor (str, optional): Pagination cursor to start from
        tab_key (str): Tab to fetch from ('recent' or 'top')
        
    Returns:
        tuple: (list of media items, next cursor)
    """
    medias = []
    next_cursor = initial_cursor
    remaining_posts = max_posts
    max_posts_per_chunk = 32
    unique_medias_ids = set()
    current_scraped_medias_count = 0
    max_loop_without_new_medias = 5    # If no new medias in 10 loops, break the loop
    loop_without_new_medias = 0
    
    try:
        while remaining_posts > 0:
            if next_cursor:
                chunk_medias, next_cursor = client.hashtag_medias_v1_chunk(
                    hashtag_name, 
                    max_amount=max_posts_per_chunk, 
                    tab_key=tab_key, 
                    max_id=next_cursor
                )
            else:
                chunk_medias, next_cursor = client.hashtag_medias_v1_chunk(
                    hashtag_name, 
                    max_amount=max_posts_per_chunk, 
                    tab_key=tab_key
                )
            
            if not chunk_medias:
                break  # No more media items available
            
            # Loop through the chunk medias and add them to the medias list if they are not already in the list
            for media in chunk_medias:
                if media.pk not in unique_medias_ids:
                    # PK is real ID of media in Instagram
                    unique_medias_ids.add(media.pk)

                    # Convert media and add some fields to a dictionary
                    media_dict = media.model_dump()
                    if media.code:
                        media_dict["ig_url"] = "https://www.instagram.com/p/" + media.code
                    if media.caption_text:
                        # Add hashtags to the media dictionary
                        media_dict["ig_hashtags"] = extract_hashtags(media.caption_text)
                        
                    medias.append(media_dict)
                else:
                    print("Media ID %s already exists in the list, skipping" % media.pk)
            
            # Check if there are no new medias in the chunk
            if current_scraped_medias_count == len(medias):
                loop_without_new_medias += 1
                if loop_without_new_medias > max_loop_without_new_medias:
                    print("No new medias in the current chunk, breaking the loop after trying %s times" % loop_without_new_medias)
                    break
                else:
                    print("No new medias in the current chunk, waiting 4 seconds before continuing (loop: %s/%s)" % (loop_without_new_medias, max_loop_without_new_medias))
                    time.sleep(4)
            else:
                loop_without_new_medias = 0

            # Calculate the remaining posts
            remaining_posts = max_posts - len(medias)
            current_scraped_medias_count = len(medias)
            
            if not next_cursor:
                break  # No more pages available
            
            # Debug
            print("Current chunk medias length: %s on #%s" % (len(chunk_medias), hashtag_name))
            print("Scraped medias length: %s" % len(medias))
            print("Remaining scraping medias: %s and next cursor: %s" % (remaining_posts, next_cursor))
            print("--------------------------------")
            
            # Add a random delay between chunks
            time.sleep(random.uniform(20, 30))  
    
    except KeyboardInterrupt:
        print("\nKeyboard interrupt detected in get_hashtag_medias function")
        print(f"Returning {len(medias)} medias collected so far")
        # Return the data collected so far and the current cursor
        return medias, next_cursor
        
    return medias, next_cursor

def extract_hashtags(text):
    """
    Extract hashtags from Instagram text/caption
    
    Args:
        text (str): Instagram caption or text containing hashtags
        
    Returns:
        list: List of hashtags without the # symbol
    """
    if not text:
        return []
        
    # Pattern to match hashtags
    # This matches # followed by Unicode word characters and handles non-ASCII characters
    # like Polish characters (ś, ń, etc.)
    hashtag_pattern = r'#([^\s#@]+)'
    
    # Find all hashtags in the text
    hashtags = re.findall(hashtag_pattern, text)
    
    # Convert all hashtags to lowercase for consistency
    hashtags = [tag.lower() for tag in hashtags]
    
    return hashtags

def extract_mentions(text):
    """
    Extract user mentions from Instagram text/caption
    
    Args:
        text (str): Instagram caption or text containing mentions
        
    Returns:
        list: List of usernames mentioned without the @ symbol
    """
    if not text:
        return []
        
    # Pattern to match mentions
    mention_pattern = r'@(\w+)'
    
    # Find all mentions in the text
    mentions = re.findall(mention_pattern, text)
    
    return mentions

def save_medias_to_file(medias, file_path):
    """
    Save the medias to a file
    """
    # Write the medias to the results file
    with open(file_path, 'w', encoding='utf-8') as f:
        # Write the medias to the results file
        json.dump(medias, f, cls=InstagramMediaEncoder, ensure_ascii=False, indent=4)

def save_metadata_to_file(metadata, file_path):
    """
    Save the metadata to a file
    """
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, cls=InstagramMediaEncoder, ensure_ascii=False, indent=4)


