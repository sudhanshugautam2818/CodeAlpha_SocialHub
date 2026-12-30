from django.test import TestCase
from django.urls import reverse

from .models import User


class AuthenticationTests(TestCase):
    def test_registration_requires_email_and_logs_user_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {"username": "mira", "email": "mira@example.com", "password1": "A-long-passphrase-294!", "password2": "A-long-passphrase-294!"},
        )
        self.assertRedirects(response, reverse("core:home"))
        user = User.objects.get(username="mira")
        self.assertEqual(user.email, "mira@example.com")
        self.assertTrue(user.check_password("A-long-passphrase-294!"))
        self.assertTrue(user.is_authenticated)

    def test_registration_rejects_missing_email(self):
        response = self.client.post(
            reverse("accounts:register"),
            {"username": "mira", "email": "", "password1": "A-long-passphrase-294!", "password2": "A-long-passphrase-294!"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="mira").exists())
        self.assertContains(response, "This field is required")

    def test_username_password_login_and_post_logout(self):
        user = User.objects.create_user(username="kai", email="kai@example.com", password="A-long-passphrase-294!")
        response = self.client.post(
            reverse("accounts:login"), {"username": "kai", "password": "A-long-passphrase-294!"}
        )
        self.assertRedirects(response, reverse("core:home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))

    def test_logout_rejects_get(self):
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)
