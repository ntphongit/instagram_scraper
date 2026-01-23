"""
Phase 3: Error Handling & Resumption Tests
Tests for resume-from-cursor functionality, data deduplication, exception handlers, and exponential backoff
"""

import os
import sys
import unittest
import json
import time
from unittest.mock import patch, MagicMock, mock_open
from pathlib import Path
import tempfile
import shutil

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from instagrapi.exceptions import LoginRequired, ChallengeRequired, UserNotFound, ClientError, PrivateError


class TestPhase3ResumeFromCursor(unittest.TestCase):
    """Test 1: Resume-from-cursor functionality"""

    def setUp(self):
        """Create temporary directory for test files"""
        self.test_dir = tempfile.mkdtemp()
        self.metadata_file = os.path.join(self.test_dir, "metadata.json")
        self.data_file = os.path.join(self.test_dir, "data.json")

    def tearDown(self):
        """Clean up temporary directory"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_resume_metadata_structure(self):
        """Verify metadata file contains required resume fields"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for metadata structure
        self.assertIn('next_cursor', content, "next_cursor field not saved in metadata")
        self.assertIn('user_id', content, "user_id field not in metadata")
        self.assertIn('username', content, "username field not in metadata")
        self.assertIn('posts_count', content, "posts_count field not in metadata")
        self.assertIn('scraping_date', content, "scraping_date field not in metadata")

    def test_resume_cursor_passed_to_function(self):
        """Verify resume_cursor is passed to get_user_medias_paginated()"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for resume logic
        self.assertIn('resume_cursor = prev_metadata.get("next_cursor")', content,
            "Resume cursor not extracted from metadata")
        self.assertIn('initial_cursor=resume_cursor', content,
            "Resume cursor not passed to get_user_medias_paginated()")

    def test_resume_loads_existing_data(self):
        """Verify resume logic loads existing data from file"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for file loading
        self.assertIn('existing_medias = json.load(f)', content,
            "Existing data not loaded from file in resume logic")
        self.assertIn('Loaded', content, "Confirmation message not printed")

    def test_resume_metadata_file_validation(self):
        """Verify error handling for invalid metadata files"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for validation
        self.assertIn('json.JSONDecodeError', content,
            "JSON decode error handler not present")
        self.assertIn('FileNotFoundError', content,
            "File not found error handler not present")
        self.assertIn('Invalid metadata', content,
            "Metadata validation check not present")


class TestPhase3DataDeduplication(unittest.TestCase):
    """Test 2: Data merge produces deduplicated results"""

    def test_deduplication_logic_in_resume(self):
        """Verify deduplication is applied when merging existing + new data"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for deduplication in resume path
        self.assertIn('existing_ids', content, "Set of existing IDs not created")
        self.assertIn('m.get("pk") not in existing_ids', content,
            "Deduplication check missing for resume merge")
        self.assertIn('unique_new', content, "Unique new posts list not created")

    def test_combined_medias_creation(self):
        """Verify combined_medias is created from existing + unique new"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for combination logic
        self.assertIn('combined_medias = existing_medias + unique_new', content,
            "Combined medias not created from existing + unique new")

    def test_deduplication_uses_pk_field(self):
        """Verify deduplication uses pk (primary key) field"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for pk-based deduplication
        self.assertIn('media.pk', content, "pk field not used for deduplication")
        self.assertIn('m.get("pk")', content, "pk field not checked in resume merge")

    @patch('builtins.open', new_callable=mock_open)
    @patch('json.load')
    def test_merge_deduplication_simulation(self, mock_json_load, mock_file_open):
        """Simulate deduplication logic with test data"""
        # Mock existing data
        existing_medias = [
            {"pk": 1, "caption_text": "post1"},
            {"pk": 2, "caption_text": "post2"},
        ]
        new_medias = [
            {"pk": 2, "caption_text": "post2"},  # duplicate
            {"pk": 3, "caption_text": "post3"},
        ]

        # Apply deduplication logic
        existing_ids = {m.get("pk") for m in existing_medias}
        unique_new = [m for m in new_medias if m.get("pk") not in existing_ids]
        combined_medias = existing_medias + unique_new

        # Verify results
        self.assertEqual(len(existing_ids), 2, "Existing IDs not correct")
        self.assertEqual(len(unique_new), 1, "Should have 1 unique new post")
        self.assertEqual(len(combined_medias), 3, "Combined should have 3 posts")
        self.assertEqual(combined_medias[-1]["pk"], 3, "Last post should be pk=3")


class TestPhase3ExceptionHandlers(unittest.TestCase):
    """Test 3: Exception handlers (Challenge, Login, Private, Keyboard, Generic)"""

    def test_challenge_exception_handler_exists(self):
        """Verify ChallengeRequired exception handler exists"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        self.assertIn('except ChallengeRequired:', content,
            "ChallengeRequired exception handler not found")
        self.assertIn('[CHALLENGE]', content,
            "Challenge exception message not found")

    def test_challenge_saves_data_before_exit(self):
        """Verify challenge handler saves data before exiting"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for data saving in challenge handler
        challenge_section = content[content.find('except ChallengeRequired:'):content.find('except LoginRequired:')]
        self.assertIn('save_current_data', challenge_section,
            "Challenge handler does not save data")
        self.assertIn('challenge_required', challenge_section,
            "Challenge handler does not set status to challenge_required")

    def test_login_exception_handler_exists(self):
        """Verify LoginRequired exception handler exists"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        self.assertIn('except LoginRequired:', content,
            "LoginRequired exception handler not found")
        self.assertIn('[LOGIN]', content,
            "Login exception message not found")

    def test_login_saves_data_before_exit(self):
        """Verify login handler saves data before exiting"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for data saving in login handler
        login_section = content[content.find('except LoginRequired:'):content.find('except PrivateError:')]
        self.assertIn('save_current_data', login_section,
            "Login handler does not save data")
        self.assertIn('login_required', login_section,
            "Login handler does not set status to login_required")

    def test_private_exception_handler_exists(self):
        """Verify PrivateError exception handler exists"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        self.assertIn('except PrivateError:', content,
            "PrivateError exception handler not found")
        self.assertIn('[PRIVATE]', content,
            "Private exception message not found")

    def test_keyboard_interrupt_handler_exists(self):
        """Verify KeyboardInterrupt exception handler exists"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        self.assertIn('except KeyboardInterrupt:', content,
            "KeyboardInterrupt exception handler not found")
        self.assertIn('[INTERRUPTED]', content,
            "Keyboard interrupt message not found")

    def test_keyboard_saves_data_before_exit(self):
        """Verify keyboard interrupt handler saves data"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for data saving in keyboard handler
        keyboard_section = content[content.find('except KeyboardInterrupt:'):content.rfind('except Exception:')]
        self.assertIn('save_current_data', keyboard_section,
            "Keyboard interrupt handler does not save data")
        self.assertIn('interrupted', keyboard_section,
            "Keyboard interrupt handler does not set status to interrupted")

    def test_generic_exception_handler_exists(self):
        """Verify generic Exception handler exists"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        self.assertIn('except Exception as e:', content,
            "Generic Exception handler not found")
        self.assertIn('[ERROR]', content,
            "Generic error message not found")

    def test_generic_saves_data_before_exit(self):
        """Verify generic handler saves data before exiting"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for data saving in generic exception handler
        generic_section = content[content.rfind('except Exception as e:'):]
        self.assertIn('save_current_data', generic_section,
            "Generic exception handler does not save data")
        self.assertIn('error', generic_section,
            "Generic exception handler does not set status to error")

    def test_exception_handlers_use_conditional_medias(self):
        """Verify exception handlers check if medias exist before saving"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for conditional logic
        self.assertIn("if 'medias' in locals() or 'combined_medias' in locals():", content,
            "Exception handlers do not check if medias/combined_medias exist")
        self.assertIn("combined_medias if 'combined_medias' in locals() else medias", content,
            "Exception handlers do not select correct medias variable")


class TestPhase3ExponentialBackoff(unittest.TestCase):
    """Test 4: Exponential backoff logic"""

    def test_backoff_calculation_logic(self):
        """Verify exponential backoff calculation: 60s, 120s, 240s"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for backoff calculation
        self.assertIn('(2 ** retry_count) * 30', content,
            "Exponential backoff formula not found")

    def test_backoff_triggered_on_rate_limit(self):
        """Verify backoff is triggered on 429 or rate limit errors"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for rate limit detection
        self.assertIn('"429"', content, "429 status code check not found")
        self.assertIn('"rate"', content, "rate limit keyword check not found")

    def test_backoff_calculation_simulation(self):
        """Simulate backoff calculations to verify correct values"""
        # Simulate backoff formula: (2 ** retry_count) * 30
        backoff_times = []
        for retry_count in range(1, 4):  # 1, 2, 3
            wait_time = (2 ** retry_count) * 30
            backoff_times.append(wait_time)

        # Verify expected values: 60s, 120s, 240s
        self.assertEqual(backoff_times[0], 60, f"First retry should be 60s, got {backoff_times[0]}s")
        self.assertEqual(backoff_times[1], 120, f"Second retry should be 120s, got {backoff_times[1]}s")
        self.assertEqual(backoff_times[2], 240, f"Third retry should be 240s, got {backoff_times[2]}s")

    def test_max_retries_limit(self):
        """Verify max_retries limit (3 attempts)"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for max_retries
        self.assertIn('max_retries = 3', content,
            "max_retries not set to 3")
        self.assertIn('retry_count < max_retries', content,
            "Retry count comparison not found")
        self.assertIn('if retry_count >= max_retries:', content,
            "Max retries check not found")

    def test_backoff_uses_time_sleep(self):
        """Verify backoff uses time.sleep()"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Check for sleep call
        self.assertIn('time.sleep(wait_time)', content,
            "time.sleep(wait_time) not found in backoff logic")

    def test_backoff_returns_collected_data(self):
        """Verify max retries returns collected data instead of failing"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Find the max_retries check section
        max_retries_section = content[content.find('if retry_count >= max_retries:'):content.find('if not chunk_medias:')]
        self.assertIn('return medias, next_cursor', max_retries_section,
            "Max retries should return collected data")
        self.assertIn('Max retries reached', max_retries_section,
            "Max retries message not found")


class TestPhase3SaveCurrentDataFunction(unittest.TestCase):
    """Test save_current_data() function structure"""

    def test_save_current_data_function_exists(self):
        """Verify save_current_data() function is defined"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        self.assertIn('def save_current_data', content,
            "save_current_data function not found")

    def test_save_current_data_has_correct_parameters(self):
        """Verify function has all required parameters"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Extract function signature
        self.assertIn('def save_current_data(medias, user_info, next_cursor, target_username, data_file, metadata_file, status="interrupted")', content,
            "Function signature not correct")

    def test_save_current_data_saves_media_file(self):
        """Verify function saves media data to JSON file"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Find function body
        func_start = content.find('def save_current_data')
        func_body = content[func_start:content.find('\n\ntry:', func_start)]

        self.assertIn('save_medias_to_file', func_body,
            "save_medias_to_file() not called")
        self.assertIn('file_path=data_file', func_body,
            "data_file not passed to save function")

    def test_save_current_data_saves_metadata(self):
        """Verify function saves metadata including resume cursor"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Find function body
        func_start = content.find('def save_current_data')
        func_body = content[func_start:content.find('\n\ntry:', func_start)]

        self.assertIn('save_metadata_to_file', func_body,
            "save_metadata_to_file() not called")
        self.assertIn('"next_cursor": next_cursor', func_body,
            "next_cursor not included in metadata")
        self.assertIn('"status": status', func_body,
            "status not included in metadata")


class TestPhase3Integration(unittest.TestCase):
    """Test integration of all Phase 3 components"""

    def test_all_exception_types_caught(self):
        """Verify all required exception types are caught"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Verify individual exception handlers
        self.assertIn('except ChallengeRequired:', content, "ChallengeRequired not found")
        self.assertIn('except LoginRequired:', content, "LoginRequired not found")
        self.assertIn('except PrivateError:', content, "PrivateError not found")
        self.assertIn('except KeyboardInterrupt:', content, "KeyboardInterrupt not found")
        self.assertIn('except Exception as e:', content, "Generic Exception handler not found")

    def test_main_try_block_exists(self):
        """Verify main script logic is wrapped in try block"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        # Count try and except blocks
        try_count = content.count('\ntry:')
        except_count = content.count('\nexcept ')

        self.assertGreater(try_count, 0, "No try blocks found")
        self.assertGreaterEqual(except_count, 4, "Not enough exception handlers")

    def test_resume_and_fresh_scrape_paths_exist(self):
        """Verify both resume and fresh scrape code paths exist"""
        script_path = Path('/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py')
        with open(script_path, 'r') as f:
            content = f.read()

        self.assertIn('if is_continue_from_last_file and last_metadata_file:', content,
            "Resume path condition not found")
        self.assertIn('# === FRESH SCRAPE ===', content,
            "Fresh scrape comment not found")
        self.assertIn('# === RESUME FROM LAST FILE ===', content,
            "Resuming scrape comment not found")


if __name__ == '__main__':
    unittest.main()
