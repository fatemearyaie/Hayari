from unittest.mock import patch

from django.test import SimpleTestCase, override_settings


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class HealthCheckTests(SimpleTestCase):
    databases = {"default"}

    @patch("Hayari.health.connection")
    def test_health_check_returns_200_when_db_and_cache_are_healthy(self, mock_conn):
        cursor = mock_conn.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = (1,)

        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"status": "ok", "checks": {"database": "ok", "redis": "ok"}},
        )

    @patch("Hayari.health.connection")
    def test_health_check_returns_503_when_db_fails(self, mock_conn):
        mock_conn.cursor.side_effect = RuntimeError("db down")

        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {"status": "degraded", "checks": {"database": "error", "redis": "ok"}},
        )

    @patch("Hayari.health.cache")
    @patch("Hayari.health.connection")
    def test_health_check_returns_503_when_redis_fails(self, mock_conn, mock_cache):
        cursor = mock_conn.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = (1,)
        mock_cache.set.side_effect = RuntimeError("redis down")

        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {"status": "degraded", "checks": {"database": "ok", "redis": "error"}},
        )
