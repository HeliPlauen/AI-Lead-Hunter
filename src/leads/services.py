import os
import re
import logging
import requests
from pydantic import BaseModel, Field
from google import genai
from google.genai import types


logger = logging.getLogger(__name__)

REMOTIVE_URL = "https://remotive.com" + "/api/remote-jobs"

TARGET_KEYWORDS = (
    "automation", "ai", "operations", "data entry", "crm",
    "workflow", "support", "marketing", "assistant", "analyst", "no-code"
)


class LeadEvaluation(BaseModel):
    score: int = Field(ge=1, le=10, description="Fit score from 1 to 10 for an AI automation agency")
    pain_point: str = Field(description="Specific manual bottleneck or operational problem found in the job post")
    automation_idea: str = Field(description="Concrete AI agent or n8n/Python workflow solution we can build for them")
    cold_pitch: str = Field(description="Short, personalized, non-spammy B2B outreach message (max 120 words)")


def clean_html(raw_html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", raw_html)
    return re.sub(r"\s+", " ", text).strip()


def fetch_jobs_from_api(limit: int = 15) -> list[dict]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
    }
    response = requests.get(REMOTIVE_URL, params={"limit": 50}, headers=headers, timeout=15)
    response.raise_for_status()
    jobs = response.json().get("jobs", [])

    filtered = []
    for job in jobs:
        title = job.get("title", "").lower()
        category = job.get("category", "").lower()
        tags = " ".join(job.get("tags", [])).lower()
        if any(kw in title or kw in category or kw in tags for kw in TARGET_KEYWORDS):
            filtered.append({
                "slug": str(job.get("id")),
                "company_name": job.get("company_name", "Unknown"),
                "title": job.get("title", "Unknown"),
                "url": job.get("url", ""),
                "location": job.get("candidate_required_location", "Remote"),
                "description": job.get("description", ""),
            })
        if len(filtered) >= limit:
            break

    return filtered


def analyze_lead_with_gemini(company: str, title: str, description: str) -> LeadEvaluation:
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

    prompt = f"""
    You are a B2B Lead Qualification Specialist for an AI Automation Agency (we build custom AI agents, n8n workflows, and Python integrations).
    Analyze this job posting to determine if this company is a good potential client for automation services (e.g., they are hiring for repetitive manual tasks, CRM ops, customer support, or explicitly looking for AI/automation help).

    Company: {company}
    Role: {title}
    Description: {description[:3500]}
    """

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=LeadEvaluation,
            temperature=0.3,
        ),
    )
    return response.parsed
