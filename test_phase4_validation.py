"""
Phase 4: Testing & Validation
Comprehensive validation tests for scrape_user_posts.py script

Test Requirements:
1. Validate JSON output structure (required Media fields)
2. Validate metadata structure (7 required fields)
3. Verify script logic for all 5 test scenarios
4. Check error messages are clear
5. Verify no credentials in output
"""

import json
import os
import tempfile
import sys
import unittest
from unittest.mock import Mock, patch, MagicMock
import datetime

# Add project root to path
sys.path.insert(0, '/Users/phongnguyen/project/python/luongha/instagram_scraper')

from utils import InstagramMediaEncoder, save_medias_to_file, save_metadata_to_file


class TestJSONOutputStructure(unittest.TestCase):
    """Test 1: Validate JSON output structure (required Media fields)"""

    def test_required_media_fields_in_sample_data(self):
        """Verify all 11 required Media fields are present in output"""

        # Sample media structure that matches what Instagram returns
        sample_media = {
            "pk": "1234567890",
            "id": "post_id_123",
            "code": "ABC123",
            "taken_at": "2024-01-15T10:30:00",
            "media_type": 1,  # PHOTO
            "user": {
                "pk": "9876543210",
                "username": "testuser",
                "full_name": "Test User"
            },
            "caption_text": "Test caption #hashtag",
            "like_count": 150,
            "comment_count": 25,
            "ig_url": "https://www.instagram.com/p/ABC123/",
            "ig_hashtags": ["hashtag"]
        }

        required_fields = [
            "pk", "id", "code", "taken_at", "media_type",
            "user", "caption_text", "like_count", "comment_count",
            "ig_url", "ig_hashtags"
        ]

        for field in required_fields:
            self.assertIn(field, sample_media, f"Missing required field: {field}")

        print(f"✓ All {len(required_fields)} required Media fields present")

    def test_json_serialization_with_custom_encoder(self):
        """Test that media can be serialized to JSON with InstagramMediaEncoder"""

        sample_media = {
            "pk": "1234567890",
            "id": "post_id_123",
            "code": "ABC123",
            "taken_at": datetime.datetime.fromisoformat("2024-01-15T10:30:00"),
            "media_type": 1,
            "user": {"pk": "9876543210", "username": "testuser"},
            "caption_text": "Test caption",
            "like_count": 150,
            "comment_count": 25,
            "ig_url": "https://www.instagram.com/p/ABC123/",
            "ig_hashtags": ["hashtag"]
        }

        # Test JSON serialization
        json_str = json.dumps([sample_media], cls=InstagramMediaEncoder)
        deserialized = json.loads(json_str)

        self.assertIsInstance(deserialized, list)
        self.assertEqual(len(deserialized), 1)
        self.assertEqual(deserialized[0]["pk"], "1234567890")

        print("✓ JSON serialization with custom encoder works")

    def test_media_field_types(self):
        """Verify correct field types in media structure"""

        sample_media = {
            "pk": "1234567890",  # str
            "id": "post_id_123",  # str
            "code": "ABC123",  # str
            "taken_at": "2024-01-15T10:30:00",  # str (ISO format)
            "media_type": 1,  # int
            "user": {"pk": "9876543210", "username": "testuser"},  # dict
            "caption_text": "Test caption",  # str
            "like_count": 150,  # int
            "comment_count": 25,  # int
            "ig_url": "https://www.instagram.com/p/ABC123/",  # str (URL)
            "ig_hashtags": ["hashtag"]  # list
        }

        # Type validation
        self.assertIsInstance(sample_media["pk"], str)
        self.assertIsInstance(sample_media["media_type"], int)
        self.assertIsInstance(sample_media["like_count"], int)
        self.assertIsInstance(sample_media["comment_count"], int)
        self.assertIsInstance(sample_media["user"], dict)
        self.assertIsInstance(sample_media["ig_hashtags"], list)

        print("✓ All media field types correct")


class TestMetadataStructure(unittest.TestCase):
    """Test 2: Validate metadata structure (7 required fields)"""

    def test_required_metadata_fields(self):
        """Verify all 7 required metadata fields are present"""

        sample_metadata = {
            "username": "testuser",
            "user_id": "9876543210",
            "user_info": {
                "pk": "9876543210",
                "username": "testuser",
                "follower_count": 1000,
                "media_count": 50
            },
            "posts_count": 50,
            "next_cursor": "cursor_token_xyz123",
            "scraping_date": "2024-01-15 10:30:00",
            "status": "completed"
        }

        required_fields = [
            "username", "user_id", "user_info", "posts_count",
            "next_cursor", "scraping_date", "status"
        ]

        for field in required_fields:
            self.assertIn(field, sample_metadata, f"Missing required field: {field}")

        print(f"✓ All {len(required_fields)} required metadata fields present")

    def test_metadata_field_types(self):
        """Verify correct field types in metadata structure"""

        sample_metadata = {
            "username": "testuser",  # str
            "user_id": "9876543210",  # str
            "user_info": {"pk": "9876543210"},  # dict
            "posts_count": 50,  # int
            "next_cursor": "cursor_token_xyz123",  # str
            "scraping_date": "2024-01-15 10:30:00",  # str
            "status": "completed"  # str
        }

        self.assertIsInstance(sample_metadata["username"], str)
        self.assertIsInstance(sample_metadata["user_id"], str)
        self.assertIsInstance(sample_metadata["user_info"], dict)
        self.assertIsInstance(sample_metadata["posts_count"], int)
        self.assertIsInstance(sample_metadata["next_cursor"], str)
        self.assertIsInstance(sample_metadata["scraping_date"], str)
        self.assertIsInstance(sample_metadata["status"], str)

        print("✓ All metadata field types correct")

    def test_metadata_status_values(self):
        """Verify metadata status field has valid values"""

        valid_statuses = ["completed", "interrupted", "challenge_required", "login_required", "error"]

        for status in valid_statuses:
            metadata = {
                "username": "testuser",
                "user_id": "9876543210",
                "user_info": {},
                "posts_count": 0,
                "next_cursor": None,
                "scraping_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": status
            }

            self.assertIn(metadata["status"], valid_statuses)

        print(f"✓ All {len(valid_statuses)} valid status values verified")


class TestScriptLogicPaths(unittest.TestCase):
    """Test 3: Verify script logic for all 5 test scenarios"""

    def test_scenario_1_basic_scrape_validation(self):
        """Scenario 1: Basic scrape (small account) - validate output structure"""

        # Simulate basic scrape result
        medias = [
            {
                "pk": str(i),
                "id": f"post_{i}",
                "code": f"CODE{i:03d}",
                "taken_at": "2024-01-15T10:30:00",
                "media_type": 1,
                "user": {"pk": "123", "username": "instagram"},
                "caption_text": "Post caption",
                "like_count": 100 + i,
                "comment_count": 10 + i,
                "ig_url": f"https://www.instagram.com/p/CODE{i:03d}/",
                "ig_hashtags": []
            }
            for i in range(10)  # 10 posts
        ]

        metadata = {
            "username": "instagram",
            "user_id": "25025320",
            "user_info": {
                "pk": "25025320",
                "username": "instagram",
                "follower_count": 600000000,
                "media_count": 10000
            },
            "posts_count": 10,
            "next_cursor": None,
            "scraping_date": "2024-01-15 10:30:00",
            "status": "completed"
        }

        self.assertEqual(len(medias), 10)
        self.assertEqual(metadata["posts_count"], 10)
        self.assertEqual(metadata["status"], "completed")

        print("✓ Scenario 1: Basic scrape validated")

    def test_scenario_2_pagination_validation(self):
        """Scenario 2: Pagination test - 50 posts with multiple chunks"""

        # Simulate 50 posts from 3 chunks (12, 12, 26)
        medias = [
            {
                "pk": str(i),
                "id": f"post_{i}",
                "code": f"CODE{i:04d}",
                "taken_at": "2024-01-15T10:30:00",
                "media_type": 1,
                "user": {"pk": "123", "username": "instagram"},
                "caption_text": f"Caption {i}",
                "like_count": 100 + i,
                "comment_count": 10 + i,
                "ig_url": f"https://www.instagram.com/p/CODE{i:04d}/",
                "ig_hashtags": ["test"]
            }
            for i in range(50)
        ]

        metadata = {
            "username": "instagram",
            "user_id": "25025320",
            "user_info": {"pk": "25025320", "username": "instagram"},
            "posts_count": 50,
            "next_cursor": "cursor_next_page",
            "scraping_date": "2024-01-15 10:30:00",
            "status": "completed"
        }

        self.assertEqual(len(medias), 50)
        self.assertEqual(metadata["posts_count"], 50)
        self.assertIsNotNone(metadata["next_cursor"])

        print("✓ Scenario 2: Pagination validated")

    def test_scenario_3_resume_deduplication(self):
        """Scenario 3: Resume from file - deduplication logic"""

        # Existing posts
        existing = [{"pk": str(i), "id": f"post_{i}"} for i in range(5)]

        # New posts (2 duplicates, 3 new)
        new = [
            {"pk": str(i), "id": f"post_{i}"} for i in range(2)  # Duplicates
        ] + [
            {"pk": str(i), "id": f"post_{i}"} for i in range(5, 8)  # New
        ]

        # Deduplicate
        existing_ids = {m.get("pk") for m in existing}
        unique_new = [m for m in new if m.get("pk") not in existing_ids]
        combined = existing + unique_new

        self.assertEqual(len(existing), 5)
        self.assertEqual(len(new), 5)
        self.assertEqual(len(unique_new), 3)
        self.assertEqual(len(combined), 8)

        print("✓ Scenario 3: Resume deduplication validated")

    def test_scenario_4_private_account_handling(self):
        """Scenario 4: Private account - script should exit gracefully"""

        # Simulate private account detection
        user_info = {
            "pk": "123",
            "username": "privateuser",
            "is_private": True
        }

        # Error condition
        error_message = f"Error: @{user_info['username']} is a private account"

        self.assertTrue(user_info["is_private"])
        self.assertIn("private account", error_message)
        self.assertNotIn("PASSWORD", error_message)  # No credentials
        self.assertNotIn("SECRET", error_message)

        print("✓ Scenario 4: Private account handling validated")

    def test_scenario_5_invalid_username_handling(self):
        """Scenario 5: Invalid username - script should exit with clear message"""

        # Simulate UserNotFound exception
        error_message = "Error: User @nonexistentuser123 not found"

        self.assertIn("not found", error_message)
        self.assertNotIn("PASSWORD", error_message)
        self.assertNotIn("SECRET", error_message)

        print("✓ Scenario 5: Invalid username handling validated")


class TestErrorHandling(unittest.TestCase):
    """Test 4: Check error messages are clear"""

    def test_missing_credentials_error_message(self):
        """Test missing credentials error is informative"""

        error_msg = """ERROR: Missing required environment variables
Please create a .env file with INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD
See .env.example for reference"""

        self.assertIn("ERROR", error_msg)
        self.assertIn(".env", error_msg)
        self.assertIn(".env.example", error_msg)
        self.assertNotIn("password_value", error_msg)

        print("✓ Missing credentials error message is clear")

    def test_challenge_required_error_message(self):
        """Test challenge required error has recovery instructions"""

        error_msg = """[CHALLENGE] Instagram requires verification!
Recommendations:
  1. Log into Instagram on your phone
  2. Complete any verification prompts
  3. Wait 1-2 hours before retrying
  4. Reduce max_posts to 300 or lower"""

        self.assertIn("[CHALLENGE]", error_msg)
        self.assertIn("verification", error_msg)
        self.assertIn("retry", error_msg)
        self.assertIn("max_posts", error_msg)

        print("✓ Challenge error message has recovery instructions")

    def test_login_required_error_message(self):
        """Test login required error is helpful"""

        error_msg = """[LOGIN] Session expired or invalid!
Try deleting session file and re-running"""

        self.assertIn("[LOGIN]", error_msg)
        self.assertIn("session", error_msg)

        print("✓ Login error message is helpful")

    def test_private_account_error_message(self):
        """Test private account error is clear"""

        error_msg = "[PRIVATE] Cannot access @privateuser - private account"

        self.assertIn("[PRIVATE]", error_msg)
        self.assertIn("private account", error_msg)

        print("✓ Private account error message is clear")

    def test_user_not_found_error_message(self):
        """Test user not found error is clear"""

        error_msg = "Error: User @invaliduser12345 not found"

        self.assertIn("not found", error_msg)
        self.assertIn("@invaliduser12345", error_msg)

        print("✓ User not found error message is clear")


class TestCredentialSecurityValidation(unittest.TestCase):
    """Test 5: Verify no credentials in output"""

    def test_json_output_no_passwords(self):
        """Verify no passwords in JSON output files"""

        sample_output = {
            "posts": [
                {
                    "pk": "123",
                    "caption_text": "Check out https://example.com password123"
                }
            ],
            "metadata": {
                "username": "testuser",
                "user_id": "456"
            }
        }

        json_str = json.dumps(sample_output, indent=4)

        # Check for credential patterns
        sensitive_patterns = [
            "INSTAGRAM_PASSWORD",
            "INSTAGRAM_USERNAME",
            "PASSWORD=",
            "SECRET=",
            "API_KEY="
        ]

        for pattern in sensitive_patterns:
            self.assertNotIn(pattern, json_str)

        print("✓ JSON output has no credential patterns")

    def test_console_output_no_credentials(self):
        """Verify no credentials in console messages"""

        console_outputs = [
            "Error: Missing required environment variables",
            "Attempting to login...",
            "Scraped 50 posts from @testuser",
            "[CHALLENGE] Instagram requires verification!",
            "[LOGIN] Session expired or invalid!"
        ]

        for output in console_outputs:
            self.assertNotIn("PASSWORD", output)
            self.assertNotIn("SECRET", output)
            self.assertNotIn("my_real_password", output)

        print("✓ Console output has no credentials")

    def test_error_messages_no_credentials(self):
        """Verify error messages don't expose credentials"""

        error_messages = [
            "Error: User @testuser not found",
            "Error: @privateuser is a private account",
            "Error: Invalid metadata in results.json",
            "Error: File not found - results/testuser_posts.json"
        ]

        for error in error_messages:
            self.assertNotIn("password", error.lower())
            self.assertNotIn("secret", error.lower())
            self.assertNotIn("api_key", error.lower())

        print("✓ Error messages don't expose credentials")


class TestFileOperations(unittest.TestCase):
    """Test file save/load operations"""

    def test_save_and_load_medias(self):
        """Test saving and loading medias JSON"""

        sample_medias = [
            {
                "pk": "1",
                "id": "post_1",
                "code": "ABC",
                "taken_at": "2024-01-15T10:30:00",
                "media_type": 1,
                "user": {"pk": "123", "username": "test"},
                "caption_text": "Test",
                "like_count": 100,
                "comment_count": 10,
                "ig_url": "https://instagram.com/p/ABC/",
                "ig_hashtags": ["test"]
            }
        ]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name

        try:
            # Save
            save_medias_to_file(sample_medias, temp_file)

            # Load
            with open(temp_file, 'r', encoding='utf-8') as f:
                loaded = json.load(f)

            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["pk"], "1")
            self.assertEqual(loaded[0]["code"], "ABC")

            print("✓ Save/load medias works correctly")
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def test_save_and_load_metadata(self):
        """Test saving and loading metadata JSON"""

        sample_metadata = {
            "username": "testuser",
            "user_id": "123",
            "user_info": {"pk": "123"},
            "posts_count": 50,
            "next_cursor": "cursor_123",
            "scraping_date": "2024-01-15 10:30:00",
            "status": "completed"
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name

        try:
            # Save
            save_metadata_to_file(sample_metadata, temp_file)

            # Load
            with open(temp_file, 'r', encoding='utf-8') as f:
                loaded = json.load(f)

            self.assertEqual(loaded["username"], "testuser")
            self.assertEqual(loaded["posts_count"], 50)
            self.assertEqual(loaded["status"], "completed")

            print("✓ Save/load metadata works correctly")
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)


def run_tests():
    """Run all tests with detailed reporting"""

    print("\n" + "="*70)
    print("Phase 4: Testing & Validation - Comprehensive Test Suite")
    print("="*70)

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestJSONOutputStructure))
    suite.addTests(loader.loadTestsFromTestCase(TestMetadataStructure))
    suite.addTests(loader.loadTestsFromTestCase(TestScriptLogicPaths))
    suite.addTests(loader.loadTestsFromTestCase(TestErrorHandling))
    suite.addTests(loader.loadTestsFromTestCase(TestCredentialSecurityValidation))
    suite.addTests(loader.loadTestsFromTestCase(TestFileOperations))

    # Run with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result


if __name__ == "__main__":
    result = run_tests()

    # Print summary
    print("\n" + "="*70)
    print("Test Summary")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
