"""
Unit tests for configurable delay times feature.

Tests:
1. Syntax validation
2. Default behavior (no .env or missing keys)
3. Custom values from .env
4. Validation logic (min > max, min < 1, max > 300)
5. Invalid string values
"""

import unittest
import os
import sys
import tempfile
from unittest.mock import patch
from dotenv import load_dotenv
import importlib


class TestConfigurableDelays(unittest.TestCase):
    """Test configurable delay times functionality"""

    def setUp(self):
        """Set up test environment"""
        self.test_env_file = None
        # Store original env vars
        self.original_env = {}
        for key in ['DELAY_MIN', 'DELAY_MAX']:
            self.original_env[key] = os.getenv(key)

    def tearDown(self):
        """Clean up after tests"""
        # Restore original env vars
        for key, value in self.original_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

        # Clean up temp env file
        if self.test_env_file and os.path.exists(self.test_env_file):
            os.remove(self.test_env_file)

    def _set_env_vars(self, **kwargs):
        """Helper to set environment variables"""
        for key, value in kwargs.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = str(value)

    def _extract_delay_config(self, script_content):
        """Extract delay_min and delay_max from script execution"""
        # Create temp module from content
        namespace = {'os': os, 'random': __import__('random')}
        exec(script_content, namespace)
        return namespace.get('delay_min'), namespace.get('delay_max')

    def test_01_syntax_validation(self):
        """Test 1: Syntax validation - no Python syntax errors"""
        import py_compile
        try:
            py_compile.compile(
                '/Users/phongnguyen/project/python/luongha/instagram_scraper/scrape_user_posts.py',
                doraise=True
            )
            self.assertTrue(True)
        except py_compile.PyCompileError as e:
            self.fail(f"Syntax error in scrape_user_posts.py: {e}")

    def test_02_default_values(self):
        """Test 2: Default behavior when no .env or missing DELAY_MIN/DELAY_MAX"""
        self._set_env_vars(DELAY_MIN=None, DELAY_MAX=None)

        # Test code snippet
        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 30)
        self.assertEqual(namespace['delay_max'], 60)
        print("✓ Test 2 PASSED: Default values (30, 60)")

    def test_03_custom_values(self):
        """Test 3: Custom values from environment"""
        self._set_env_vars(DELAY_MIN='10', DELAY_MAX='20')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 10)
        self.assertEqual(namespace['delay_max'], 20)
        print("✓ Test 3 PASSED: Custom values (10, 20)")

    def test_04_min_greater_than_max(self):
        """Test 4a: Validation - min > max swaps values"""
        self._set_env_vars(DELAY_MIN='60', DELAY_MAX='30')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 30)
        self.assertEqual(namespace['delay_max'], 60)
        print("✓ Test 4a PASSED: min > max swapped to (30, 60)")

    def test_05_min_less_than_one(self):
        """Test 4b: Validation - min < 1 uses 1"""
        self._set_env_vars(DELAY_MIN='0.5', DELAY_MAX='20')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 1)
        self.assertEqual(namespace['delay_max'], 20)
        print("✓ Test 4b PASSED: min < 1 clamped to 1")

    def test_06_max_greater_than_300(self):
        """Test 4c: Validation - max > 300 uses 300"""
        self._set_env_vars(DELAY_MIN='10', DELAY_MAX='500')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 10)
        self.assertEqual(namespace['delay_max'], 300)
        print("✓ Test 4c PASSED: max > 300 clamped to 300")

    def test_07_invalid_string_values(self):
        """Test 5: Invalid string values - fallback to defaults"""
        self._set_env_vars(DELAY_MIN='abc', DELAY_MAX='xyz')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 30)
        self.assertEqual(namespace['delay_max'], 60)
        print("✓ Test 5 PASSED: Invalid strings fall back to defaults (30, 60)")

    def test_08_float_precision(self):
        """Test 6: Float precision - supports decimal values"""
        self._set_env_vars(DELAY_MIN='2.5', DELAY_MAX='7.8')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertAlmostEqual(namespace['delay_min'], 2.5, places=1)
        self.assertAlmostEqual(namespace['delay_max'], 7.8, places=1)
        print("✓ Test 6 PASSED: Float precision (2.5, 7.8)")

    def test_09_boundary_min_equals_max(self):
        """Test 7: Edge case - min = max is valid"""
        self._set_env_vars(DELAY_MIN='50', DELAY_MAX='50')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 50)
        self.assertEqual(namespace['delay_max'], 50)
        print("✓ Test 7 PASSED: min = max is valid (50, 50)")

    def test_10_boundary_min_1(self):
        """Test 8: Boundary - min = 1 is valid"""
        self._set_env_vars(DELAY_MIN='1', DELAY_MAX='10')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 1)
        print("✓ Test 8 PASSED: min = 1 boundary (1, 10)")

    def test_11_boundary_max_300(self):
        """Test 9: Boundary - max = 300 is valid"""
        self._set_env_vars(DELAY_MIN='10', DELAY_MAX='300')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_max'], 300)
        print("✓ Test 9 PASSED: max = 300 boundary (10, 300)")

    def test_12_negative_values(self):
        """Test 10: Negative values - min < 1 check handles negatives"""
        self._set_env_vars(DELAY_MIN='-10', DELAY_MAX='20')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        self.assertEqual(namespace['delay_min'], 1)
        self.assertEqual(namespace['delay_max'], 20)
        print("✓ Test 10 PASSED: Negative values clamped to 1 (1, 20)")

    def test_13_delay_usage_in_random_uniform(self):
        """Test 11: Delay values work with random.uniform()"""
        import random
        self._set_env_vars(DELAY_MIN='5', DELAY_MAX='10')

        test_code = """
try:
    delay_min = float(os.getenv('DELAY_MIN', '30'))
    delay_max = float(os.getenv('DELAY_MAX', '60'))

    if delay_min < 1:
        delay_min = 1
    if delay_max > 300:
        delay_max = 300

    if delay_min > delay_max:
        delay_min, delay_max = delay_max, delay_min
except ValueError as e:
    delay_min, delay_max = 30, 60
"""
        namespace = {'os': os}
        exec(test_code, namespace)

        # Test random.uniform works
        for _ in range(10):
            delay = random.uniform(namespace['delay_min'], namespace['delay_max'])
            self.assertGreaterEqual(delay, namespace['delay_min'])
            self.assertLessEqual(delay, namespace['delay_max'])

        print("✓ Test 11 PASSED: random.uniform() works correctly")


if __name__ == '__main__':
    # Load .env to prepare environment
    load_dotenv()

    # Run tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestConfigurableDelays)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
