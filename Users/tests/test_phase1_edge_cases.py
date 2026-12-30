from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.test import APIClient

from Funds.models import Donor, FundRaising
from Users.models.transactions_models import Transaction
from Users.models.users_models import City, Country, CustomUser, OTP
from Users.serializers.users_serializers import OTPVerifySerializer
from Users.services.token_cache import CacheJWTAuthentication
from Users.utils.google_auth import GoogleOIDC


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class CacheJWTAuthenticationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.auth = CacheJWTAuthentication()

    def test_missing_user_id_claim_raises_authentication_failed(self):
        with self.assertRaises(AuthenticationFailed):
            self.auth.get_user({})

    def test_unknown_user_id_raises_authentication_failed(self):
        with self.assertRaises(AuthenticationFailed):
            self.auth.get_user({"user_id": 999999})

    def test_cache_miss_populates_cache_and_returns_active_user(self):
        user = CustomUser.objects.create_user(phone="09121110001")
        resolved = self.auth.get_user({"user_id": user.pk})
        self.assertEqual(resolved.pk, user.pk)
        self.assertIsNotNone(cache.get(f"user:obj:{user.pk}"))

    def test_cache_hit_rejects_user_deactivated_via_queryset_update(self):
        user = CustomUser.objects.create_user(phone="09121110002")
        cache.set(f"user:obj:{user.pk}", user)
        CustomUser.objects.filter(pk=user.pk).update(is_active=False)

        with self.assertRaises(AuthenticationFailed):
            self.auth.get_user({"user_id": user.pk})

        self.assertIsNone(cache.get(f"user:obj:{user.pk}"))

    def test_cache_hit_returns_active_user(self):
        user = CustomUser.objects.create_user(phone="09121110003")
        cache.set(f"user:obj:{user.pk}", user)
        resolved = self.auth.get_user({"user_id": user.pk})
        self.assertEqual(resolved.pk, user.pk)


@override_settings(
    GOOGLE_ISSUERS={"https://accounts.google.com", "accounts.google.com"},
    GOOGLE_ALLOWED_CLIENT_IDS=["web-client", "android-client"],
)
class GoogleOIDCVerificationTests(TestCase):
    @patch("Users.utils.google_auth.google_id_token.verify_oauth2_token")
    def test_valid_audience_without_azp_succeeds(self, verify):
        verify.return_value = {
            "iss": "https://accounts.google.com",
            "email_verified": True,
            "aud": "web-client",
            "exp": 9999999999,
        }
        claims = GoogleOIDC.verify_id_token("mock-token")
        self.assertEqual(claims["aud"], "web-client")

    @patch("Users.utils.google_auth.google_id_token.verify_oauth2_token")
    def test_multi_aud_token_with_allowed_azp_succeeds(self, verify):
        verify.return_value = {
            "iss": "accounts.google.com",
            "email_verified": True,
            "aud": "project-aud",
            "azp": "android-client",
            "exp": 9999999999,
        }
        claims = GoogleOIDC.verify_id_token("mock-token")
        self.assertEqual(claims["azp"], "android-client")

    @patch("Users.utils.google_auth.google_id_token.verify_oauth2_token")
    def test_untrusted_aud_with_untrusted_azp_raises(self, verify):
        verify.return_value = {
            "iss": "https://accounts.google.com",
            "email_verified": True,
            "aud": "bad-aud",
            "azp": "bad-azp",
            "exp": 9999999999,
        }
        with self.assertRaisesRegex(ValueError, "Audience not allowed"):
            GoogleOIDC.verify_id_token("mock-token")

    @patch("Users.utils.google_auth.google_id_token.verify_oauth2_token")
    def test_invalid_issuer_raises(self, verify):
        verify.return_value = {
            "iss": "https://evil.example.com",
            "email_verified": True,
            "aud": "web-client",
            "exp": 9999999999,
        }
        with self.assertRaisesRegex(ValueError, "Invalid issuer"):
            GoogleOIDC.verify_id_token("mock-token")

    @patch("Users.utils.google_auth.google_id_token.verify_oauth2_token")
    def test_unverified_email_raises(self, verify):
        verify.return_value = {
            "iss": "https://accounts.google.com",
            "email_verified": False,
            "aud": "web-client",
            "exp": 9999999999,
        }
        with self.assertRaisesRegex(ValueError, "Email not verified"):
            GoogleOIDC.verify_id_token("mock-token")

    @patch("Users.utils.google_auth.google_id_token.verify_oauth2_token")
    def test_expired_token_raises(self, verify):
        verify.return_value = {
            "iss": "https://accounts.google.com",
            "email_verified": True,
            "aud": "web-client",
            "exp": 1,
        }
        with self.assertRaisesRegex(ValueError, "Token expired"):
            GoogleOIDC.verify_id_token("mock-token")


class OTPVerifyEdgeCaseTests(TestCase):
    def test_missing_otp_returns_validation_error(self):
        serializer = OTPVerifySerializer(data={"username": "09123330001", "otp": "123456"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("اخطار", serializer.errors)

    def test_wrong_otp_code_returns_validation_error(self):
        OTP.objects.create(phone="09123330002", otp="654321")
        serializer = OTPVerifySerializer(data={"username": "09123330002", "otp": "111111"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("اخطار", serializer.errors)

    def test_expired_otp_returns_validation_error(self):
        otp = OTP.objects.create(phone="09123330003", otp="654321")
        OTP.objects.filter(pk=otp.pk).update(created_at=timezone.now() - timedelta(minutes=10))
        serializer = OTPVerifySerializer(data={"username": "09123330003", "otp": "654321"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("اخطار", serializer.errors)

    def test_already_used_otp_returns_validation_error(self):
        OTP.objects.create(phone="09123330004", otp="654321", is_used=True)
        serializer = OTPVerifySerializer(data={"username": "09123330004", "otp": "654321"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("اخطار", serializer.errors)

    def test_valid_otp_marks_used_and_creates_user(self):
        otp = OTP.objects.create(phone="09123330005", otp="654321")
        serializer = OTPVerifySerializer(data={"username": "09123330005", "otp": "654321"})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()
        otp.refresh_from_db()
        self.assertTrue(otp.is_used)
        self.assertTrue(CustomUser.objects.filter(phone="09123330005").exists())


class TransactionBalanceSignalTests(TestCase):
    def test_deposit_complete_increments_balance_once(self):
        user = CustomUser.objects.create_user(phone="09124440001", balance=Decimal("100"))
        tx = Transaction.objects.create(
            user=user,
            amount=Decimal("250"),
            transaction_type=Transaction.TransactionType.Deposit,
        )
        tx.transaction_status = Transaction.TransactionStatus.COMPLETE
        tx.save(update_fields=["transaction_status"])
        user.refresh_from_db()
        self.assertEqual(user.balance, Decimal("350"))

        # Re-saving COMPLETE must not double-credit
        tx.save(update_fields=["transaction_status"])
        user.refresh_from_db()
        self.assertEqual(user.balance, Decimal("350"))

    def test_withdraw_complete_with_sufficient_balance_decrements_balance(self):
        user = CustomUser.objects.create_user(phone="09124440002", balance=Decimal("500"))
        tx = Transaction.objects.create(
            user=user,
            amount=Decimal("200"),
            transaction_type=Transaction.TransactionType.Withdraw,
        )
        tx.transaction_status = Transaction.TransactionStatus.COMPLETE
        tx.save(update_fields=["transaction_status"])
        tx.refresh_from_db()
        user.refresh_from_db()
        self.assertEqual(tx.transaction_status, Transaction.TransactionStatus.COMPLETE)
        self.assertEqual(user.balance, Decimal("300"))

    def test_withdraw_complete_with_insufficient_balance_cancels_transaction(self):
        user = CustomUser.objects.create_user(phone="09124440003", balance=Decimal("100"))
        tx = Transaction.objects.create(
            user=user,
            amount=Decimal("500"),
            transaction_type=Transaction.TransactionType.Withdraw,
        )
        tx.transaction_status = Transaction.TransactionStatus.COMPLETE
        tx.save(update_fields=["transaction_status"])
        tx.refresh_from_db()
        user.refresh_from_db()
        self.assertEqual(tx.transaction_status, Transaction.TransactionStatus.CANCEL)
        self.assertEqual(user.balance, Decimal("100"))


class PaymentFlowEdgeCaseTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(phone="09125550001", balance=Decimal("500"))
        self.client.force_authenticate(user=self.user)
        country = Country.objects.create(name="Iran")
        city = City.objects.create(name="Tehran", country=country)
        self.fundraising = FundRaising.objects.create(
            city=city,
            title="Help",
            description="Test cause",
            total_amount=10000,
            each_don_xp=10,
        )

    def test_start_rejects_invalid_amounts_with_400(self):
        for invalid in ["0", "-50", "not-a-number"]:
            resp = self.client.post("/api/v1/users/zarinpal/start/", {"amount": invalid}, format="json")
            self.assertEqual(resp.status_code, 400, f"Expected 400 for amount={invalid}")

    def test_start_deposit_returns_payment_url(self):
        resp = self.client.post("/api/v1/users/zarinpal/start/", {"amount": "1000"}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("payment_url", resp.json()["data"])

    @patch("Funds.services.donation.send_notification")
    @patch("Funds.services.donation.bump_version")
    @patch("Funds.signals.cache_signals.bump_version")
    def test_start_wallet_only_donation_deducts_balance_and_creates_single_donor(
        self, signal_bump, donation_bump, send_notif
    ):
        resp = self.client.post(
            "/api/v1/users/zarinpal/start/",
            {"amount": "300", "fundraising_id": self.fundraising.pk},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.balance, Decimal("200"))
        self.assertEqual(Donor.objects.filter(user=self.user, fundraising=self.fundraising).count(), 1)

    def test_verify_without_transaction_id_returns_400(self):
        resp = self.client.get("/api/v1/users/zarinpal/verify/")
        self.assertEqual(resp.status_code, 400)

    def test_verify_with_cancelled_status_marks_tx_cancel(self):
        tx = Transaction.objects.create(
            user=self.user,
            fundraising=self.fundraising,
            amount=Decimal("200"),
            transaction_type=Transaction.TransactionType.Withdraw,
        )
        resp = self.client.get(
            "/api/v1/users/zarinpal/verify/",
            {"transaction_id": tx.pk, "Authority": "auth", "Status": "NOK"},
        )
        self.assertEqual(resp.status_code, 200)
        tx.refresh_from_db()
        self.assertEqual(tx.transaction_status, Transaction.TransactionStatus.CANCEL)
        self.assertEqual(Donor.objects.filter(user=self.user, fundraising=self.fundraising).count(), 0)

    @patch("Funds.services.donation.send_notification")
    @patch("Funds.services.donation.bump_version")
    @patch("Funds.signals.cache_signals.bump_version")
    @patch("Users.views.transactions_views.requests.post")
    def test_verify_is_idempotent_on_repeat_calls(
        self, provider_post, signal_bump, donation_bump, send_notif
    ):
        tx = Transaction.objects.create(
            user=self.user,
            fundraising=self.fundraising,
            amount=Decimal("200"),
            transaction_type=Transaction.TransactionType.Withdraw,
        )
        provider_post.return_value.json.return_value = {"data": {"code": 100}}

        resp1 = self.client.get(
            "/api/v1/users/zarinpal/verify/",
            {"transaction_id": tx.pk, "Authority": "auth", "Status": "OK"},
        )
        resp2 = self.client.get(
            "/api/v1/users/zarinpal/verify/",
            {"transaction_id": tx.pk, "Authority": "auth", "Status": "OK"},
        )
        self.assertEqual(resp1.status_code, 200)
        self.assertEqual(resp2.status_code, 200)
        self.assertEqual(Donor.objects.filter(user=self.user, fundraising=self.fundraising).count(), 1)
