import unittest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.constants import API_PREFIX
from app.database import Base, get_db
from app.main import app
from app.models import Project


class TestProjectArchive(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.Session = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.db = self.Session()
        self.active = Project(name="Live project")
        self.archived = Project(name="Test project", is_archived=True)
        self.db.add_all([self.active, self.archived])
        self.db.commit()

        def override_get_db():
            try:
                yield self.db
            finally:
                pass

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()
        self.db.close()
        Base.metadata.drop_all(bind=self.engine)

    def test_archive_hidden_by_default_and_restorable(self):
        default_rows = self.client.get(f"{API_PREFIX}/projects")
        self.assertEqual(default_rows.status_code, 200)
        self.assertEqual([row["name"] for row in default_rows.json()], ["Live project"])

        all_rows = self.client.get(f"{API_PREFIX}/projects?include_archived=true")
        self.assertEqual(all_rows.status_code, 200)
        self.assertEqual({row["name"] for row in all_rows.json()}, {"Live project", "Test project"})

        archive = self.client.post(f"{API_PREFIX}/projects/{self.active.id}/archive")
        self.assertEqual(archive.status_code, 200)
        self.assertTrue(archive.json()["is_archived"])
        self.assertIsNotNone(archive.json()["archived_at"])

        restore = self.client.post(f"{API_PREFIX}/projects/{self.active.id}/restore")
        self.assertEqual(restore.status_code, 200)
        self.assertFalse(restore.json()["is_archived"])
        self.assertIsNone(restore.json()["archived_at"])

    def test_copy_wordpress_connection_does_not_expose_password(self):
        source = Project(
            name="Archived connection",
            is_archived=True,
            wp_url="https://example.com",
            wp_username="wp-automation",
            wp_app_password="encrypted-value",
        )
        self.db.add(source)
        self.db.commit()

        response = self.client.post(
            f"{API_PREFIX}/projects/{self.active.id}/copy-wordpress-connection/{source.id}"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["wp_url"], "https://example.com")
        self.assertEqual(response.json()["wp_username"], "wp-automation")
        self.assertNotIn("wp_app_password", response.json())

        self.db.refresh(self.active)
        self.assertEqual(self.active.wp_app_password, "encrypted-value")
