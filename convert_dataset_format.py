import json
import os
import re
from datetime import datetime
from urllib.parse import urlparse


def get_filename_from_url(url, media_id=None, index=None):
    """Extract filename from URL or create one based on media_id (similar to download_instagram_images.py)"""
    if not url:
        # If no URL, create filename based on media_id
        if media_id:
            return f"{media_id}.jpg"
        else:
            return f"instagram_image_{index}.jpg"
    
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


def extract_hashtag_from_filename(filename):
    """Extract hashtag from filename with pattern: {hashtag}_instagram_hashtag_{timestamp}_images.json"""
    # Remove directory path if present
    basename = os.path.basename(filename)
    
    # Pattern: {hashtag}_instagram_hashtag_{timestamp}_images.json
    match = re.match(r'^([^_]+)_instagram_hashtag_.*_images\.json$', basename)
    if match:
        return match.group(1)
    
    # Fallback: try to extract anything before the first underscore
    parts = basename.split('_')
    if len(parts) > 1:
        return parts[0]
    
    # Final fallback: remove .json extension
    return basename.replace('.json', '')


def get_tourism_type(hashtag):
    """Determine tourism type based on hashtag"""
    hashtag_lower = hashtag.lower()
    
    # Remove # if present
    if hashtag_lower.startswith('#'):
        hashtag_lower = hashtag_lower[1:]
    
    # Define tourism type mappings
    tourism_types = {
        'conventional': ['tourism', 'travel'],
        'solo': ['solotravel', 'solotourism', 'solotraveler'],
        'slow': ['slowtravel', 'slowtourism'],
        'sustainable': ['sustainabletravel', 'sustainabletourism', 'ecotourism', 'greentourism', 'responsibletravel', 'alternativetourism', 'carbonneutraltourism', 'regenerativetourism', 'responsibletourism', 'responsibletravel']
    }
    
    for tourism_type, hashtags in tourism_types.items():
        if hashtag_lower in hashtags:
            return tourism_type
    
    return 'other'  # Default category for unmatched hashtags


def convert_dataset(input_file, output_file, required_hashtag=None):
    """Convert the dataset to the target format"""
    
    # Auto-detect hashtag from filename if not provided
    if not required_hashtag:
        required_hashtag = extract_hashtag_from_filename(input_file)
        print(f"Auto-detected hashtag from filename: {required_hashtag}")
    
    print(f"Converting {input_file} to target format...")
    print(f"Required hashtag: {required_hashtag}")
    
    # Load input data
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Input file not found: {input_file}")
        return
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return
    
    converted_data = []
    
    for i, item in enumerate(data):
        # Check if the item has the required hashtag
        hashtags = item.get('ig_hashtags', [])
        if required_hashtag not in hashtags:
            continue  # Skip items that don't contain the required hashtag
        
        # Get tourism type for this item
        tourism_type = get_tourism_type(required_hashtag)
        
        # Modify ig_image_local_path to use tourism_type instead of hashtag
        original_path = item.get('ig_image_local_path', '')
        if original_path and os.path.exists(original_path):
            # Extract filename from the original path
            filename = os.path.basename(original_path)
            # Reconstruct path with tourism_type
            modified_path = f"samples/{tourism_type}/{filename}"
        else:
            # Generate filename similar to download_instagram_images.py logic
            media_id = item.get('pk') or item.get('id')
            
            # Try to get image URL for filename generation
            image_url = ""
            if item.get('image_versions2', {}).get('candidates'):
                candidates = item.get('image_versions2', {}).get('candidates', [])
                if candidates:
                    image_url = candidates[0].get('url', '')
            
            # Generate filename using the same logic as download_instagram_images.py
            filename = get_filename_from_url(image_url, media_id, i)
            
            # Create path with tourism_type
            modified_path = f"samples/{tourism_type}/{filename}"
        
        # Create new format according to convert_old_dataset.py specification
        converted_item = {
            'id': (item.get('pk') or item.get('id')),
            'ig_url': item.get('ig_url'),
            'caption_text': item.get('caption_text'),
            'ig_hashtags': hashtags,
            'ig_image_local_path': modified_path,
            'tourism_type': tourism_type
        }
        
        converted_data.append(converted_item)
    
    # Save converted data
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(converted_data, f, indent=2, ensure_ascii=False)
        
        print(f"Converted {len(converted_data)} items from {len(data)} total items")
        print(f"Output saved to: {output_file}")
        
    except Exception as e:
        print(f"Error saving output file: {e}")

def main():
    """Main function"""
    input_file = "images/responsibletravel_instagram_hashtag_2025-06-05-19-26-23_images.json"
    converted_data_dir = "converted_datasets"

    # Create converted_datasets directory if it doesn't exist
    if not os.path.exists(converted_data_dir):
        os.makedirs(converted_data_dir)
        print(f"Created directory: {converted_data_dir}")

    # Generate output filename based on detected hashtag
    detected_hashtag = extract_hashtag_from_filename(input_file)
    output_file = f"{detected_hashtag}_converted_dataset_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"
    
    if not os.path.exists(input_file):
        print(f"Input file not found: {input_file}")
        return
    
    convert_dataset(input_file, os.path.join(converted_data_dir, output_file))

if __name__ == "__main__":
    main() 