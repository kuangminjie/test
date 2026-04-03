"""Tests for CLI module."""

from job_automation.cli import build_parser, main


class TestBuildParser:
    def test_parser_creation(self):
        parser = build_parser()
        assert parser is not None

    def test_search_subcommand(self):
        parser = build_parser()
        args = parser.parse_args(
            ["search", "--platform", "upwork", "--keywords", "python"]
        )
        assert args.command == "search"
        assert args.platform == "upwork"
        assert args.keywords == ["python"]

    def test_apply_subcommand(self):
        parser = build_parser()
        args = parser.parse_args(
            ["apply", "--platform", "upwork", "--job-id", "123"]
        )
        assert args.command == "apply"
        assert args.job_id == "123"

    def test_profile_subcommand(self):
        parser = build_parser()
        args = parser.parse_args(["profile"])
        assert args.command == "profile"

    def test_no_command_shows_help(self):
        # main() with no args should return 0 (help)
        result = main([])
        assert result == 0
