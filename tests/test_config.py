"""Tests for configuration parsing."""

import tempfile
from pathlib import Path

import yaml

from job_automation.core.config import load_config, parse_preferences, parse_profile
from job_automation.core.models import JobType


SAMPLE_CONFIG = {
    "profile": {
        "name": "Jane Doe",
        "title": "Full Stack Developer",
        "email": "jane@example.com",
        "phone": "+852-1234-5678",
        "location": "Hong Kong",
        "bio": "Experienced developer.",
        "skills": ["Python", "JavaScript", "React"],
        "experience_years": 5,
        "hourly_rate_usd": 50,
        "resume_file": "resume.pdf",
    },
    "preferences": {
        "job_types": ["remote", "onsite"],
        "onsite_locations": ["Hong Kong"],
        "search_keywords": ["python developer", "web development"],
        "min_budget_usd": 100,
        "max_daily_applications": 10,
    },
    "platforms": {
        "upwork": {
            "client_id": "test_id",
            "client_secret": "test_secret",
        }
    },
}


class TestLoadConfig:
    def test_load_valid_config(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False
        ) as f:
            yaml.dump(SAMPLE_CONFIG, f)
            f.flush()
            config = load_config(f.name)
        assert config["profile"]["name"] == "Jane Doe"

    def test_load_missing_config_raises(self):
        import pytest

        with pytest.raises(FileNotFoundError):
            load_config("/nonexistent/path.yaml")


class TestParseProfile:
    def test_parse_full_profile(self):
        profile = parse_profile(SAMPLE_CONFIG)
        assert profile.name == "Jane Doe"
        assert profile.title == "Full Stack Developer"
        assert profile.email == "jane@example.com"
        assert profile.location == "Hong Kong"
        assert "Python" in profile.skills
        assert profile.experience_years == 5
        assert profile.hourly_rate_usd == 50

    def test_parse_empty_config(self):
        profile = parse_profile({})
        assert profile.name == ""
        assert profile.skills == []


class TestParsePreferences:
    def test_parse_full_preferences(self):
        prefs = parse_preferences(SAMPLE_CONFIG)
        assert JobType.REMOTE in prefs.job_types
        assert JobType.ONSITE in prefs.job_types
        assert "Hong Kong" in prefs.onsite_locations
        assert prefs.min_budget_usd == 100
        assert prefs.max_daily_applications == 10

    def test_parse_empty_defaults_to_remote(self):
        prefs = parse_preferences({})
        assert prefs.job_types == [JobType.REMOTE]
        assert prefs.onsite_locations == []

    def test_parse_invalid_job_type_defaults(self):
        config = {"preferences": {"job_types": ["invalid_type"]}}
        prefs = parse_preferences(config)
        assert prefs.job_types == [JobType.REMOTE]
