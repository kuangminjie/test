"""Configuration management for job automation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from job_automation.core.models import JobPreferences, JobType, Profile

DEFAULT_CONFIG_PATH = Path("config.yaml")


def load_config(path: Path | str = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """Load configuration from a YAML file.

    Args:
        path: Path to the configuration YAML file.

    Returns:
        Parsed configuration dictionary.

    Raises:
        FileNotFoundError: If the config file does not exist.
        yaml.YAMLError: If the config file is invalid YAML.
    """
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}. "
            "Copy config.example.yaml to config.yaml and fill in your details."
        )
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def parse_profile(config: dict[str, Any]) -> Profile:
    """Parse a Profile from the config dictionary.

    Args:
        config: Full configuration dictionary (must contain 'profile' key).

    Returns:
        A populated Profile instance.
    """
    p = config.get("profile", {})
    return Profile(
        name=p.get("name", ""),
        title=p.get("title", ""),
        email=p.get("email", ""),
        phone=p.get("phone", ""),
        location=p.get("location", ""),
        bio=p.get("bio", "").strip(),
        skills=p.get("skills", []),
        experience_years=p.get("experience_years", 0),
        hourly_rate_usd=p.get("hourly_rate_usd", 0.0),
        resume_file=p.get("resume_file", ""),
    )


def parse_preferences(config: dict[str, Any]) -> JobPreferences:
    """Parse JobPreferences from the config dictionary.

    Args:
        config: Full configuration dictionary (must contain 'preferences' key).

    Returns:
        A populated JobPreferences instance.
    """
    prefs = config.get("preferences", {})
    raw_types = prefs.get("job_types", ["remote"])
    job_types = []
    for t in raw_types:
        try:
            job_types.append(JobType(t.lower()))
        except ValueError:
            pass
    if not job_types:
        job_types = [JobType.REMOTE]

    return JobPreferences(
        job_types=job_types,
        onsite_locations=[
            loc.strip() for loc in prefs.get("onsite_locations", [])
        ],
        search_keywords=prefs.get("search_keywords", []),
        min_budget_usd=prefs.get("min_budget_usd", 0.0),
        max_daily_applications=prefs.get("max_daily_applications", 10),
    )
