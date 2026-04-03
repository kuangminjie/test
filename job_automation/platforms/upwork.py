"""Upwork platform integration."""

from __future__ import annotations

import logging
from typing import Any

from job_automation.core.models import Application, Job, JobType
from job_automation.platforms.base import PlatformBase

logger = logging.getLogger(__name__)


class UpworkPlatform(PlatformBase):
    """Integration with the Upwork freelancing platform.

    Uses Upwork's API to search for jobs and submit proposals.
    Requires API credentials configured in config.yaml.
    """

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self._config = config or {}
        self._authenticated = False

    @property
    def name(self) -> str:
        return "upwork"

    def authenticate(self) -> bool:
        """Authenticate with Upwork using API credentials.

        Returns:
            True if authentication was successful.
        """
        client_id = self._config.get("client_id", "")
        client_secret = self._config.get("client_secret", "")

        if not client_id or not client_secret:
            logger.warning(
                "Upwork API credentials not configured. "
                "Set client_id and client_secret in config.yaml."
            )
            return False

        # NOTE: In production, this would perform OAuth2 authentication
        # with the Upwork API. For now, we validate credentials are present.
        logger.info("Upwork authentication: credentials configured")
        self._authenticated = True
        return True

    def search_jobs(
        self,
        keywords: list[str],
        max_results: int = 20,
    ) -> list[Job]:
        """Search for jobs on Upwork.

        Args:
            keywords: Search keywords/terms.
            max_results: Maximum number of results.

        Returns:
            List of matching Job instances.
        """
        if not self._authenticated:
            logger.warning("Not authenticated. Call authenticate() first.")
            return []

        query = " ".join(keywords)
        logger.info(
            "Searching Upwork for: '%s' (max %d results)",
            query,
            max_results,
        )

        # NOTE: In production, this would call the Upwork API:
        # GET /api/v3/jobs/search?q=<query>&paging=0;<max_results>
        # For now, return empty list - actual API integration requires
        # valid OAuth2 tokens.
        return []

    def submit_application(self, application: Application) -> bool:
        """Submit a proposal on Upwork.

        Args:
            application: The application/proposal to submit.

        Returns:
            True if submission was successful.
        """
        if not self._authenticated:
            logger.warning("Not authenticated. Call authenticate() first.")
            return False

        if not application.cover_letter:
            logger.warning("Cover letter is empty. Skipping submission.")
            return False

        logger.info(
            "Submitting proposal for job: %s (rate: $%.0f/hr)",
            application.job.title,
            application.proposed_rate,
        )

        # NOTE: In production, this would call the Upwork API to submit
        # a proposal. For now, log the intent.
        return False

    def get_job_details(self, job_id: str) -> Job | None:
        """Get details of a specific Upwork job.

        Args:
            job_id: Upwork job identifier.

        Returns:
            Job instance or None.
        """
        if not self._authenticated:
            logger.warning("Not authenticated. Call authenticate() first.")
            return None

        logger.info("Fetching job details: %s", job_id)

        # NOTE: In production, this would call:
        # GET /api/v3/jobs/<job_id>
        return None

    @staticmethod
    def parse_job_response(data: dict[str, Any]) -> Job:
        """Parse an Upwork API job response into a Job model.

        Args:
            data: Raw API response dictionary for a single job.

        Returns:
            Parsed Job instance.
        """
        job_type = JobType.REMOTE
        location = data.get("location", "")
        if location and "remote" not in location.lower():
            job_type = JobType.ONSITE

        budget = data.get("budget", {})
        amount = budget.get("amount", 0)
        is_hourly = data.get("job_type", "") == "hourly"

        return Job(
            job_id=data.get("id", ""),
            title=data.get("title", ""),
            description=data.get("snippet", data.get("description", "")),
            platform="upwork",
            url=f"https://www.upwork.com/jobs/{data.get('id', '')}",
            job_type=job_type,
            location=location,
            budget_min=amount if is_hourly else 0,
            budget_max=amount,
            hourly_rate=is_hourly,
            skills_required=[
                s.get("name", s) if isinstance(s, dict) else s
                for s in data.get("skills", [])
            ],
            client_name=data.get("client", {}).get("name", ""),
            posted_date=data.get("date_created", ""),
        )
