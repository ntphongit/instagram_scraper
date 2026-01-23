#!/usr/bin/env python3
"""
Validation script for configurable delay times feature.
Demonstrates delay configuration loading, validation, and usage without full Instagram login.
"""

import os
import sys
import random
from dotenv import load_dotenv

def validate_delay_config():
    """Extract and validate delay configuration like scrape_user_posts.py does"""
    print("\n" + "="*60)
    print("CONFIGURABLE DELAY TIMES - VALIDATION SCRIPT")
    print("="*60)

    # Load environment
    load_dotenv()

    # Extract configuration (mimic lines 34-54 of scrape_user_posts.py)
    try:
        delay_min = float(os.getenv('DELAY_MIN', '30'))
        delay_max = float(os.getenv('DELAY_MAX', '60'))

        print(f"\n[1] Initial values from environment:")
        print(f"    DELAY_MIN = {delay_min}")
        print(f"    DELAY_MAX = {delay_max}")

        # Range validation
        if delay_min < 1:
            print(f"\n[2] Warning: DELAY_MIN ({delay_min}) < 1, using 1")
            delay_min = 1

        if delay_max > 300:
            print(f"\n[2] Warning: DELAY_MAX ({delay_max}) > 300, using 300")
            delay_max = 300

        # Order validation
        if delay_min > delay_max:
            print(f"\n[2] Warning: DELAY_MIN ({delay_min}) > DELAY_MAX ({delay_max}), swapping values")
            delay_min, delay_max = delay_max, delay_min

    except ValueError as e:
        print(f"\n[2] Warning: Invalid delay values, using defaults (30, 60)")
        print(f"    Error: {e}")
        delay_min, delay_max = 30, 60

    print(f"\n[3] Final validated values:")
    print(f"    delay_min = {delay_min}")
    print(f"    delay_max = {delay_max}")

    # Simulate delay usage
    print(f"\n[4] Simulating random delay generation (10 samples):")
    delays = []
    for i in range(10):
        delay = random.uniform(delay_min, delay_max)
        delays.append(delay)
        print(f"    Sample {i+1}: {delay:.2f} seconds")

    avg_delay = sum(delays) / len(delays)
    min_delay = min(delays)
    max_delay = max(delays)

    print(f"\n[5] Delay statistics:")
    print(f"    Average: {avg_delay:.2f}s")
    print(f"    Min sampled: {min_delay:.2f}s")
    print(f"    Max sampled: {max_delay:.2f}s")
    print(f"    Expected range: [{delay_min}, {delay_max}]")

    # Validate ranges
    print(f"\n[6] Validation checks:")
    all_valid = True

    # Check min >= 1
    if delay_min >= 1:
        print(f"    ✓ delay_min >= 1: {delay_min} >= 1")
    else:
        print(f"    ✗ delay_min >= 1: {delay_min} < 1")
        all_valid = False

    # Check max <= 300
    if delay_max <= 300:
        print(f"    ✓ delay_max <= 300: {delay_max} <= 300")
    else:
        print(f"    ✗ delay_max <= 300: {delay_max} > 300")
        all_valid = False

    # Check min <= max
    if delay_min <= delay_max:
        print(f"    ✓ delay_min <= delay_max: {delay_min} <= {delay_max}")
    else:
        print(f"    ✗ delay_min <= delay_max: {delay_min} > {delay_max}")
        all_valid = False

    # Check sampled delays are in range
    all_in_range = all(delay_min <= d <= delay_max for d in delays)
    if all_in_range:
        print(f"    ✓ All sampled delays in range: [{delay_min}, {delay_max}]")
    else:
        print(f"    ✗ Some sampled delays out of range!")
        all_valid = False

    print(f"\n[7] Result: {'PASS' if all_valid else 'FAIL'}")
    print("="*60 + "\n")

    return all_valid


if __name__ == '__main__':
    success = validate_delay_config()
    sys.exit(0 if success else 1)
