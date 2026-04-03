# Job Automation

自动化接单和简历投递工具 — Automate freelance job bidding and resume/job application submission.

## Features

- **Job Search**: Search for freelance jobs on platforms like Upwork with configurable filters
- **Job Filtering**: Filter jobs by location (e.g. Hong Kong on-site) and work type (remote)
- **Job Bidding**: Automate proposal/bid submission with cover letter generation
- **Resume Management**: Manage resume profiles and tailor applications per job

## Quick Start

```bash
# Install
pip install -e ".[dev]"

# Configure your profile
cp config.example.yaml config.yaml
# Edit config.yaml with your details

# Search for jobs
job-auto search --platform upwork --keywords "python developer"

# Filter jobs matching your preferences
job-auto search --platform upwork --keywords "web development" --remote-only

# Submit a proposal
job-auto apply --platform upwork --job-id <job_id> --cover-letter auto
```

## Configuration

Copy `config.example.yaml` to `config.yaml` and fill in your details:

- **profile**: Your name, title, skills, experience, and bio
- **preferences**: Job type preferences (remote, on-site locations)
- **platforms**: Platform-specific credentials and settings

## Job Preferences

The tool supports the following job location preferences:

- **Hong Kong on-site**: Accept on-site positions in Hong Kong
- **Remote**: Accept remote positions from anywhere

## Project Structure

```
job_automation/
├── __init__.py
├── cli.py              # Command-line interface
├── core/
│   ├── __init__.py
│   ├── config.py       # Configuration management
│   ├── filters.py      # Job filtering logic
│   ├── models.py       # Data models (Job, Profile, Application)
│   └── resume.py       # Resume management
└── platforms/
    ├── __init__.py
    ├── base.py          # Abstract platform interface
    └── upwork.py        # Upwork platform implementation
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest
```
