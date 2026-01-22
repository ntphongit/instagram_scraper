import json
import re
import os
import sys
from urllib.parse import urlparse

def extract_hashtag_from_filename(filename):
    """Extract required hashtag from filename"""
    # Pattern: dataset_{hashtag}_{number}_instagram-hashtag_{timestamp}.json
    match = re.search(r'dataset_([^_]+)_\d+_instagram-hashtag_', filename)
    if match:
        return match.group(1)
    return None

def extract_filename_from_url(url):
    """Extract filename from Instagram URL"""
    if not url:
        return ""
    
    # Parse the URL and get the path
    parsed = urlparse(url)
    path = parsed.path
    
    # Extract filename (everything after the last '/')
    filename = path.split('/')[-1]
    
    # Remove query parameters if any got through
    filename = filename.split('?')[0]
    
    return filename

def convert_dataset(input_file, output_file, required_hashtag=None):
    """Convert old JSON format to new JSON format"""
    
    # Extract required hashtag from filename if not provided
    if not required_hashtag:
        filename = os.path.basename(input_file)
        required_hashtag = extract_hashtag_from_filename(filename)
    
    if not required_hashtag:
        print(f"Could not extract hashtag from filename: {os.path.basename(input_file)}")
        print("Please provide the required hashtag as a parameter")
        return
    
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
    
    for item in data:
        # Check if the item has at least one required hashtag
        hashtags = item.get('hashtags', [])
        if required_hashtag not in hashtags:
            continue  # Skip items that don't contain the required hashtag
        
        # Extract filename from displayUrl
        display_url = item.get('displayUrl', '')
        if display_url:
            image_filename = extract_filename_from_url(display_url)
        else:
            # If no displayUrl, skip this item
            print(f"Skipping item {item.get('id', 'unknown')} - no displayUrl")
            continue
        
        # Create new format
        converted_item = {
            'id': item.get('id'),
            'ig_url': item.get('url'),
            'caption_text': item.get('caption'),
            'ig_hashtags': hashtags,
            'ig_image_local_path': f"images/{required_hashtag}/{item.get('id')}_{image_filename}"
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
    """Main function to handle command line arguments"""
    
    if len(sys.argv) < 3:
        print("Usage: python convert_old_dataset.py <input_file> <output_file> [required_hashtag]")
        print("Example: python convert_old_dataset.py dataset_tourism_7000.json converted_tourism.json")
        print("Example: python convert_old_dataset.py test_sample.json converted_sample.json solotravel")
        return
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    required_hashtag = sys.argv[3] if len(sys.argv) > 3 else None
    
    if not os.path.exists(input_file):
        print(f"Input file not found: {input_file}")
        return
    
    convert_dataset(input_file, output_file, required_hashtag)

if __name__ == "__main__":
    main()
