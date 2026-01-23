import logging
from utils import instagram_login, get_hashtag_medias, save_medias_to_file, save_metadata_to_file
import datetime
import sys
from instagrapi.exceptions import LoginRequired, ChallengeRequired
import json

#
# Scraping Instagram Hashtag
#

#
# Đã thử nghiệm sử dụng secret_key_2fa để login, nhưng không thành công. Nếu xóa 2FA thì login thành công.
# 
# Một vài tài khoản bị challenge khi cào được khoảng 450 bài viết, và bị suspended sau 3 lần như thế.
#

# username = "marianbercier1989"
# password = "8HHgGC7559"
# username = "johnmcfadden4442"
# password = "996D9NYS2j789789"
# username = "uatthesonxqc.57213"
# password = "v079D5sOH8"
username = "luubichhauay9467"
password = "d9ampLSIW789"
secret_key_2fa = None
# Replace single hashtag with a list of hashtags
# scraping_hashtags = ["slowtravel", "travel", "solotravel", "solotourism", "solotraveler", "solotraveling"]
scraping_hashtags = ["solotourism"]

# Các thông số về max_posts:
# 300 posts per hashtag, tested 300, 500, 1000 is ok
# try 1500 but failed "login_required"
# 03/6/2025: 500 --> 500 --> 500 --> 300 (total: 1869) --> 300 (total: 2181)
# Khi bị challenge thì số lượng cào dữ liệu sau đó tầm 400-600 bài, dự đoán cần cào dữ liệu ở mức 400 khi bị challenge lần đầu.
max_posts = 20 

cursor = None       # None
media_search_type = "recent"    # top|recent


# Research paper
# conventional: '#tourism', '#travel'
# solo: '#solotravel', '#solotourism', '#solotraveler'
# slow: '#slowtravel', '#slowtourism',
# sustainable: '#sustainabletravel', '#sustainabletourism', '#ecotourism', '#greentourism', '#responsibletravel', '#regenerativetourism'


# If True, continue scraping from the last medias data file and metadata file
is_continue_scraping_from_last_medias_data_file = True
# last_medias_data_file = "results/solotravel_instagram_hashtag_2025-06-04-16-09-41.json"
# last_medias_metadata_file = "results/solotravel_instagram_hashtag_metadata_2025-06-04-16-09-41.json"
# last_medias_data_file = "results/solotravel_instagram_hashtag_2025-06-08-15-52-42.json"
# last_medias_metadata_file = "results/solotravel_instagram_hashtag_metadata_2025-06-08-15-52-42.json"
last_medias_data_file = "results/solotourism_instagram_hashtag_2025-06-08-16-57-53.json"
last_medias_metadata_file = "results/solotourism_instagram_hashtag_metadata_2025-06-08-16-57-53.json"
# last_medias_data_file = "results/travel_instagram_hashtag_2025-06-05-09-56-34.json"
# last_medias_metadata_file = "results/travel_instagram_hashtag_metadata_2025-06-05-09-56-34.json"
# last_medias_data_file = "results/tourism_instagram_hashtag_2025-06-05-12-36-42.json"
# last_medias_metadata_file = "results/tourism_instagram_hashtag_metadata_2025-06-05-12-36-42.json"
# last_medias_data_file = "results/sustainabletravel_instagram_hashtag_2025-06-05-13-07-02.json"
# last_medias_metadata_file = "results/sustainabletravel_instagram_hashtag_metadata_2025-06-05-13-07-02.json"
# last_medias_data_file = "results/ecotourism_instagram_hashtag_2025-06-05-14-16-16.json"
# last_medias_metadata_file = "results/ecotourism_instagram_hashtag_metadata_2025-06-05-14-16-16.json"
# last_medias_data_file = "results/greentourism_instagram_hashtag_2025-06-05-14-48-48.json"
# last_medias_metadata_file = "results/greentourism_instagram_hashtag_metadata_2025-06-05-14-48-48.json"
# last_medias_data_file = "results/responsibletravel_instagram_hashtag_2025-06-05-19-26-23.json"
# last_medias_metadata_file = "results/responsibletravel_instagram_hashtag_metadata_2025-06-05-19-26-23.json"
# last_medias_data_file = "results/sustainabletourism_instagram_hashtag_2025-06-05-20-11-26.json"
# last_medias_metadata_file = "results/sustainabletourism_instagram_hashtag_metadata_2025-06-05-20-11-26.json"
# last_medias_data_file = "results/solotraveler_instagram_hashtag_2025-06-05-21-21-01.json"
# last_medias_metadata_file = "results/solotraveler_instagram_hashtag_metadata_2025-06-05-21-21-01.json"



logger = logging.getLogger()

# Function to save current data
def save_current_data(medias, hashtag_info, next_cursor, hashtag_name, results_file, results_metadata_file):
    print(f"\nSaving current data for hashtag '{hashtag_name}' before exiting...")
    
    # Save medias
    if medias:
        save_medias_to_file(medias=medias, file_path=results_file)
        print(f"Saved {len(medias)} medias to: {results_file}")
    
    # Save metadata
    if hashtag_info:
        metadata = {
            "hashtag": hashtag_name,
            "hashtag_metadata": hashtag_info.model_dump(),
            "medias_length": len(medias) if medias else 0,
            "next_cursor": next_cursor,
            "scraping_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "interrupted_by_user"
        }
        save_metadata_to_file(metadata=metadata, file_path=results_metadata_file)
        print(f"Saved metadata to: {results_metadata_file}")
        
        # Print the next_cursor for reference
        print(f"Next cursor for continuing later: {next_cursor}")

try:
    # Login to Instagram
    insta_client = instagram_login(username, password, secret_key_2fa=secret_key_2fa)
    
    if insta_client:
        if is_continue_scraping_from_last_medias_data_file:
            # Get the last hashtag and cursor from the old results metadata file
            try:
                # Load metadata from the previous run
                with open(last_medias_metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                # Extract necessary information
                scraping_hashtag = metadata.get("hashtag")
                next_cursor = metadata.get("next_cursor")
                
                if not scraping_hashtag or next_cursor is None:
                    print(f"Error: Could not find hashtag or next_cursor in metadata file: {last_medias_metadata_file}")
                    sys.exit(1)
                
                print(f"\n=== Continuing scraping for hashtag: #{scraping_hashtag} ===")
                print(f"Starting from cursor: {next_cursor}")
                
                # Load existing medias
                with open(last_medias_data_file, 'r', encoding='utf-8') as f:
                    existing_medias = json.load(f)
                
                print(f"Loaded {len(existing_medias)} existing media items")
                
                # Get current date and time for new output files
                current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
                results_file = f"results/{scraping_hashtag}_instagram_hashtag_{current_date}.json"
                results_metadata_file = f"results/{scraping_hashtag}_instagram_hashtag_metadata_{current_date}.json"
                
                try:
                    # Get hashtag info
                    hashtag = insta_client.hashtag_info(scraping_hashtag)
                    
                    # Continue scraping from where we left off
                    new_medias, new_cursor = get_hashtag_medias(
                        client=insta_client, 
                        hashtag_name=scraping_hashtag, 
                        max_posts=max_posts, 
                        initial_cursor=next_cursor,
                        tab_key=media_search_type
                    )
                    
                    # Combine existing and new medias
                    # Check for duplicates by media ID (PK is real ID of media in Instagram)
                    existing_ids = {media.get("pk") for media in existing_medias}
                    unique_new_medias = [media for media in new_medias if media.get("pk") not in existing_ids]
                    
                    combined_medias = existing_medias + unique_new_medias
                    
                    print(f"Found {len(new_medias)} new media items")
                    print(f"Added {len(unique_new_medias)} unique new items")
                    print(f"Total media items: {len(combined_medias)}")
                    
                    # Save combined results
                    save_medias_to_file(medias=combined_medias, file_path=results_file)
                    print(f"Saved combined results to: {results_file}")
                    
                    # Save updated metadata
                    updated_metadata = {
                        "hashtag": scraping_hashtag,
                        "hashtag_metadata": hashtag.model_dump(),
                        "medias_length": len(combined_medias),
                        "next_cursor": new_cursor,
                        "scraping_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "status": "completed",
                        "continued_from": last_medias_metadata_file
                    }
                    save_metadata_to_file(metadata=updated_metadata, file_path=results_metadata_file)
                    print(f"Saved updated metadata to: {results_metadata_file}")
                    
                except KeyboardInterrupt:
                    print(f"\nKeyboard interrupt detected while continuing #{scraping_hashtag}")
                    
                    # Save current data
                    save_current_data(combined_medias, hashtag, new_cursor, scraping_hashtag, 
                                     results_file, results_metadata_file)
                    sys.exit(0)
                    
                except Exception as e:
                    print(f"\nAn error occurred while continuing #{scraping_hashtag}: {str(e)}")
                    
                    # Try to save current data if available
                    if 'combined_medias' in locals() and 'hashtag' in locals() and 'new_cursor' in locals():
                        save_current_data(combined_medias, hashtag, new_cursor, scraping_hashtag, 
                                         results_file, results_metadata_file)
                    sys.exit(1)
                
            except FileNotFoundError:
                print(f"Error: Could not find metadata file: {last_medias_metadata_file}")
                sys.exit(1)
            except json.JSONDecodeError:
                print(f"Error: Invalid JSON in metadata file: {last_medias_metadata_file}")
                sys.exit(1)
            except Exception as e:
                print(f"Error loading previous data: {str(e)}")
                sys.exit(1)
        else:
            # Process each hashtag in the list
            for scraping_hashtag in scraping_hashtags:
                print(f"\n=== Processing hashtag: #{scraping_hashtag} ===\n")

                # Get current date and time
                current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
                
                # Generate unique filenames for each hashtag
                results_file = f"results/{scraping_hashtag}_instagram_hashtag_{current_date}.json"
                results_metadata_file = f"results/{scraping_hashtag}_instagram_hashtag_metadata_{current_date}.json"
                
                try:
                    # Get hashtag info
                    hashtag = insta_client.hashtag_info(scraping_hashtag)
                    
                    print("Hashtag: ", hashtag)
                    print("--------------------------------")
                    
                    # Get the medias - this function now handles KeyboardInterrupt internally
                    # and will return the data collected so far if interrupted
                    medias, next_cursor = get_hashtag_medias(
                        client=insta_client, 
                        hashtag_name=scraping_hashtag, 
                        max_posts=max_posts, 
                        initial_cursor=cursor,
                        tab_key=media_search_type
                    )
                    
                    print("Medias length: ", len(medias))
                    print("Next cursor: ", next_cursor)
                    
                    # Write the medias to the results file
                    save_medias_to_file(medias=medias, file_path=results_file)
                    print("Results file: ", results_file)
                    
                    # Write the metadata to the results file
                    metadata = {
                        "hashtag": scraping_hashtag,
                        "hashtag_metadata": hashtag.model_dump(),
                        "medias_length": len(medias),
                        "next_cursor": next_cursor,
                        "scraping_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "status": "completed"
                    }
                    save_metadata_to_file(metadata=metadata, file_path=results_metadata_file)
                    print("Results metadata file: ", results_metadata_file)
                    
                except KeyboardInterrupt:
                    # Handle interruption for the current hashtag
                    print(f"\nKeyboard interrupt detected while processing #{scraping_hashtag}")
                    
                    # Save current data for this hashtag
                    save_current_data(medias, hashtag, next_cursor, scraping_hashtag, results_file, results_metadata_file)
                    
                    # Ask if user wants to continue with next hashtag or exit completely
                    try:
                        response = input("\nDo you want to continue with the next hashtag? (y/n): ").strip().lower()
                        if response != 'y':
                            print("Exiting script as requested.")
                            sys.exit(0)
                        print(f"Continuing with next hashtag...")
                    except KeyboardInterrupt:
                        # If user interrupts during input
                        print("\nExiting script.")
                        sys.exit(0)
                
                except LoginRequired:
                    print("Login required")
                    sys.exit(1)
                except ChallengeRequired:
                    print("Challenge required")
                    sys.exit(1)
                except Exception as e:
                    # Handle other exceptions for this specific hashtag
                    print(f"\nAn error occurred while processing #{scraping_hashtag}: {str(e)}")
                    
                    # Try to save current data if available
                    if 'medias' in locals() and 'hashtag' in locals():
                        save_current_data(medias, hashtag, next_cursor, scraping_hashtag, 
                                        results_file, results_metadata_file)
                    
                    # Ask if user wants to continue with next hashtag
                    try:
                        response = input("\nDo you want to continue with the next hashtag? (y/n): ").strip().lower()
                        if response != 'y':
                            print("Exiting script as requested.")
                            sys.exit(1)
                        print(f"Continuing with next hashtag...")
                    except KeyboardInterrupt:
                        print("\nExiting script.")
                        sys.exit(0)

except KeyboardInterrupt:
    # This will catch any KeyboardInterrupt not caught inside the hashtag processing loop
    print("\nKeyboard interrupt detected in main script")
    print("Script terminated by user.")
    sys.exit(0)

except Exception as e:
    # Handle other exceptions in the main script
    print(f"\nAn error occurred in the main script: {str(e)}")
    print("Script terminated due to an error.")
    sys.exit(1)

print("\nAll hashtags processed successfully!")

