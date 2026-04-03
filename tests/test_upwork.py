"""Tests for Upwork platform integration."""

from job_automation.core.models import JobType
from job_automation.platforms.upwork import UpworkPlatform


class TestUpworkPlatform:
    def test_name(self):
        platform = UpworkPlatform()
        assert platform.name == "upwork"

    def test_authenticate_without_credentials(self):
        platform = UpworkPlatform({})
        assert not platform.authenticate()

    def test_authenticate_with_credentials(self):
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
        }
        platform = UpworkPlatform(config)
        assert platform.authenticate()

    def test_search_without_auth_returns_empty(self):
        platform = UpworkPlatform()
        jobs = platform.search_jobs(["python"])
        assert jobs == []

    def test_get_job_details_without_auth_returns_none(self):
        platform = UpworkPlatform()
        assert platform.get_job_details("123") is None

    def test_parse_job_response_remote(self):
        data = {
            "id": "abc123",
            "title": "Python Developer",
            "description": "Build APIs",
            "location": "",
            "budget": {"amount": 50},
            "job_type": "hourly",
            "skills": [{"name": "Python"}, {"name": "FastAPI"}],
            "client": {"name": "Test Client"},
            "date_created": "2026-01-01",
        }
        job = UpworkPlatform.parse_job_response(data)
        assert job.job_id == "abc123"
        assert job.title == "Python Developer"
        assert job.job_type == JobType.REMOTE
        assert job.hourly_rate is True
        assert "Python" in job.skills_required
        assert job.client_name == "Test Client"

    def test_parse_job_response_onsite(self):
        data = {
            "id": "xyz789",
            "title": "On-site Dev",
            "description": "Office work",
            "location": "Hong Kong",
            "budget": {"amount": 1000},
            "job_type": "fixed",
            "skills": ["JavaScript"],
            "client": {"name": "HK Corp"},
        }
        job = UpworkPlatform.parse_job_response(data)
        assert job.job_type == JobType.ONSITE
        assert job.location == "Hong Kong"
        assert job.hourly_rate is False
        assert "JavaScript" in job.skills_required
