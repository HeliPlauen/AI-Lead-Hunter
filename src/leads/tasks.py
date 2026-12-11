import os
import logging
import requests
from celery import shared_task
from .models import Lead
from leads.services import fetch_jobs_from_api, analyze_lead_with_gemini, clean_html


logger = logging.getLogger(__name__)


def send_to_webhook(lead: Lead) -> bool:
    webhook_url = os.environ.get("N8N_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return False

    payload = {
        "id": lead.id,
        "company": lead.company_name,
        "job_title": lead.job_title,
        "score": lead.ai_score,
        "pain_point": lead.pain_point,
        "automation_idea": lead.automation_idea,
        "pitch": lead.generated_pitch,
        "source_url": lead.source_url,
    }
    try:
        res = requests.post(webhook_url, json=payload, timeout=10)
        res.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Failed to send lead %s to webhook: %s", lead.id, exc)
        return False


@shared_task
def run_lead_hunting_pipeline(limit: int = 10):
    logger.info("Starting automated lead hunting pipeline...")
    jobs = fetch_jobs_from_api(limit=limit)
    processed_count = 0

    for job in jobs:
        slug = job.get("slug")
        if not slug or Lead.objects.filter(external_id=slug).exists():
            continue

        company = job.get("company_name", "Unknown")
        title = job.get("title", "Unknown")
        clean_desc = clean_html(job.get("description", ""))

        try:
            evaluation = analyze_lead_with_gemini(company, title, clean_desc)
        except Exception as exc:
            logger.error("Gemini evaluation failed for %s: %s", slug, exc)
            continue

        is_hot = evaluation.score >= 7
        status = Lead.Status.QUALIFIED if is_hot else Lead.Status.REJECTED

        lead = Lead.objects.create(
            external_id=slug,
            company_name=company,
            job_title=title,
            source_url=job.get("url", ""),
            location=job.get("location", ""),
            raw_description=clean_desc,
            ai_score=evaluation.score,
            pain_point=evaluation.pain_point,
            automation_idea=evaluation.automation_idea,
            generated_pitch=evaluation.cold_pitch,
            status=status,
        )

        if is_hot and send_to_webhook(lead):
            lead.status = Lead.Status.SENT
            lead.save(update_fields=["status"])

        processed_count += 1

    logger.info("Pipeline finished. New leads processed: %d", processed_count)
    return processed_count
