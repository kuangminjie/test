"""Tests for data models."""

from job_automation.core.models import (
    Application,
    ApplicationStatus,
    Job,
    JobType,
    Profile,
)


class TestJob:
    def test_budget_display_hourly(self):
        job = Job(
            job_id="1",
            title="Test",
            description="Desc",
            platform="upwork",
            url="https://example.com",
            budget_min=30,
            budget_max=60,
            hourly_rate=True,
        )
        assert job.budget_display == "$30-$60/hr"

    def test_budget_display_fixed_range(self):
        job = Job(
            job_id="1",
            title="Test",
            description="Desc",
            platform="upwork",
            url="https://example.com",
            budget_min=500,
            budget_max=1000,
        )
        assert job.budget_display == "$500-$1000 fixed"

    def test_budget_display_fixed_min_only(self):
        job = Job(
            job_id="1",
            title="Test",
            description="Desc",
            platform="upwork",
            url="https://example.com",
            budget_min=500,
        )
        assert job.budget_display == "$500+ fixed"

    def test_budget_display_not_specified(self):
        job = Job(
            job_id="1",
            title="Test",
            description="Desc",
            platform="upwork",
            url="https://example.com",
        )
        assert job.budget_display == "Budget not specified"

    def test_default_job_type_is_remote(self):
        job = Job(
            job_id="1",
            title="Test",
            description="Desc",
            platform="upwork",
            url="https://example.com",
        )
        assert job.job_type == JobType.REMOTE


class TestApplication:
    def test_is_submitted_draft(self):
        job = Job(
            job_id="1",
            title="Test",
            description="Desc",
            platform="upwork",
            url="https://example.com",
        )
        profile = Profile(name="Test", title="Dev", email="test@example.com")
        app = Application(job=job, profile=profile)
        assert not app.is_submitted

    def test_is_submitted_after_submit(self):
        job = Job(
            job_id="1",
            title="Test",
            description="Desc",
            platform="upwork",
            url="https://example.com",
        )
        profile = Profile(name="Test", title="Dev", email="test@example.com")
        app = Application(
            job=job,
            profile=profile,
            status=ApplicationStatus.SUBMITTED,
        )
        assert app.is_submitted
