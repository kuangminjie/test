"""Command-line interface for job automation."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from job_automation.core.config import (
    load_config,
    parse_preferences,
    parse_profile,
)
from job_automation.core.filters import filter_jobs, rank_jobs
from job_automation.core.models import Application, Job
from job_automation.core.resume import (
    format_profile_summary,
    generate_cover_letter,
)
from job_automation.platforms.upwork import UpworkPlatform

PLATFORMS = {
    "upwork": UpworkPlatform,
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def cmd_search(args: argparse.Namespace) -> int:
    """Handle the 'search' subcommand."""
    config = load_config(args.config)
    profile = parse_profile(config)
    preferences = parse_preferences(config)

    platform_name = args.platform
    if platform_name not in PLATFORMS:
        logger.error("Unknown platform: %s", platform_name)
        return 1

    platform_config = config.get("platforms", {}).get(platform_name, {})
    platform = PLATFORMS[platform_name](platform_config)

    if not platform.authenticate():
        logger.error(
            "Failed to authenticate with %s. Check your credentials.",
            platform_name,
        )
        return 1

    keywords = args.keywords or preferences.search_keywords
    if not keywords:
        logger.error("No search keywords provided.")
        return 1

    jobs = platform.search_jobs(keywords, max_results=args.max_results)
    logger.info("Found %d jobs", len(jobs))

    if args.remote_only:
        from job_automation.core.models import JobType

        preferences.job_types = [JobType.REMOTE]

    filtered = filter_jobs(jobs, preferences, profile.skills)
    ranked = rank_jobs(filtered, profile.skills)

    logger.info(
        "After filtering: %d jobs match your preferences", len(ranked)
    )
    for i, job in enumerate(ranked, 1):
        print(f"\n--- Job {i} ---")
        print(f"Title: {job.title}")
        print(f"Type: {job.job_type.value}")
        print(f"Location: {job.location or 'Remote'}")
        print(f"Budget: {job.budget_display}")
        print(f"URL: {job.url}")

    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    """Handle the 'apply' subcommand."""
    config = load_config(args.config)
    profile = parse_profile(config)

    platform_name = args.platform
    if platform_name not in PLATFORMS:
        logger.error("Unknown platform: %s", platform_name)
        return 1

    platform_config = config.get("platforms", {}).get(platform_name, {})
    platform = PLATFORMS[platform_name](platform_config)

    if not platform.authenticate():
        logger.error("Failed to authenticate with %s.", platform_name)
        return 1

    job = platform.get_job_details(args.job_id)
    if job is None:
        logger.error("Job not found: %s", args.job_id)
        return 1

    if args.cover_letter == "auto":
        cover_letter = generate_cover_letter(job, profile)
    else:
        cover_letter = args.cover_letter

    application = Application(
        job=job,
        profile=profile,
        cover_letter=cover_letter,
        proposed_rate=args.rate or profile.hourly_rate_usd,
    )

    if platform.submit_application(application):
        logger.info("Application submitted successfully!")
        return 0
    else:
        logger.error("Failed to submit application.")
        return 1


def cmd_profile(args: argparse.Namespace) -> int:
    """Handle the 'profile' subcommand."""
    config = load_config(args.config)
    profile = parse_profile(config)
    preferences = parse_preferences(config)

    print("=== Your Profile ===")
    print(format_profile_summary(profile))
    print("\n=== Job Preferences ===")
    print(f"Job Types: {', '.join(t.value for t in preferences.job_types)}")
    if preferences.onsite_locations:
        print(
            f"On-site Locations: {', '.join(preferences.onsite_locations)}"
        )
    if preferences.search_keywords:
        print(
            f"Search Keywords: {', '.join(preferences.search_keywords)}"
        )
    print(
        f"Min Budget: ${preferences.min_budget_usd:.0f}"
    )
    print(
        f"Max Daily Applications: {preferences.max_daily_applications}"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="job-auto",
        description="Automate freelance job bidding and resume submission.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config.yaml"),
        help="Path to configuration file (default: config.yaml)",
    )

    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")

    # search subcommand
    search_parser = subparsers.add_parser(
        "search", help="Search for jobs on a platform"
    )
    search_parser.add_argument(
        "--platform",
        default="upwork",
        choices=list(PLATFORMS.keys()),
        help="Platform to search (default: upwork)",
    )
    search_parser.add_argument(
        "--keywords",
        nargs="+",
        help="Search keywords (overrides config)",
    )
    search_parser.add_argument(
        "--max-results",
        type=int,
        default=20,
        help="Maximum results to return (default: 20)",
    )
    search_parser.add_argument(
        "--remote-only",
        action="store_true",
        help="Only show remote jobs",
    )

    # apply subcommand
    apply_parser = subparsers.add_parser(
        "apply", help="Apply to a specific job"
    )
    apply_parser.add_argument(
        "--platform",
        default="upwork",
        choices=list(PLATFORMS.keys()),
        help="Platform (default: upwork)",
    )
    apply_parser.add_argument(
        "--job-id",
        required=True,
        help="Job ID to apply for",
    )
    apply_parser.add_argument(
        "--cover-letter",
        default="auto",
        help="Cover letter text or 'auto' to generate (default: auto)",
    )
    apply_parser.add_argument(
        "--rate",
        type=float,
        default=0,
        help="Proposed hourly rate in USD",
    )

    # profile subcommand
    subparsers.add_parser(
        "profile", help="Display your profile and preferences"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Main CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    commands = {
        "search": cmd_search,
        "apply": cmd_apply,
        "profile": cmd_profile,
    }

    handler = commands.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    try:
        return handler(args)
    except FileNotFoundError as e:
        logger.error(str(e))
        return 1
    except Exception:
        logger.exception("Unexpected error")
        return 1


if __name__ == "__main__":
    sys.exit(main())
