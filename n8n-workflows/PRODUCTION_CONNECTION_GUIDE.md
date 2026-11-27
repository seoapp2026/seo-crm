# Production connection guide: CRM, Notion, n8n and WordPress

## Current verified status

The following has been verified with **CRM Project 5** and the Hostinger WordPress test site:

- CRM to Notion: records can be created and updated without duplicates.
- Notion to CRM: test records can be returned to the CRM.
- CRM to WordPress: the CRM can connect using a dedicated WordPress application password.
- WordPress draft creation/update: two consecutive CRM pushes both returned the same WordPress post URL and ID (`10`). No second draft was created and nothing was published.
- The production backend update route uses the WordPress-compatible `POST` method when updating an existing post. This was fixed in commit `1fdcc72`.

All test workflows remain inactive. The WordPress test was draft-only.

## Intended production flow

1. Content and page data are managed in the CRM.
2. n8n synchronizes the required CRM records to the project's Notion database.
3. A person reviews the item in Notion and marks it approved.
4. n8n calls the CRM WordPress push route, rather than publishing directly with an n8n WordPress node.
5. The CRM creates a WordPress draft on the first push, stores its WordPress ID and URL, then updates that same draft on subsequent pushes.
6. A person reviews and publishes the WordPress draft manually.

## Configure a real project

### 1. WordPress

For each real WordPress site:

1. Create a dedicated WordPress user such as `n8n-integracion`.
2. Use the **Author** role for draft-only publishing. Use Editor only where it is necessary to edit posts created by another user.
3. Go to the user's profile and create a new **Application Password** named for the project.
4. Keep the site URL, username and application password out of chat messages.

### 2. CRM

1. Select the real CRM project.
2. Open **WordPress → Credenciales WP**.
3. Save the exact WordPress site URL, the dedicated username and the application password.
4. Click **Probar Conexión** and confirm the correct WordPress user is returned.
5. Save the credentials in the project.

The credentials are project-specific: a new site needs its own CRM project connection.

### 3. Notion

1. Share the production content database with the Notion integration used by n8n.
2. Ensure n8n can read and update the database.
3. Confirm the workflow property mapping for CRM page ID, approval status, WordPress post ID, WordPress URL, push status and last-push date.

### 4. n8n

1. Use a separate production workflow/project from the inactive test workflows.
2. Store the CRM API key as a Header Auth credential (`X-API-Key`).
3. Store the Notion integration credential in n8n.
4. Configure the real CRM project ID and Notion database ID in the production workflow.
5. Use the template `02-notion-approval-to-wordpress-push.json` as the basis for the approval path.
6. Do not use n8n's direct WordPress update node for production publishing. The CRM WordPress push route owns create-versus-update behavior and records the post identity in the CRM.

## Required production tests

Keep workflows inactive until these tests pass for the real project.

### A. CRM to Notion

1. Create or edit one designated test page in the CRM.
2. Run the CRM-to-Notion workflow.
3. Run it again without changing the page.
4. Confirm that the same Notion row is updated and no duplicate is created.

### B. Notion approval to CRM/WordPress

1. Mark only the test item as approved in Notion.
2. Trigger the approval workflow manually.
3. Confirm the CRM creates one WordPress **draft**.
4. Confirm the CRM stores the WordPress post ID and URL.
5. Confirm Notion records the push result.

### C. Update without duplicates

1. Edit the existing CRM test page.
2. Send it to WordPress again with status **Draft**.
3. Confirm the WordPress post ID and URL are unchanged.
4. Confirm no second WordPress draft exists.

Only after A, B and C pass may scheduled workflows be activated.

## Operating rules

- Keep WordPress output as **Draft** until manual publication is explicitly approved.
- Do not activate test workflows.
- Do not send passwords or API keys through chat.
- Export n8n workflows after meaningful changes.
- Record the owner account, renewal cost and recovery method for each domain, Hostinger plan, WordPress site, Notion workspace, n8n workspace and GitHub repository.
- Revoke an application password promptly if it is no longer required.

## Daily process after handover

1. Create or update content in the CRM.
2. Review it in Notion.
3. Approve it in Notion.
4. Run or allow the approval workflow to create/update the WordPress draft.
5. Review the draft in WordPress.
6. Publish manually when ready.
