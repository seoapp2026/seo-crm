import unittest
from unittest.mock import patch

from app.config import settings
from app.services.n8n_events import content_event_enabled, deliver_page_changed


class TestN8nEvents(unittest.TestCase):
    def test_disabled_without_both_settings(self):
        with patch.object(settings, "n8n_content_webhook_url", ""), patch.object(
            settings, "n8n_webhook_secret", "secret"
        ), patch("app.services.n8n_events.httpx.post") as post:
            self.assertFalse(content_event_enabled())
            deliver_page_changed(page_id=7, project_id=12, event="page.updated")
            post.assert_not_called()

    def test_delivers_small_signed_payload(self):
        response = unittest.mock.Mock()
        response.raise_for_status.return_value = None
        with patch.object(settings, "n8n_content_webhook_url", "https://n8n.example/webhook/content"), patch.object(
            settings, "n8n_webhook_secret", "secret"
        ), patch("app.services.n8n_events.httpx.post", return_value=response) as post:
            deliver_page_changed(page_id=7, project_id=12, event="page.updated")

        post.assert_called_once_with(
            "https://n8n.example/webhook/content",
            json={"event": "page.updated", "page_id": 7, "project_id": 12},
            headers={"X-SEO-CRM-Webhook-Secret": "secret"},
            timeout=10.0,
        )
