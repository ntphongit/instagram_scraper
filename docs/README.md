# Documentation Index

Welcome to Instagram Scraper documentation. Start here to navigate all available resources.

## Quick Start

**New to the project?** Start with [Setup & Usage Guide](./setup-and-usage.md)

**Want to understand architecture?** See [System Architecture](./system-architecture.md)

**Looking for development info?** Check [Development Roadmap](./development-roadmap.md)

---

## Documentation Files

### Core Documentation

1. **[Project Overview & PDR](./project-overview-pdr.md)** (2.2 KB)
   - Project summary and objectives
   - Functional and non-functional requirements
   - Phase progress tracking
   - Configuration overview

2. **[System Architecture](./system-architecture.md)** (5.0 KB)
   - Architecture diagrams
   - Component descriptions
   - Data flow documentation
   - Error handling strategy
   - Security implementation

3. **[Code Standards](./code-standards.md)** (3.2 KB)
   - Codebase structure
   - File organization
   - Code quality guidelines
   - Python style standards
   - Development workflow

### User Guides

4. **[Setup & Usage Guide](./setup-and-usage.md)** (3.5 KB)
   - Installation instructions
   - Environment configuration
   - Usage examples
   - Troubleshooting
   - Security best practices

### Development Resources

5. **[Codebase Summary](./codebase-summary.md)** (8.0 KB)
   - Module-by-module breakdown
   - Function documentation
   - Data format specifications
   - Performance characteristics
   - Known limitations

6. **[Development Roadmap](./development-roadmap.md)** (4.5 KB)
   - 5-phase project plan
   - Milestone timeline
   - Risk assessment
   - Resource allocation
   - Success metrics

### Version Control

7. **[CHANGELOG](./CHANGELOG.md)** (3.6 KB)
   - Version history
   - Feature releases
   - Security improvements
   - Breaking changes

---

## By Use Case

### Getting Started
1. Read [Project Overview & PDR](./project-overview-pdr.md) for context
2. Follow [Setup & Usage Guide](./setup-and-usage.md) for installation
3. Review [Code Standards](./code-standards.md) before coding

### Understanding the System
1. Review [System Architecture](./system-architecture.md) for design
2. Check [Codebase Summary](./codebase-summary.md) for implementation details
3. See [Code Standards](./code-standards.md) for style guidelines

### Contributing Code
1. Read [Code Standards](./code-standards.md)
2. Review [System Architecture](./system-architecture.md)
3. Check [Development Roadmap](./development-roadmap.md) for priorities

### Planning Future Work
1. Review [Development Roadmap](./development-roadmap.md)
2. Check [Codebase Summary](./codebase-summary.md) for current state
3. See [CHANGELOG](./CHANGELOG.md) for recent changes

---

## Key Information Quick Reference

### Environment Variables
```
INSTAGRAM_USERNAME      # Required: Login username
INSTAGRAM_PASSWORD      # Required: Login password
INSTAGRAM_2FA_SECRET    # Optional: 2FA recovery key
TARGET_USERNAME         # Default: "instagram"
MAX_POSTS              # Default: 300
```

See [Setup & Usage Guide](./setup-and-usage.md) for details.

### Core Files
- `scrape_user_posts.py` - Main entry point
- `utils.py` - Shared utilities
- `.env.example` - Configuration template

See [Code Standards](./code-standards.md) for full structure.

### Dependencies
- `instagrapi>=2.0.0` - Instagram API client
- `python-dotenv>=0.21.0` - Environment management
- `tqdm>=4.0.0` - Progress bars

See [requirements.txt](../requirements.txt)

---

## Project Status

**Current Phase**: Phase 1 - Core Infrastructure (COMPLETE)

**Last Updated**: 2026-01-23

**Next Phase**: Phase 2 - Data Management & Storage (Planned)

For detailed progress, see [Development Roadmap](./development-roadmap.md)

---

## Common Tasks

### How to install the project?
See [Setup & Usage Guide](./setup-and-usage.md) - Installation section

### How to configure credentials?
See [Setup & Usage Guide](./setup-and-usage.md) - Configuration section

### What files make up the codebase?
See [Code Standards](./code-standards.md) - Codebase Organization section

### How does the system work?
See [System Architecture](./system-architecture.md) - Component Details section

### What's being worked on next?
See [Development Roadmap](./development-roadmap.md) - Phase 2 section

### What changed recently?
See [CHANGELOG](./CHANGELOG.md) - Latest version section

---

## Additional Resources

### Outside Documentation
- [Instagram API Documentation](https://www.instagram.com/developer/)
- [instagrapi GitHub](https://github.com/subzeroid/instagrapi)
- [python-dotenv Documentation](https://github.com/theskumar/python-dotenv)

### Project Files
- [README.md](../README.md) - Project overview
- [requirements.txt](../requirements.txt) - Python dependencies
- [.env.example](../.env.example) - Configuration template
- [.gitignore](../.gitignore) - Git exclusions

---

## Documentation Maintenance

**Last Review**: 2026-01-23
**Maintainer**: docs-manager
**Update Frequency**: Per Phase completion

For documentation updates or issues, refer to Phase 1 completion report.

---

## Questions?

For specific questions:
- **Setup Issues**: See [Setup & Usage Guide](./setup-and-usage.md)
- **Architecture Questions**: See [System Architecture](./system-architecture.md)
- **Code Questions**: See [Code Standards](./code-standards.md) and [Codebase Summary](./codebase-summary.md)
- **Development Plans**: See [Development Roadmap](./development-roadmap.md)
