# Phase 3: Update Documentation

**Status**: pending
**Effort**: 10min
**Priority**: Low
**Depends On**: Phase 2

---

## Context Links

- Implementation: `./phase-01-instance-state-refactoring.md`
- Tests: `./phase-02-test-verification-scenario.md`
- README: `/README.md`

---

## Overview

Update docs to reflect:
1. Automatic state preservation on exception
2. Resume capability from saved cursor
3. New metadata fields/status values

---

## Documentation Updates

### README.md

Add section under "Features" or "Usage":

```markdown
### State Preservation

If scraping is interrupted (ChallengeRequired, KeyboardInterrupt, errors):
- Partial posts saved to `results/{username}_user_posts_{timestamp}.json`
- Metadata saved with `next_cursor` for resume capability
- Status field indicates interruption type

To resume:
1. Set `is_continue_from_last_file = True` in script
2. Set `last_metadata_file` to saved metadata path
3. Set `last_data_file` to saved posts path
4. Run script again
```

### Code Comments

Update docstrings in `InstagramScraper` class to document:
- State attributes purpose
- `save_progress` behavior
- Exception handling flow

---

## Todo List

- [ ] Update README with state preservation section
- [ ] Add docstrings to InstagramScraper class
- [ ] Document metadata status values
- [ ] Review .env.example if any new vars

---

## Success Criteria

- [ ] README explains state preservation
- [ ] Resume workflow documented
- [ ] Code has appropriate comments
