from django.conf import settings
from django.test import SimpleTestCase


class OpenAPIDocsTests(SimpleTestCase):
    def test_schema_endpoint_returns_openapi_3(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertIn("openapi:", content)
        self.assertIn("/api/v1/users/", content)

    def test_swagger_ui_endpoint_returns_200(self):
        response = self.client.get("/api/schema/swagger-ui/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response["Content-Type"])

    def test_redoc_endpoint_returns_200(self):
        response = self.client.get("/api/schema/redoc/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response["Content-Type"])


class HardeningSettingsTests(SimpleTestCase):
    def test_celery_soft_time_limit_is_less_than_hard_limit(self):
        self.assertLess(
            settings.CELERY_TASK_SOFT_TIME_LIMIT,
            settings.CELERY_TASK_TIME_LIMIT,
        )

    def test_file_logger_uses_rotating_file_handler(self):
        file_handler = settings.LOGGING["handlers"]["file"]
        self.assertEqual(file_handler["class"], "logging.handlers.RotatingFileHandler")
        self.assertGreater(file_handler["maxBytes"], 0)
        self.assertGreater(file_handler["backupCount"], 0)

    def test_drf_spectacular_is_configured(self):
        self.assertIn("drf_spectacular", settings.INSTALLED_APPS)
        self.assertEqual(
            settings.REST_FRAMEWORK.get("DEFAULT_SCHEMA_CLASS"),
            "drf_spectacular.openapi.AutoSchema",
        )

    def test_sandbox_setting_is_boolean(self):
        self.assertIsInstance(settings.SANDBOX, bool)
