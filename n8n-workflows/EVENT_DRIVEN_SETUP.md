# Event-driven n8n replacement

These two workflows replace the two five-minute schedule triggers. They are
inactive by design until the test below succeeds. They work for every project:
the CRM supplies `project_id` and `page_id`; there is no hard-coded project 12.

## Before activating

1. Import `08-event-crm-page-to-notion.json` and
   `09-event-notion-approved-to-wordpress.json` into n8n. Keep both inactive.
2. Re-select the existing **CRM API Key** and **Notion Integration** credentials
   on every HTTP node. Do not create replacement secrets unnecessarily.
3. In workflow 08, configure Header Auth for the Webhook node with header name
   `X-SEO-CRM-Webhook-Secret` and a newly generated value. Copy that value
   exactly to Railway as `N8N_WEBHOOK_SECRET`.
4. Activate workflow 08. Copy its production webhook URL into Railway as
   `N8N_CONTENT_WEBHOOK_URL`. Deploy the CRM.
5. Create or edit one disposable CRM page. It must appear in Notion once, with
   the correct `crm_page_id` and `project_id`.
6. In the Notion connection settings used by the master **Contenidos** database,
   create a webhook subscription pointing to workflow 09's production URL and
   subscribe to page update events. Notion will send a one-time verification
   token to the n8n execution: copy it and complete verification in Notion.
   This uses Notion's native webhooks, not n8n's polling Notion Trigger. Test
   with a disposable record: setting `approval_status` to `Approved` while
   `wp_pushed` is unchecked must create a WordPress **draft**.
7. Confirm a second approval/edit updates the same WordPress draft, not a new
   post.

Only after all three checks pass: deactivate the two old schedule-trigger
workflows. Keep them exported as rollback copies for 30 days.

## Why this reduces cost

An edit now creates one execution only when there is work. Approval creates one
separate execution. An idle system creates no executions, regardless of how
many projects are configured.

## Rollback

If either event workflow fails, deactivate it, clear the two Railway event
variables, and reactivate the exported schedule workflow. No CRM, Notion or
WordPress records are deleted by this procedure.
