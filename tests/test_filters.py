"""Tests for job filtering logic."""

from job_automation.core.filters import (
    filter_jobs,
    matches_budget,
    matches_job_type,
    matches_skills,
    rank_jobs,
    skill_match_score,
)
from job_automation.core.models import Job, JobPreferences, JobType


def _make_job(**kwargs) -> Job:
    """Helper to create a Job with defaults."""
    defaults = {
        "job_id": "1",
        "title": "Test Job",
        "description": "A test job",
        "platform": "upwork",
        "url": "https://example.com/job/1",
    }
    defaults.update(kwargs)
    return Job(**defaults)


class TestMatchesJobType:
    def test_remote_job_accepted(self):
        job = _make_job(job_type=JobType.REMOTE)
        prefs = JobPreferences(job_types=[JobType.REMOTE])
        assert matches_job_type(job, prefs)

    def test_remote_job_rejected_when_onsite_only(self):
        job = _make_job(job_type=JobType.REMOTE)
        prefs = JobPreferences(job_types=[JobType.ONSITE])
        assert not matches_job_type(job, prefs)

    def test_onsite_hong_kong_accepted(self):
        job = _make_job(
            job_type=JobType.ONSITE, location="Hong Kong"
        )
        prefs = JobPreferences(
            job_types=[JobType.ONSITE],
            onsite_locations=["Hong Kong"],
        )
        assert matches_job_type(job, prefs)

    def test_onsite_other_location_rejected(self):
        job = _make_job(
            job_type=JobType.ONSITE, location="New York"
        )
        prefs = JobPreferences(
            job_types=[JobType.ONSITE],
            onsite_locations=["Hong Kong"],
        )
        assert not matches_job_type(job, prefs)

    def test_onsite_accepted_when_no_location_filter(self):
        job = _make_job(
            job_type=JobType.ONSITE, location="Tokyo"
        )
        prefs = JobPreferences(
            job_types=[JobType.ONSITE],
            onsite_locations=[],
        )
        assert matches_job_type(job, prefs)

    def test_hybrid_accepted_when_remote_ok(self):
        job = _make_job(job_type=JobType.HYBRID, location="London")
        prefs = JobPreferences(job_types=[JobType.REMOTE])
        assert matches_job_type(job, prefs)

    def test_hybrid_accepted_when_onsite_location_matches(self):
        job = _make_job(
            job_type=JobType.HYBRID, location="Hong Kong"
        )
        prefs = JobPreferences(
            job_types=[JobType.ONSITE],
            onsite_locations=["Hong Kong"],
        )
        assert matches_job_type(job, prefs)

    def test_case_insensitive_location_match(self):
        job = _make_job(
            job_type=JobType.ONSITE, location="hong kong"
        )
        prefs = JobPreferences(
            job_types=[JobType.ONSITE],
            onsite_locations=["Hong Kong"],
        )
        assert matches_job_type(job, prefs)


class TestMatchesBudget:
    def test_budget_meets_minimum(self):
        job = _make_job(budget_max=500)
        prefs = JobPreferences(min_budget_usd=100)
        assert matches_budget(job, prefs)

    def test_budget_below_minimum(self):
        job = _make_job(budget_max=50)
        prefs = JobPreferences(min_budget_usd=100)
        assert not matches_budget(job, prefs)

    def test_no_budget_filter(self):
        job = _make_job(budget_max=10)
        prefs = JobPreferences(min_budget_usd=0)
        assert matches_budget(job, prefs)

    def test_no_budget_info_included(self):
        job = _make_job()
        prefs = JobPreferences(min_budget_usd=100)
        assert matches_budget(job, prefs)


class TestMatchesSkills:
    def test_matching_skills(self):
        job = _make_job(skills_required=["Python", "Django"])
        assert matches_skills(job, ["Python", "React"])

    def test_no_matching_skills(self):
        job = _make_job(skills_required=["Java", "Spring"])
        assert not matches_skills(job, ["Python", "React"])

    def test_no_required_skills(self):
        job = _make_job()
        assert matches_skills(job, ["Python"])

    def test_case_insensitive(self):
        job = _make_job(skills_required=["python"])
        assert matches_skills(job, ["Python"])


class TestSkillMatchScore:
    def test_full_match(self):
        job = _make_job(skills_required=["Python", "React"])
        assert skill_match_score(job, ["Python", "React"]) == 1.0

    def test_partial_match(self):
        job = _make_job(
            skills_required=["Python", "React", "Node.js", "Go"]
        )
        score = skill_match_score(job, ["Python", "React"])
        assert score == 0.5

    def test_no_match(self):
        job = _make_job(skills_required=["Java"])
        assert skill_match_score(job, ["Python"]) == 0.0

    def test_no_requirements(self):
        job = _make_job()
        assert skill_match_score(job, ["Python"]) == 1.0


class TestFilterJobs:
    def test_filter_remote_and_hong_kong(self):
        """Core test: accept remote jobs and Hong Kong on-site."""
        jobs = [
            _make_job(
                job_id="1",
                title="Remote Python Dev",
                job_type=JobType.REMOTE,
            ),
            _make_job(
                job_id="2",
                title="HK On-site Dev",
                job_type=JobType.ONSITE,
                location="Hong Kong",
            ),
            _make_job(
                job_id="3",
                title="NYC On-site Dev",
                job_type=JobType.ONSITE,
                location="New York",
            ),
        ]
        prefs = JobPreferences(
            job_types=[JobType.REMOTE, JobType.ONSITE],
            onsite_locations=["Hong Kong"],
        )
        filtered = filter_jobs(jobs, prefs)
        assert len(filtered) == 2
        ids = {j.job_id for j in filtered}
        assert "1" in ids  # remote
        assert "2" in ids  # HK on-site
        assert "3" not in ids  # NYC rejected

    def test_filter_with_budget(self):
        jobs = [
            _make_job(job_id="1", budget_max=500),
            _make_job(job_id="2", budget_max=50),
        ]
        prefs = JobPreferences(
            job_types=[JobType.REMOTE],
            min_budget_usd=100,
        )
        filtered = filter_jobs(jobs, prefs)
        assert len(filtered) == 1
        assert filtered[0].job_id == "1"

    def test_filter_with_skills(self):
        jobs = [
            _make_job(
                job_id="1",
                skills_required=["Python", "Django"],
            ),
            _make_job(
                job_id="2",
                skills_required=["Java", "Spring"],
            ),
        ]
        prefs = JobPreferences(job_types=[JobType.REMOTE])
        filtered = filter_jobs(
            jobs, prefs, profile_skills=["Python", "React"]
        )
        assert len(filtered) == 1
        assert filtered[0].job_id == "1"


class TestRankJobs:
    def test_rank_by_skill_match(self):
        jobs = [
            _make_job(
                job_id="1",
                skills_required=["Java"],
            ),
            _make_job(
                job_id="2",
                skills_required=["Python", "React"],
            ),
            _make_job(
                job_id="3",
                skills_required=["Python"],
            ),
        ]
        ranked = rank_jobs(jobs, ["Python", "React"])
        assert ranked[0].job_id == "2"  # 100% match
        assert ranked[1].job_id == "3"  # 100% match
        assert ranked[2].job_id == "1"  # 0% match
