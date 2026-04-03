"""Tests for resume and cover letter generation."""

from job_automation.core.models import Job, JobType, Profile
from job_automation.core.resume import format_profile_summary, generate_cover_letter


def _make_profile(**kwargs) -> Profile:
    defaults = {
        "name": "Jane Doe",
        "title": "Full Stack Developer",
        "email": "jane@example.com",
        "location": "Hong Kong",
        "skills": ["Python", "JavaScript", "React"],
        "experience_years": 5,
        "hourly_rate_usd": 50,
    }
    defaults.update(kwargs)
    return Profile(**defaults)


def _make_job(**kwargs) -> Job:
    defaults = {
        "job_id": "1",
        "title": "Senior Python Developer",
        "description": "Build web applications with Python.",
        "platform": "upwork",
        "url": "https://example.com/job/1",
        "client_name": "Acme Corp",
        "skills_required": ["Python", "Django"],
    }
    defaults.update(kwargs)
    return Job(**defaults)


class TestGenerateCoverLetter:
    def test_includes_job_title(self):
        letter = generate_cover_letter(_make_job(), _make_profile())
        assert "Senior Python Developer" in letter

    def test_includes_client_name(self):
        letter = generate_cover_letter(_make_job(), _make_profile())
        assert "Acme Corp" in letter

    def test_includes_matching_skills(self):
        letter = generate_cover_letter(_make_job(), _make_profile())
        assert "Python" in letter

    def test_includes_experience(self):
        letter = generate_cover_letter(_make_job(), _make_profile())
        assert "5 years" in letter

    def test_includes_applicant_name(self):
        letter = generate_cover_letter(_make_job(), _make_profile())
        assert "Jane Doe" in letter

    def test_no_client_name_uses_hiring_manager(self):
        job = _make_job(client_name="")
        letter = generate_cover_letter(job, _make_profile())
        assert "Hiring Manager" in letter

    def test_hourly_rate_shown_for_hourly_jobs(self):
        job = _make_job(hourly_rate=True)
        letter = generate_cover_letter(job, _make_profile())
        assert "$50/hr" in letter

    def test_no_rate_for_fixed_price_jobs(self):
        job = _make_job(hourly_rate=False)
        letter = generate_cover_letter(job, _make_profile())
        assert "$50/hr" not in letter


class TestFormatProfileSummary:
    def test_includes_name(self):
        summary = format_profile_summary(_make_profile())
        assert "Jane Doe" in summary

    def test_includes_skills(self):
        summary = format_profile_summary(_make_profile())
        assert "Python" in summary
        assert "JavaScript" in summary

    def test_includes_experience(self):
        summary = format_profile_summary(_make_profile())
        assert "5 years" in summary

    def test_includes_rate(self):
        summary = format_profile_summary(_make_profile())
        assert "$50/hr" in summary
