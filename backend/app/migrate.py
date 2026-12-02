from sqlalchemy import inspect, text

from app.database import engine


def run_light_migrations():
    """Add columns to existing DBs without Alembic."""
    insp = inspect(engine)
    is_pg = engine.dialect.name == "postgresql"
    statements = []

    if "projects" in insp.get_table_names():
        cols = {c["name"] for c in insp.get_columns("projects")}
        if "gsc_site_url" not in cols:
            statements.append("ALTER TABLE projects ADD COLUMN gsc_site_url TEXT")
        if "ga4_property_id" not in cols:
            statements.append("ALTER TABLE projects ADD COLUMN ga4_property_id TEXT")
        if "wp_url" not in cols:
            statements.append("ALTER TABLE projects ADD COLUMN wp_url TEXT")
        if "wp_username" not in cols:
            statements.append("ALTER TABLE projects ADD COLUMN wp_username TEXT")
        if "wp_app_password" not in cols:
            statements.append("ALTER TABLE projects ADD COLUMN wp_app_password TEXT")
        if "is_archived" not in cols:
            statements.append("ALTER TABLE projects ADD COLUMN is_archived BOOLEAN NOT NULL DEFAULT FALSE")
        if "archived_at" not in cols:
            statements.append(
                "ALTER TABLE projects ADD COLUMN archived_at TIMESTAMP WITH TIME ZONE"
                if is_pg
                else "ALTER TABLE projects ADD COLUMN archived_at DATETIME"
            )

    if "ai_prompts" in insp.get_table_names():
        prompt_cols = {c["name"] for c in insp.get_columns("ai_prompts")}
        if "sort_order" not in prompt_cols:
            statements.append("ALTER TABLE ai_prompts ADD COLUMN sort_order INTEGER NOT NULL DEFAULT 0")
        if "is_system" not in prompt_cols:
            statements.append("ALTER TABLE ai_prompts ADD COLUMN is_system BOOLEAN NOT NULL DEFAULT FALSE")
        if "project_id" not in prompt_cols:
            statements.append("ALTER TABLE ai_prompts ADD COLUMN project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE")
        if is_pg:
            statements.append("ALTER TABLE ai_prompts ALTER COLUMN slug TYPE TEXT USING slug::text")

    if "pages" in insp.get_table_names():
        page_cols = {c["name"] for c in insp.get_columns("pages")}
        if "parent_page_id" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN parent_page_id INTEGER REFERENCES pages(id) ON DELETE SET NULL")
        if "breadcrumb_label" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN breadcrumb_label TEXT")
        if "h1" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN h1 TEXT")
        if "outline_json" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN outline_json TEXT")
        if "seo_title" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN seo_title TEXT")
        if "seo_description" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN seo_description TEXT")
        if "wp_category" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN wp_category TEXT")
        if "wp_tags_json" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN wp_tags_json TEXT")
        if "content_html" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN content_html TEXT")
        if "content_status" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN content_status TEXT NOT NULL DEFAULT 'borrador'")
        if "schema_json" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN schema_json TEXT")
        if "export_ready" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN export_ready BOOLEAN NOT NULL DEFAULT FALSE")
        if "wordpress_post_id" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN wordpress_post_id INTEGER")
            statements.append("CREATE INDEX IF NOT EXISTS ix_pages_wordpress_post_id ON pages (wordpress_post_id)")
        if "wordpress_url" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN wordpress_url TEXT")
        if "canonical_url" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN canonical_url TEXT")
        if "published_at" not in page_cols:
            statements.append(
                "ALTER TABLE pages ADD COLUMN published_at TIMESTAMP WITH TIME ZONE"
                if is_pg
                else "ALTER TABLE pages ADD COLUMN published_at DATETIME"
            )
        if "priority" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN priority INTEGER")
        if "approval_status" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN approval_status TEXT")
        if "approved_action" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN approved_action TEXT")
        if "execution_notes" not in page_cols:
            statements.append("ALTER TABLE pages ADD COLUMN execution_notes TEXT")
        if "updated_at" not in page_cols:
            # SQLite no admite DEFAULT no constante en ADD COLUMN: se añade y se rellena después
            statements.append(
                "ALTER TABLE pages ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE"
                if is_pg
                else "ALTER TABLE pages ADD COLUMN updated_at DATETIME"
            )
            statements.append("UPDATE pages SET updated_at = CURRENT_TIMESTAMP WHERE updated_at IS NULL")

    if "keywords" in insp.get_table_names():
        kw_cols = {c["name"] for c in insp.get_columns("keywords")}
        if "is_primary" not in kw_cols:
            statements.append("ALTER TABLE keywords ADD COLUMN is_primary BOOLEAN NOT NULL DEFAULT FALSE")

    if "niches" in insp.get_table_names():
        niche_cols = {c["name"] for c in insp.get_columns("niches")}
        if "layout_template_text" not in niche_cols:
            statements.append("ALTER TABLE niches ADD COLUMN layout_template_text TEXT")

    if "content_drafts" in insp.get_table_names():
        draft_cols = {c["name"] for c in insp.get_columns("content_drafts")}
        if "content_html" not in draft_cols:
            statements.append("ALTER TABLE content_drafts ADD COLUMN content_html TEXT")
        if "draft_kind" not in draft_cols:
            statements.append("ALTER TABLE content_drafts ADD COLUMN draft_kind TEXT NOT NULL DEFAULT 'texto'")
        if "source_prompt_id" not in draft_cols:
            statements.append("ALTER TABLE content_drafts ADD COLUMN source_prompt_id INTEGER REFERENCES ai_prompts(id) ON DELETE SET NULL")
        if "context_used_json" not in draft_cols:
            statements.append("ALTER TABLE content_drafts ADD COLUMN context_used_json TEXT")

    if "products" in insp.get_table_names():
        prod_cols = {c["name"] for c in insp.get_columns("products")}
        if "provider" not in prod_cols:
            statements.append("ALTER TABLE products ADD COLUMN provider TEXT NOT NULL DEFAULT 'manual'")
        if "external_id" not in prod_cols:
            statements.append("ALTER TABLE products ADD COLUMN external_id TEXT")
        if "image_url" not in prod_cols:
            statements.append("ALTER TABLE products ADD COLUMN image_url TEXT")
        if "affiliate_url" not in prod_cols:
            statements.append("ALTER TABLE products ADD COLUMN affiliate_url TEXT")
        if "rating" not in prod_cols:
            statements.append("ALTER TABLE products ADD COLUMN rating TEXT")
        if "raw_payload_json" not in prod_cols:
            statements.append("ALTER TABLE products ADD COLUMN raw_payload_json TEXT")
        if "last_synced_at" not in prod_cols:
            statements.append("ALTER TABLE products ADD COLUMN last_synced_at TIMESTAMP WITH TIME ZONE" if is_pg else "ALTER TABLE products ADD COLUMN last_synced_at DATETIME")

    if not statements:
        return

    for sql in statements:
        try:
            with engine.begin() as conn:
                conn.execute(text(sql))
        except Exception as e:
            print(f"[migrate] Skipped SQL '{sql}': {e}")


# ── W8 (appended): products.availability ────────────────────────────────────
# Additive column per plan section 2.4. main.py already calls
# run_light_migrations(); this wrapper runs the original migrations plus the
# appended ones, so no existing call sites need to change.


def _run_appended_migrations():
    insp = inspect(engine)
    if "products" in insp.get_table_names():
        prod_cols = {c["name"] for c in insp.get_columns("products")}
        if "availability" not in prod_cols:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE products ADD COLUMN availability TEXT"))


_original_run_light_migrations = run_light_migrations


def run_light_migrations():  # noqa: F811
    _original_run_light_migrations()
    _run_appended_migrations()


# ── W3/W4 (appended): pages.brief_text ──────────────────────────────────────
# Editable per-page brief (docs/client_reply_journey Step 7 small PLANNED
# addition). Same append-only wrapper pattern as above.


def _run_appended_migrations_brief():
    insp = inspect(engine)
    if "pages" in insp.get_table_names():
        page_cols = {c["name"] for c in insp.get_columns("pages")}
        if "brief_text" not in page_cols:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE pages ADD COLUMN brief_text TEXT"))


_previous_run_light_migrations = run_light_migrations


def run_light_migrations():  # noqa: F811
    _previous_run_light_migrations()
    _run_appended_migrations_brief()
