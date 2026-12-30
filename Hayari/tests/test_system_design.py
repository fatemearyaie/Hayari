import logging
from decimal import Decimal
from unittest.mock import MagicMock, patch

import requests
from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.test import SimpleTestCase, TestCase, TransactionTestCase, override_settings
from rest_framework.test import APIClient

from Funds.services.list_cache import DEFAULT_LIST_CACHE_TTL, bump_version, cached_list
from Hayari.celery import log_celery_task_failure
from Hayari.middleware import RequestIDFilter
from Lottery.tasks import LOTTERY_LOCK_KEY, _weighted_sample_without_replacement, run_active_lottery
from Notification.models.notification_models import UserFCMToken, UserNotification
from Users.models.transactions_models import Transaction
from Users.models.users_models import CustomUser
from Users.views.users_views import OTPGeneratorView, OTPVerifyView


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class PaymentIdempotencyTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = CustomUser.objects.create_user(phone="09128880001")
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_duplicate_idempotency_key_creates_only_one_transaction(self):
        resp1 = self.client.post(
            "/api/v1/users/zarinpal/start/",
            {"amount": "500"},
            format="json",
            HTTP_IDEMPOTENCY_KEY="idem-key-1",
        )
        resp2 = self.client.post(
            "/api/v1/users/zarinpal/start/",
            {"amount": "500"},
            format="json",
            HTTP_IDEMPOTENCY_KEY="idem-key-1",
        )
        self.assertEqual(resp1.status_code, 200)
        self.assertEqual(resp2.status_code, 200)
        self.assertEqual(resp1.json()["data"], resp2.json()["data"])
        self.assertEqual(Transaction.objects.filter(user=self.user).count(), 1)

    def test_distinct_idempotency_keys_create_distinct_transactions(self):
        self.client.post(
            "/api/v1/users/zarinpal/start/",
            {"amount": "500"},
            format="json",
            HTTP_IDEMPOTENCY_KEY="idem-key-a",
        )
        self.client.post(
            "/api/v1/users/zarinpal/start/",
            {"amount": "500"},
            format="json",
            HTTP_IDEMPOTENCY_KEY="idem-key-b",
        )
        self.assertEqual(Transaction.objects.filter(user=self.user).count(), 2)


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class ListCacheAndOnCommitTests(TransactionTestCase):
    def setUp(self):
        cache.clear()

    def test_cached_list_sets_bounded_ttl_and_atomic_bump(self):
        with patch("Funds.services.list_cache.cache.set", wraps=cache.set) as spy_set:
            result = cached_list("ns", "ns:ver", {"page": 1}, lambda: [1, 2, 3])
            self.assertEqual(result, [1, 2, 3])
            spy_set.assert_called_once()
            _, kwargs = spy_set.call_args
            self.assertEqual(kwargs.get("timeout"), DEFAULT_LIST_CACHE_TTL)

        bump_version("ns:atomic:ver")
        self.assertEqual(cache.get("ns:atomic:ver"), 2)

    @patch("Notification.signals.notification_signals.send_firebase_task.delay")
    def test_notification_signal_does_not_dispatch_on_rollback(self, delay):
        user = CustomUser.objects.create_user(phone="09128880002")
        UserFCMToken.objects.create(user=user, token="fcm-rollback-token")

        try:
            with transaction.atomic():
                UserNotification.objects.create(user=user, title="T", description="D")
                raise RuntimeError("force rollback")
        except RuntimeError:
            pass

        delay.assert_not_called()


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class ScalabilityAndRateLimitingTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def test_lottery_returns_locked_when_lock_is_held(self):
        cache.set(LOTTERY_LOCK_KEY, "1", timeout=30)
        result = run_active_lottery()
        self.assertEqual(result, {"status": "locked"})

    def test_weighted_reservoir_sampling_selects_unique_positive_winners(self):
        eligible = [(1, 10), (2, 0), (3, 50), (4, 100), (5, -1)]
        winners = _weighted_sample_without_replacement(iter(eligible), 2)
        self.assertEqual(len(winners), 2)
        self.assertEqual(len(set(winners)), 2)
        self.assertTrue(set(winners).issubset({1, 3, 4}))

    def test_weighted_reservoir_sampling_handles_k_larger_than_population(self):
        eligible = [(10, 5), (20, 15)]
        winners = _weighted_sample_without_replacement(iter(eligible), 5)
        self.assertEqual(set(winners), {10, 20})

    def test_otp_views_enforce_dedicated_throttle_scopes(self):
        self.assertEqual(OTPGeneratorView.throttle_scope, "otp_request")
        self.assertEqual(OTPVerifyView.throttle_scope, "otp_verify")
        rates = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]
        self.assertIn("otp_request", rates)
        self.assertIn("otp_verify", rates)


class GatewayResilienceTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(phone="09128880003")
        self.client = APIClient()

    @patch("Users.views.transactions_views.requests.post", side_effect=requests.Timeout("gateway timeout"))
    def test_zarinpal_request_timeout_returns_503(self, mock_post):
        tx = Transaction.objects.create(
            user=self.user,
            amount=Decimal("500"),
            transaction_type=Transaction.TransactionType.Deposit,
        )
        resp = self.client.get(f"/api/v1/users/zarinpal/{tx.pk}/request/")
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(mock_post.call_args.kwargs.get("timeout"), 10)

    @patch("Users.views.transactions_views.requests.post", side_effect=requests.ConnectionError("unreachable"))
    def test_zarinpal_verify_network_error_cancels_tx_and_returns_503(self, mock_post):
        tx = Transaction.objects.create(
            user=self.user,
            amount=Decimal("500"),
            transaction_type=Transaction.TransactionType.Deposit,
        )
        resp = self.client.get(
            "/api/v1/users/zarinpal/verify/",
            {"transaction_id": tx.pk, "Authority": "auth", "Status": "OK"},
        )
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(mock_post.call_args.kwargs.get("timeout"), 10)
        tx.refresh_from_db()
        self.assertEqual(tx.transaction_status, Transaction.TransactionStatus.CANCEL)


class ObservabilityAndDLQTests(SimpleTestCase):
    def test_request_id_middleware_generates_and_echoes_header(self):
        resp1 = self.client.get("/api/schema/")
        self.assertTrue(resp1.has_header("X-Request-ID"))
        self.assertTrue(len(resp1["X-Request-ID"]) > 0)

        resp2 = self.client.get("/api/schema/", HTTP_X_REQUEST_ID="trace-abc-123")
        self.assertEqual(resp2["X-Request-ID"], "trace-abc-123")

    def test_request_id_filter_populates_record_attribute(self):
        record = logging.LogRecord("test", logging.INFO, __file__, 1, "msg", (), None)
        self.assertTrue(RequestIDFilter().filter(record))
        self.assertTrue(hasattr(record, "request_id"))

    def test_celery_task_failure_hook_logs_error(self):
        sender = MagicMock()
        sender.name = "Notification.tasks.send_firebase_task"
        with self.assertLogs("hayari.celery.dlq", level="ERROR") as captured:
            log_celery_task_failure(
                sender=sender,
                task_id="task-999",
                exception=RuntimeError("boom"),
                args=("arg1",),
                kwargs={"k": "v"},
            )
        self.assertTrue(any("task-999" in line and "send_firebase_task" in line for line in captured.output))
