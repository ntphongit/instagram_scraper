import json
import os
from datetime import datetime
from collections import defaultdict

def load_converted_datasets(converted_data_dir="converted_datasets"):
    """Load all converted dataset files from the directory"""
    
    if not os.path.exists(converted_data_dir):
        print(f"Error: Directory {converted_data_dir} does not exist")
        return {}
    
    # Dictionary to store data by tourism type with unique IDs
    tourism_data = defaultdict(dict)  # Changed to dict to track by ID
    
    # Get all JSON files in the directory
    json_files = [f for f in os.listdir(converted_data_dir) if f.endswith('.json')]
    
    if not json_files:
        print(f"No JSON files found in {converted_data_dir}")
        return {}
    
    print(f"Found {len(json_files)} converted dataset files:")
    
    # Counters for tracking duplicates
    total_items = 0
    duplicate_count = 0
    
    # Process each JSON file
    for json_file in json_files:
        file_path = os.path.join(converted_data_dir, json_file)
        print(f"  Processing: {json_file}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            file_items = 0
            file_duplicates = 0
            
            # Group data by tourism_type, ensuring uniqueness by ID
            for item in data:
                total_items += 1
                file_items += 1
                
                tourism_type = item.get('tourism_type', 'other')
                item_id = item.get('id')
                
                if item_id is None:
                    print(f"    Warning: Item without ID found, skipping...")
                    continue
                
                # Check if this ID already exists for this tourism type
                if item_id in tourism_data[tourism_type]:
                    duplicate_count += 1
                    file_duplicates += 1
                    continue
                
                # Add item with ID as key for uniqueness
                tourism_data[tourism_type][item_id] = item
            
            print(f"    Added {file_items - file_duplicates} unique items, skipped {file_duplicates} duplicates")
                
        except Exception as e:
            print(f"    Error loading {json_file}: {e}")
            continue
    
    print(f"\nDuplicates summary:")
    print(f"  Total items processed: {total_items}")
    print(f"  Duplicate items skipped: {duplicate_count}")
    print(f"  Unique items kept: {total_items - duplicate_count}")
    
    # Convert dict back to list for each tourism type
    result = {}
    for tourism_type, items_dict in tourism_data.items():
        result[tourism_type] = list(items_dict.values())
    
    return result

def create_tourism_type_datasets(output_dir="tourism_type_datasets"):
    """Create separate dataset files for each tourism type"""
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")
    
    # Load all converted datasets
    tourism_data = load_converted_datasets()
    
    if not tourism_data:
        print("No data found to process")
        return
    
    # Get current timestamp for filenames
    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    
    # Create a file for each tourism type
    for tourism_type, items in tourism_data.items():
        output_file = os.path.join(output_dir, f"{tourism_type}_dataset_{timestamp}.json")
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(items, f, indent=2, ensure_ascii=False)
            
            print(f"Created {tourism_type} dataset: {len(items)} items -> {output_file}")
            
        except Exception as e:
            print(f"Error creating {tourism_type} dataset: {e}")
    
    # Print summary
    print(f"\nSummary:")
    total_items = sum(len(items) for items in tourism_data.values())
    print(f"Total items processed: {total_items}")
    print(f"Tourism types found: {list(tourism_data.keys())}")
    
    for tourism_type, items in tourism_data.items():
        print(f"  {tourism_type}: {len(items)} items")

def main():
    """Main function"""
    print("Creating tourism type datasets from converted files...")
    create_tourism_type_datasets()

if __name__ == "__main__":
    main() 