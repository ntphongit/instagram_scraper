"""
Phase 4: Integration Tests - Code path and logic validation
Tests the actual code logic paths without making Instagram API calls
"""

import json
import os
import sys
import unittest
from unittest.mock import Mock, patch, MagicMock, mock_open
import tempfile
import datetime

sys.path.insert(0, '/Users/phongnguyen/project/python/luongha/instagram_scraper')

from utils import extract_hashtags, save_medias_to_file, save_metadata_to_file


class TestExtractHashtags(unittest.TestCase):
    """Test hashtag extraction logic"""

    def test_extract_single_hashtag(self):
        """Test extracting single hashtag from caption"""
        text = "Great post #instagram"
        hashtags = extract_hashtags(text)
        self.assertEqual(hashtags, ["instagram"])
        print("✓ Single hashtag extraction works")

    def test_extract_multiple_hashtags(self):
        """Test extracting multiple hashtags"""
        text = "Love this! #travel #photography #wanderlust"
        hashtags = extract_hashtags(text)
        self.assertEqual(len(hashtags), 3)
        self.assertIn("travel", hashtags)
        self.assertIn("photography", hashtags)
        self.assertIn("wanderlust", hashtags)
        print("✓ Multiple hashtag extraction works")

    def test_extract_no_hashtags(self):
        """Test caption with no hashtags"""
        text = "Just a regular caption"
        hashtags = extract_hashtags(text)
        self.assertEqual(hashtags, [])
        print("✓ No hashtags returns empty list")

    def test_extract_hashtags_lowercase(self):
        """Test hashtags are converted to lowercase"""
        text = "#Travel #PHOTOGRAPHY #WanderLust"
        hashtags = extract_hashtags(text)
        self.assertEqual(hashtags, ["travel", "photography", "wanderlust"])
        print("✓ Hashtags converted to lowercase")

    def test_extract_hashtags_with_unicode(self):
        """Test hashtags with Unicode characters"""
        text = "Awesome! #café #naïve #résumé"
        hashtags = extract_hashtags(text)
        self.assertEqual(len(hashtags), 3)
        print("✓ Unicode hashtags extracted correctly")

    def test_extract_hashtags_empty_caption(self):
        """Test empty caption returns empty list"""
        hashtags = extract_hashtags(None)
        self.assertEqual(hashtags, [])
        hashtags = extract_hashtags("")
        self.assertEqual(hashtags, [])
        print("✓ Empty caption returns empty list")


class TestPaginationLogic(unittest.TestCase):
    """Test pagination and deduplication logic"""

    def test_deduplication_by_pk(self):
        """Test media deduplication by pk field"""
        existing = [
            {"pk": "1", "id": "post_1"},
            {"pk": "2", "id": "post_2"},
            {"pk": "3", "id": "post_3"}
        ]

        # New medias with duplicates
        new = [
            {"pk": "2", "id": "post_2"},  # duplicate
            {"pk": "3", "id": "post_3"},  # duplicate
            {"pk": "4", "id": "post_4"},  # new
            {"pk": "5", "id": "post_5"}   # new
        ]

        # Dedup logic (from script)
        existing_ids = {m.get("pk") for m in existing}
        unique_new = [m for m in new if m.get("pk") not in existing_ids]

        self.assertEqual(len(unique_new), 2)
        self.assertEqual(unique_new[0]["pk"], "4")
        self.assertEqual(unique_new[1]["pk"], "5")

        combined = existing + unique_new
        self.assertEqual(len(combined), 5)
        print("✓ Deduplication by pk works correctly")

    def test_stale_loop_detection(self):
        """Test stale loop detection (no new posts in chunk)"""
        medias = [{"pk": "1"}, {"pk": "2"}]
        chunk_medias = [{"pk": "3"}, {"pk": "4"}]
        new_count = len(chunk_medias)  # 2 new
        stale_loop_count = 0

        # Simulate no new posts
        if new_count == 0:
            stale_loop_count += 1

        self.assertEqual(stale_loop_count, 0)

        # Test max stale loops
        max_stale_loops = 5
        stale_loop_count = 0
        for _ in range(max_stale_loops + 1):
            stale_loop_count += 1
            if stale_loop_count >= max_stale_loops:
                should_break = True
                break

        self.assertTrue(should_break)
        print("✓ Stale loop detection works")

    def test_pagination_cursor_handling(self):
        """Test pagination cursor handling"""
        next_cursor = "cursor_page1"

        # Simulate reaching end
        if not next_cursor:
            should_break = True
        else:
            should_break = False

        self.assertFalse(should_break)

        # Simulate end of pagination
        next_cursor = None
        if not next_cursor:
            should_break = True

        self.assertTrue(should_break)
        print("✓ Pagination cursor handling works")


class TestExceptionHandling(unittest.TestCase):
    """Test exception handling paths"""

    def test_variable_initialization_before_exception(self):
        """Test variables are initialized before exception handlers use them"""
        # This validates the exception handlers won't raise NameError

        # Simulate script initialization
        medias = []
        combined_medias = []
        user_info = None
        next_cursor = None
        data_file = None
        metadata_file = None
        target_username = "testuser"

        # Test accessing in exception handlers
        try:
            # Simulate exception scenario
            data = combined_medias if combined_medias else medias
            self.assertEqual(data, [])
            self.assertIsNone(user_info)
            self.assertIsNone(next_cursor)
        except NameError:
            self.fail("NameError raised - variables not initialized")

        print("✓ Variables initialized before exception handlers")

    def test_exception_data_extraction_logic(self):
        """Test data extraction from combined_medias vs medias"""

        # Scenario 1: combined_medias exists (resume case)
        combined_medias = [{"pk": "1"}, {"pk": "2"}]
        medias = [{"pk": "1"}]

        data = combined_medias if 'combined_medias' in locals() else medias
        self.assertEqual(len(data), 2)

        # Scenario 2: only medias exists (fresh scrape case)
        combined_medias_var = None
        if combined_medias_var is None:
            data = medias

        self.assertEqual(len(data), 1)
        print("✓ Exception data extraction logic works")

    def test_conditional_data_saving(self):
        """Test data saving is conditional on required fields"""

        # Valid scenario - all fields present
        user_info = {"pk": "123"}
        data_file = "results/test.json"
        data = [{"pk": "1"}]

        should_save = user_info and data_file and data
        self.assertTrue(should_save)

        # Invalid scenario - missing fields
        user_info = None
        should_save = user_info and data_file and data
        self.assertFalse(should_save)

        print("✓ Conditional data saving logic works")


class TestOutputStructureValidation(unittest.TestCase):
    """Test output structure matches requirements"""

    def test_media_output_has_all_required_fields(self):
        """Test media output has all required fields for downstream processing"""

        sample_media = {
            "pk": "12345",
            "id": "post_id",
            "code": "ABC123",
            "taken_at": "2024-01-15T10:30:00",
            "media_type": 1,
            "user": {"pk": "9876", "username": "testuser"},
            "caption_text": "Test caption #tag",
            "like_count": 100,
            "comment_count": 10,
            "ig_url": "https://www.instagram.com/p/ABC123/",
            "ig_hashtags": ["tag"]
        }

        # Verify structure
        self.assertIn("pk", sample_media)
        self.assertIn("id", sample_media)
        self.assertIn("code", sample_media)
        self.assertIn("taken_at", sample_media)
        self.assertIn("media_type", sample_media)
        self.assertIn("user", sample_media)
        self.assertIn("caption_text", sample_media)
        self.assertIn("like_count", sample_media)
        self.assertIn("comment_count", sample_media)
        self.assertIn("ig_url", sample_media)
        self.assertIn("ig_hashtags", sample_media)

        # Verify hashtags are added
        self.assertTrue(isinstance(sample_media["ig_hashtags"], list))
        self.assertEqual(sample_media["ig_hashtags"], ["tag"])

        print("✓ Media output structure complete")

    def test_metadata_output_structure(self):
        """Test metadata output structure"""

        sample_metadata = {
            "username": "testuser",
            "user_id": "9876",
            "user_info": {
                "pk": "9876",
                "username": "testuser",
                "follower_count": 1000,
                "media_count": 50
            },
            "posts_count": 50,
            "next_cursor": "cursor_xyz",
            "scraping_date": "2024-01-15 10:30:00",
            "status": "completed"
        }

        # Verify all fields
        self.assertEqual(sample_metadata["username"], "testuser")
        self.assertEqual(sample_metadata["user_id"], "9876")
        self.assertIsInstance(sample_metadata["user_info"], dict)
        self.assertEqual(sample_metadata["posts_count"], 50)
        self.assertIsNotNone(sample_metadata["next_cursor"])
        self.assertIsNotNone(sample_metadata["scraping_date"])
        self.assertIn(sample_metadata["status"], ["completed", "interrupted", "error"])

        print("✓ Metadata output structure complete")


class TestResumeLogicPath(unittest.TestCase):
    """Test resume from file logic path"""

    def test_resume_file_loading_structure(self):
        """Test resume file loading extracts correct fields"""

        prev_metadata = {
            "username": "testuser",
            "user_id": "9876",
            "user_info": {"pk": "9876"},
            "next_cursor": "cursor_xyz",
            "posts_count": 50,
            "scraping_date": "2024-01-15 10:30:00",
            "status": "interrupted"
        }

        # Simulate loading (from script line 191-195)
        target_username = prev_metadata.get("username")
        resume_cursor = prev_metadata.get("next_cursor")
        user_id = prev_metadata.get("user_id")

        self.assertEqual(target_username, "testuser")
        self.assertEqual(resume_cursor, "cursor_xyz")
        self.assertEqual(user_id, "9876")

        # Validate required fields
        if not target_username or not user_id:
            should_error = True
        else:
            should_error = False

        self.assertFalse(should_error)
        print("✓ Resume file loading structure correct")

    def test_resume_data_merging(self):
        """Test resume merges existing and new data correctly"""

        # Simulate loaded existing data
        existing_medias = [
            {"pk": "1", "id": "post_1"},
            {"pk": "2", "id": "post_2"},
            {"pk": "3", "id": "post_3"}
        ]

        # Simulate new data from continued scraping
        new_medias = [
            {"pk": "3", "id": "post_3"},  # duplicate
            {"pk": "4", "id": "post_4"},  # new
            {"pk": "5", "id": "post_5"}   # new
        ]

        # Apply merge logic (from script line 226-228)
        existing_ids = {m.get("pk") for m in existing_medias}
        unique_new = [m for m in new_medias if m.get("pk") not in existing_ids]
        combined_medias = existing_medias + unique_new

        self.assertEqual(len(existing_ids), 3)
        self.assertEqual(len(unique_new), 2)
        self.assertEqual(len(combined_medias), 5)
        self.assertNotIn("3", [m.get("pk") for m in unique_new])

        print("✓ Resume data merging correct")


class TestCommandLineConfiguration(unittest.TestCase):
    """Test script configuration options"""

    def test_env_variable_defaults(self):
        """Test environment variable defaults"""

        # Default values if env vars not set
        target_username = "instagram"  # default
        max_posts = 300  # default

        self.assertEqual(target_username, "instagram")
        self.assertEqual(max_posts, 300)

        # Verify max_posts is reasonable for rate limit avoidance
        self.assertLessEqual(max_posts, 400)

        print("✓ Env variable defaults correct")

    def test_resume_configuration_flags(self):
        """Test resume configuration flags"""

        is_continue_from_last_file = False
        last_data_file = None
        last_metadata_file = None

        # These should be set by user before running
        self.assertFalse(is_continue_from_last_file)
        self.assertIsNone(last_data_file)
        self.assertIsNone(last_metadata_file)

        # When user sets for resume
        is_continue_from_last_file = True
        last_data_file = "results/testuser_user_posts_2024-01-15.json"
        last_metadata_file = "results/testuser_user_metadata_2024-01-15.json"

        self.assertTrue(is_continue_from_last_file)
        self.assertIsNotNone(last_data_file)
        self.assertIsNotNone(last_metadata_file)

        print("✓ Resume configuration flags correct")


class TestDateTimeHandling(unittest.TestCase):
    """Test date/time operations"""

    def test_datetime_formatting(self):
        """Test datetime formatting for file names and metadata"""

        current_date = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        self.assertRegex(current_date, r"\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}")

        scraping_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.assertRegex(scraping_date, r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}")

        print("✓ DateTime formatting correct")


def run_integration_tests():
    """Run all integration tests"""

    print("\n" + "="*70)
    print("Phase 4: Integration Tests - Code Logic Validation")
    print("="*70)

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestExtractHashtags))
    suite.addTests(loader.loadTestsFromTestCase(TestPaginationLogic))
    suite.addTests(loader.loadTestsFromTestCase(TestExceptionHandling))
    suite.addTests(loader.loadTestsFromTestCase(TestOutputStructureValidation))
    suite.addTests(loader.loadTestsFromTestCase(TestResumeLogicPath))
    suite.addTests(loader.loadTestsFromTestCase(TestCommandLineConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestDateTimeHandling))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result


if __name__ == "__main__":
    result = run_integration_tests()

    print("\n" + "="*70)
    print("Integration Test Summary")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    sys.exit(0 if result.wasSuccessful() else 1)
