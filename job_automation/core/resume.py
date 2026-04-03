"""Resume and cover letter management."""

from __future__ import annotations

from job_automation.core.models import Job, Profile


def generate_cover_letter(job: Job, profile: Profile) -> str:
    """Generate a cover letter tailored to a specific job.

    Creates a professional cover letter highlighting relevant skills
    and experience that match the job requirements.

    Args:
        job: The job to apply for.
        profile: The applicant's profile.

    Returns:
        Generated cover letter text.
    """
    # Find matching skills
    matching_skills = []
    if job.skills_required and profile.skills:
        job_skills_lower = {s.lower(): s for s in job.skills_required}
        for skill in profile.skills:
            if skill.lower() in job_skills_lower:
                matching_skills.append(skill)

    skills_text = ""
    if matching_skills:
        skills_list = ", ".join(matching_skills)
        skills_text = (
            f"\n\nI have hands-on experience with {skills_list}, "
            f"which aligns well with your requirements."
        )

    experience_text = ""
    if profile.experience_years > 0:
        experience_text = (
            f" With {profile.experience_years} years of professional "
            f"experience"
        )

    rate_text = ""
    if profile.hourly_rate_usd > 0 and job.hourly_rate:
        rate_text = (
            f"\n\nMy hourly rate is ${profile.hourly_rate_usd:.0f}/hr, "
            f"and I am flexible to discuss based on the project scope."
        )

    bio_text = ""
    if profile.bio:
        bio_text = f"\n\n{profile.bio}"

    letter = (
        f"Dear {job.client_name or 'Hiring Manager'},\n\n"
        f"I am writing to express my interest in the \"{job.title}\" "
        f"position.{experience_text}, I am confident in my ability to "
        f"deliver high-quality results for this project."
        f"{skills_text}"
        f"{bio_text}"
        f"{rate_text}\n\n"
        f"I look forward to discussing this opportunity further.\n\n"
        f"Best regards,\n"
        f"{profile.name}"
    )
    return letter


def format_profile_summary(profile: Profile) -> str:
    """Format a profile summary for display.

    Args:
        profile: The user profile.

    Returns:
        Formatted profile summary string.
    """
    lines = [
        f"Name: {profile.name}",
        f"Title: {profile.title}",
        f"Location: {profile.location}",
    ]
    if profile.skills:
        lines.append(f"Skills: {', '.join(profile.skills)}")
    if profile.experience_years:
        lines.append(f"Experience: {profile.experience_years} years")
    if profile.hourly_rate_usd:
        lines.append(f"Rate: ${profile.hourly_rate_usd:.0f}/hr")
    return "\n".join(lines)
