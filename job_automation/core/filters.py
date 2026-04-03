"""Job filtering logic based on user preferences."""

from __future__ import annotations

from job_automation.core.models import Job, JobPreferences, JobType


def matches_job_type(job: Job, preferences: JobPreferences) -> bool:
    """Check if a job's type matches the user's accepted job types.

    For on-site jobs, also verifies the location is in the accepted list.
    """
    if job.job_type == JobType.REMOTE:
        return JobType.REMOTE in preferences.job_types

    if job.job_type == JobType.ONSITE:
        if JobType.ONSITE not in preferences.job_types:
            return False
        if not preferences.onsite_locations:
            return True
        return any(
            loc.lower() in job.location.lower()
            for loc in preferences.onsite_locations
        )

    if job.job_type == JobType.HYBRID:
        # Accept hybrid if either remote or matching on-site is accepted
        if JobType.REMOTE in preferences.job_types:
            return True
        if JobType.ONSITE in preferences.job_types:
            if not preferences.onsite_locations:
                return True
            return any(
                loc.lower() in job.location.lower()
                for loc in preferences.onsite_locations
            )

    return False


def matches_budget(job: Job, preferences: JobPreferences) -> bool:
    """Check if a job meets the minimum budget requirement."""
    if preferences.min_budget_usd <= 0:
        return True
    # If job has no budget info, include it (don't filter out)
    if job.budget_min <= 0 and job.budget_max <= 0:
        return True
    return job.budget_max >= preferences.min_budget_usd


def matches_skills(job: Job, profile_skills: list[str]) -> bool:
    """Check if the user has at least some of the required skills.

    Returns True if no skills are required or if there is any overlap.
    """
    if not job.skills_required:
        return True
    if not profile_skills:
        return False
    job_skills_lower = {s.lower() for s in job.skills_required}
    user_skills_lower = {s.lower() for s in profile_skills}
    return bool(job_skills_lower & user_skills_lower)


def skill_match_score(job: Job, profile_skills: list[str]) -> float:
    """Calculate a skill match score between 0.0 and 1.0."""
    if not job.skills_required:
        return 1.0
    if not profile_skills:
        return 0.0
    job_skills_lower = {s.lower() for s in job.skills_required}
    user_skills_lower = {s.lower() for s in profile_skills}
    overlap = job_skills_lower & user_skills_lower
    return len(overlap) / len(job_skills_lower)


def filter_jobs(
    jobs: list[Job],
    preferences: JobPreferences,
    profile_skills: list[str] | None = None,
) -> list[Job]:
    """Filter a list of jobs based on user preferences.

    Args:
        jobs: List of Job instances to filter.
        preferences: User's job preferences.
        profile_skills: User's skills for skill matching (optional).

    Returns:
        Filtered list of jobs matching all criteria.
    """
    result = []
    for job in jobs:
        if not matches_job_type(job, preferences):
            continue
        if not matches_budget(job, preferences):
            continue
        if profile_skills and not matches_skills(job, profile_skills):
            continue
        result.append(job)
    return result


def rank_jobs(
    jobs: list[Job],
    profile_skills: list[str],
) -> list[Job]:
    """Rank jobs by skill match score (highest first).

    Args:
        jobs: List of jobs to rank.
        profile_skills: User's skills for scoring.

    Returns:
        Jobs sorted by descending skill match score.
    """
    return sorted(
        jobs,
        key=lambda j: skill_match_score(j, profile_skills),
        reverse=True,
    )
