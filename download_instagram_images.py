import json
import os
import requests
import time
import random
import argparse
from tqdm import tqdm
from urllib.parse import urlparse
from pathlib import Path

is_download_images_from_dir = False      # Download images from directory OR file
input_json_dir = "results"
# input_json_file = "results/solotourism_instagram_hashtag_2025-06-08-16-57-53.json"
input_json_file = "results/travelcoup_user_posts_2026-01-23-15-54-07.json"
images_output_dir = "images"
limit_of_images_to_download = None   # None for all images

def create_directory(directory):
    """Create directory if it doesn't exist"""
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"Created directory: {directory}")

def get_filename_from_url(url, media_id=None, index=None):
    """Extract filename from URL or create one based on media_id"""
    parsed_url = urlparse(url)
    path = parsed_url.path
    
    # Try to get filename from URL
    filename = os.path.basename(path)
    
    # If URL doesn't have a clear filename with extension, create one using media_id
    if not filename or '.' not in filename:
        extension = '.jpg'  # Default to jpg
        if media_id:
            filename = f"{media_id}{extension}"
        else:
            filename = f"instagram_image_{index}{extension}"
    
    return filename

def download_image(url, save_path, timeout=60, max_retries=3):
    """Download image from URL with retry logic"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, stream=True, timeout=timeout)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return True
        
        except requests.exceptions.RequestException as e:
            # Skip 403 error and continue to the next image
            if e.response.status_code == 403:
                print(f"Skipping 403 error: {e}")
                return False
            else:
                print(f"Attempt {attempt+1}/{max_retries} failed: {e}")
                if attempt < max_retries - 1:
                    # Add exponential backoff with jitter
                    sleep_time = (2 ** attempt) + random.uniform(0, 1)
                    print(f"Retrying in {sleep_time:.2f} seconds...")
                    time.sleep(sleep_time)
                else:
                    print(f"Failed to download image after {max_retries} attempts")
                    return False

def download_instagram_images(json_file, output_dir, limit=None):
    """
    Download Instagram images from a JSON file
    
    Args:
        json_file (str): Path to JSON file containing Instagram media data
        output_dir (str): Directory to save downloaded images
        limit (int, optional): Maximum number of images to download
    """
    # Create output directory if it doesn't exist
    create_directory(output_dir)
    
    # Load JSON data
    print(f"Loading data from {json_file}...")
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Check if data is a list
    if not isinstance(data, list):
        print("Error: JSON data is not a list. Expected an array of media items.")
        return
    
    print(f"Found {len(data)} media items in the JSON file")
    
    # Set limit if provided
    if limit:
        data = data[:limit]
        print(f"Limiting download to {limit} images")
    
    # Counter for successful downloads
    successful_downloads = 0
    skipped_items = 0
    
    # Process each media item
    for i, item in enumerate(tqdm(data, desc="Downloading images")):
        try:
            # Check if item has image_versions2 and candidates
            if "image_versions2" not in item or "candidates" not in item["image_versions2"] or not item["image_versions2"]["candidates"]:
                skipped_items += 1
                continue

            # Check if candidates is a list
            if not isinstance(item["image_versions2"]["candidates"], list):
                skipped_items += 1
                continue
            
            # Get the URL from the first candidate
            image_url = item["image_versions2"]["candidates"][0]["url"]
            
            # Get media ID for filename
            media_id = item.get("pk", None) or item.get("id", None)
            
            # Generate filename
            filename = get_filename_from_url(image_url, media_id, i)
            
            # Create save path
            save_path = os.path.join(output_dir, filename)

            # Check if the image already exists
            if os.path.exists(save_path):
                # print(f"Image already exists: {save_path}")
                # Check 'ig_image_local_path' is exist
                if 'ig_image_local_path' in data[i] and data[i]['ig_image_local_path']:
                    skipped_items += 1
                    continue
                else:
                    successful_downloads += 1
                    data[i]['ig_image_local_path'] = save_path

            else:
                # Image not exist in the local path, download the image
                if download_image(image_url, save_path):
                    successful_downloads += 1

                    # Add local path of downloaded image to the original JSON file
                    data[i]['ig_image_local_path'] = save_path

                # Add a small delay to avoid rate limiting
                time.sleep(random.uniform(0.5, 2))

        except KeyError as e:
            print(f"KeyError: {e} - Item structure may be different than expected")
            continue
        except Exception as e:
            print(f"Error processing item {i}: {e}")
            continue
    
    # Remove items that don't have 'ig_image_local_path'
    data = [item for item in data if 'ig_image_local_path' in item]

    # Save the updated JSON file
    # Change json_file path to the parent of output_dir
    parent_dir = str(Path(output_dir).parent)
    result_json_file = os.path.join(parent_dir, os.path.basename(json_file))
    # Add suffix "_images" to the result_json_file filename
    result_json_file = os.path.splitext(result_json_file)[0] + "_images.json"
    with open(result_json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"\nDownload complete!")
    print(f"Successfully downloaded: {successful_downloads} images")
    print(f"Skipped items: {skipped_items}")
    print(f"Images saved to: {os.path.abspath(output_dir)}")
    print(f"Updated JSON saved to: {os.path.abspath(result_json_file)}")

def process_instagram_images(input_json_file, images_output_dir="images", limit=None):
    """
    Process Instagram images from a JSON file
    
    Args:
        input_json_file (str): Path to JSON file containing Instagram media data
        images_output_dir (str): Base directory to save downloaded images
        limit (int, optional): Maximum number of images to download
    """
    try:
        # Check file exists
        if not os.path.exists(input_json_file):
            print(f"Error: File {input_json_file} does not exist")
            return
        
        # Create output directory with hashtag
        # Get hashtag from json_file
        hashtag = os.path.basename(input_json_file).split("_")[0]
        if hashtag:
            output_dir = os.path.join(images_output_dir, hashtag)
        else:
            output_dir = images_output_dir

        # Download images
        download_instagram_images(input_json_file, output_dir, limit=limit)
    except KeyboardInterrupt:
        print("\nDownload interrupted by user. Exiting...")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    try:
        if is_download_images_from_dir:
            # Access input_json_dir and process all json files in the directory
            for file in os.listdir(input_json_dir):
                if file.endswith(".json"):
                    input_json_file = os.path.join(input_json_dir, file)
                    # Process to download images from the json file
                    process_instagram_images(input_json_file, images_output_dir, limit=limit_of_images_to_download)
        else:
            # Process to download images from the json file
            process_instagram_images(input_json_file, images_output_dir, limit=limit_of_images_to_download)
    except KeyboardInterrupt:
        print("\nDownload interrupted by user. Exiting...")
    except Exception as e:
        print(f"An error occurred: {e}") 
