"""Small, opt-in event bridge from the CRM to n8n.

The bridge is deliberately disabled unless both Railway environment variables
are present.  That lets the event-driven workflows be installed and tested
without changing the production polling workflows first.
"""

import logging

import httpx

from app.config import settings

log = logging.getLogger("app.n8n_events")


def content_event_enabled() -> bool:
    return bool(
        (settings.n8n_content_webhook_url or "").strip()
        and (settings.n8n_webhook_secret or "").strip()
    )


def deliver_page_changed(*, page_id: int, project_id: int, event: str) -> None:
    """Tell n8n that one CRM page needs upserting in Notion.

    Delivery happens after the CRM transaction has committed.  The payload only
    contains identifiers; n8n reads the current page state through its existing
    CRM API credential.  A failure is logged but never rolls back a user edit.
    """
    if not content_event_enabled():
        return

    payload = {
        "event": event,
        "page_id": page_id,
        "project_id": project_id,
    }
    try:
        response = httpx.post(
            settings.n8n_content_webhook_url,
            json=payload,
            headers={"X-SEO-CRM-Webhook-Secret": settings.n8n_webhook_secret},
            timeout=10.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        # Do not interrupt normal CRM work if n8n is temporarily unavailable.
        # n8n retries/monitoring can safely re-send the specific page later.
        log.warning("Could not deliver CRM page event page_id=%s: %s", page_id, exc)
