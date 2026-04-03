"""Abstract base class for job platform integrations."""

from __future__ import annotations

from abc import ABC, abstractmethod

from job_automation.core.models import Application, Job


class PlatformBase(ABC):
    """Base class for all platform integrations.

    Each platform (Upwork, Freelancer, etc.) should implement this interface
    to provide job searching and application submission capabilities.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Platform name identifier."""

    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the platform.

        Returns:
            True if authentication was successful.
        """

    @abstractmethod
    def search_jobs(
        self,
        keywords: list[str],
        max_results: int = 20,
    ) -> list[Job]:
        """Search for jobs on the platform.

        Args:
            keywords: Search keywords/terms.
            max_results: Maximum number of results to return.

        Returns:
            List of matching Job instances.
        """

    @abstractmethod
    def submit_application(self, application: Application) -> bool:
        """Submit a job application/proposal.

        Args:
            application: The application to submit.

        Returns:
            True if submission was successful.
        """

    @abstractmethod
    def get_job_details(self, job_id: str) -> Job | None:
        """Get detailed information about a specific job.

        Args:
            job_id: Platform-specific job identifier.

        Returns:
            Job instance or None if not found.
        """
