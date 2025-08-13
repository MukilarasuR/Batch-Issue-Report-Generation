# app/services/batch_service.py
import os
from typing import List
from dotenv import load_dotenv
import logging

from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.db import crud
from app.services.email_service import send_email

# Load env early
load_dotenv()

# Module logger (configured by app/utils/logging_config.setup_logging at startup)
logger = logging.getLogger("app.services.batch_service")

# Optional LLM
USE_LLM = os.getenv("USE_LLM", "false").lower() == "true"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if USE_LLM and OPENAI_API_KEY:
    try:
        from openai import OpenAI
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception:
        USE_LLM = False
        logger.warning("OpenAI library not installed or failed to import. Falling back to Jinja only.")

# Ensure TEMPLATE_DIR resolves to the templates folder inside app/templates
TEMPLATE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "templates"))
env = Environment(loader=FileSystemLoader(TEMPLATE_DIR), autoescape=select_autoescape())

def render_combined_report(batch, issues: List, chef, qc_members: List):
    """
    Render a combined email that contains both the short notification
    and the full detailed report in one message.
    """
    template = env.get_template("report_template.j2")
    raw_text = template.render(batch=batch, issues=issues, chef=chef, qc_members=qc_members)

    # Optional LLM polish
    if USE_LLM and OPENAI_API_KEY:
        try:
            logger.info("Using LLM to polish report for batch %s", getattr(batch, "batch_number", "<unknown>"))
            response = openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a professional report writer."},
                    {"role": "user", "content": f"Polish this report for clarity and professionalism:\n\n{raw_text}"}
                ],
                temperature=0.3
            )
            polished = response.choices[0].message.content.strip()
            logger.debug("LLM polished text length: %d", len(polished))
            return polished
        except Exception as e:
            logger.exception("LLM polishing failed for batch %s: %s", getattr(batch, "batch_number", None), e)
            logger.info("Falling back to raw Jinja output.")
            return raw_text
    else:
        return raw_text

def process_all_open_issues(db):
    """
    Fetch open issues, group by batch, render combined report (Jinja + optional LLM),
    and send it in a single email to all unique recipients.
    """
    issues = crud.get_all_active_issues(db)
    if not issues:
        logger.info("No active issues found to process.")
        return

    # Group issues by batch id
    batches = {}
    for iss in issues:
        batches.setdefault(iss.fk_batch_id, []).append(iss)

    # Process each batch
    for batch_id, issues_for_batch in batches.items():
        batch = crud.get_batch_by_id(db, batch_id)
        if not batch:
            logger.warning("Batch id %s not found (skipping)", batch_id)
            continue

        chef_user = getattr(batch, "chef", None)
        qc_managers = crud.get_batch_qc_managers(db, batch_id)

        qc_emails = [m.email for m in qc_managers if getattr(m, "email", None)]
        chef_email = getattr(chef_user, "email", None) if chef_user else None

        logger.info(
            "Processing batch %s -> chef %s qc_emails %s",
            getattr(batch, "batch_number", batch_id),
            chef_email,
            qc_emails
        )

        combined_report = render_combined_report(batch, issues_for_batch, chef_user, qc_managers)
        subject = f"[Action Required] Batch {getattr(batch, 'batch_number', batch_id)} - {len(issues_for_batch)} issue(s)"

        # Merge recipients into one unique set and ensure no None
        recipients = set()
        if chef_email:
            recipients.add(chef_email)
        recipients.update([e for e in qc_emails if e])

        if not recipients:
            logger.warning("No recipients found for batch %s; skipping email send", getattr(batch, "batch_number", batch_id))
            continue

        for r in recipients:
            try:
                send_email(r, subject, combined_report)
                logger.info("Sent combined report to %s for batch %s", r, getattr(batch, "batch_number", batch_id))
            except Exception as e:
                logger.exception("Failed to send email to %s for batch %s: %s", r, getattr(batch, "batch_number", batch_id), e)
