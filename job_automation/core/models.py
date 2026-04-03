"""Data models for jobs, profiles, and applications."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class JobType(Enum):
    """Type of job arrangement."""

    REMOTE = "remote"
    ONSITE = "onsite"
    HYBRID = "hybrid"


class ApplicationStatus(Enum):
    """Status of a job application."""

    DRAFT = "draft"
    SUBMITTED = "submitted"
    VIEWED = "viewed"
    SHORTLISTED = "shortlisted"
    REJECTED = "rejected"
    ACCEPTED = "accepted"


@dataclass
class Job:
    """Represents a job listing from any platform."""

    job_id: str
    title: str
    description: str
    platform: str
    url: str
    job_type: JobType = JobType.REMOTE
    location: str = ""
    budget_min: float = 0.0
    budget_max: float = 0.0
    hourly_rate: bool = False
    skills_required: list[str] = field(default_factory=list)
    client_name: str = ""
    posted_date: str = ""

    @property
    def budget_display(self) -> str:
        """Human-readable budget string."""
        if self.hourly_rate:
            return f"${self.budget_min:.0f}-${self.budget_max:.0f}/hr"
        if self.budget_max > 0:
            return f"${self.budget_min:.0f}-${self.budget_max:.0f} fixed"
        if self.budget_min > 0:
            return f"${self.budget_min:.0f}+ fixed"
        return "Budget not specified"


@dataclass
class Profile:
    """User profile for job applications."""

    name: str
    title: str
    email: str
    phone: str = ""
    location: str = ""
    bio: str = ""
    skills: list[str] = field(default_factory=list)
    experience_years: int = 0
    hourly_rate_usd: float = 0.0
    resume_file: str = ""


@dataclass
class JobPreferences:
    """User preferences for job filtering."""

    job_types: list[JobType] = field(default_factory=lambda: [JobType.REMOTE])
    onsite_locations: list[str] = field(default_factory=list)
    search_keywords: list[str] = field(default_factory=list)
    min_budget_usd: float = 0.0
    max_daily_applications: int = 10


@dataclass
class Application:
    """Represents a job application/proposal."""

    job: Job
    profile: Profile
    cover_letter: str = ""
    proposed_rate: float = 0.0
    status: ApplicationStatus = ApplicationStatus.DRAFT
    platform_proposal_id: Optional[str] = None

    @property
    def is_submitted(self) -> bool:
        return self.status != ApplicationStatus.DRAFT
