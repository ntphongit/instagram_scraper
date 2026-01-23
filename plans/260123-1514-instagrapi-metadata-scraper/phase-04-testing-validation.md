# Phase 4: Testing & Validation

## Context Links

- [Phase 3: Error Handling](phase-03-error-handling-resumption.md)
- Existing results: `results/` directory

## Overview

- **Priority**: Medium
- **Status**: pending
- **Effort**: 15m

Validate script functionality with real Instagram accounts.

## Key Insights

- Test with small max_posts first (10-20)
- Use public accounts with known post counts
- Verify JSON output structure matches Media type
- Confirm resume functionality works end-to-end

## Requirements

### Functional
- Script runs without errors
- Output JSON is valid and complete
- Resume produces merged, deduplicated data
- All Media fields present in output

### Non-functional
- Console output clear and informative
- No credentials in output files

## Test Cases

### Test 1: Basic Scrape (Small Account)

```bash
# Set in script:
# target_username = "instagram"  # Or any public account
# max_posts = 10

python scrape_user_posts.py
```

**Expected**:
- Outputs 10 posts to `results/{username}_user_posts_{date}.json`
- Metadata file created with user_info and cursor
- Console shows progress

### Test 2: Pagination (Medium Account)

```bash
# Set max_posts = 50
python scrape_user_posts.py
```

**Expected**:
- Multiple pagination requests logged
- 50 posts in output (or all if user has < 50)
- Delays visible in console

### Test 3: Interrupt & Resume

```bash
# Step 1: Start scrape with max_posts = 100
# Step 2: Ctrl+C after ~30 posts
# Step 3: Note output files
# Step 4: Set is_continue_from_last_file = True
#         last_data_file = "results/{file from step 3}"
#         last_metadata_file = "results/{metadata file}"
# Step 5: Run again
```

**Expected**:
- First run saves partial data
- Second run loads existing, fetches more
- Final output has combined unique posts

### Test 4: Private Account

```bash
# Set target_username to a known private account
python scrape_user_posts.py
```

**Expected**:
- Script exits with "private account" message
- No data files created

### Test 5: Invalid Username

```bash
# Set target_username = "thisisnotarealuser12345xyz"
python scrape_user_posts.py
```

**Expected**:
- Script exits with "User not found" message

## Validation Checklist

### JSON Output Structure

Verify output contains expected Media fields:

```python
import json

with open("results/xxx_user_posts_xxx.json") as f:
    posts = json.load(f)

# Check first post has required fields
required_fields = [
    "pk", "id", "code", "taken_at", "media_type",
    "user", "caption_text", "like_count", "comment_count",
    "ig_url", "ig_hashtags"
]

for field in required_fields:
    assert field in posts[0], f"Missing: {field}"

print("All required fields present!")
```

### Metadata Structure

```python
with open("results/xxx_user_metadata_xxx.json") as f:
    meta = json.load(f)

assert "username" in meta
assert "user_id" in meta
assert "user_info" in meta
assert "posts_count" in meta
assert "next_cursor" in meta
assert "scraping_date" in meta
assert "status" in meta

print("Metadata structure valid!")
```

## Todo List

- [ ] Run Test 1: Basic scrape
- [ ] Run Test 2: Pagination test
- [ ] Run Test 3: Resume test
- [ ] Run Test 4: Private account handling
- [ ] Run Test 5: Invalid username handling
- [ ] Validate JSON output structure
- [ ] Validate metadata structure

## Success Criteria

- [ ] All 5 tests pass
- [ ] JSON output matches expected structure
- [ ] No unhandled exceptions
- [ ] Resume works correctly
- [ ] Error messages are clear

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Account challenge during test | Medium | Low | Use fresh session, small batches |
| Test account goes private | Low | Low | Have backup test accounts |

## Security Considerations

- Test with non-sensitive accounts
- Delete test output files after validation

## Next Steps

After all tests pass:
1. Document usage in script header
2. Optionally add CLI argument parsing (future enhancement)
3. Consider moving credentials to .env file (future enhancement)

---

## Unresolved Questions

1. Should CLI args be added for target_username/max_posts? (Recommend: future phase, keep simple for now)
2. Should credentials move to .env? (Recommend: yes, but out of scope for this plan)
