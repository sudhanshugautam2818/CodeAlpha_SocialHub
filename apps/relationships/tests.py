from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User

from .models import Follow


class RelationshipTests(TestCase):
    def setUp(self):
        self.mira = User.objects.create_user(username="mira", email="mira@example.com", password="A-long-passphrase-294!")
        self.kai = User.objects.create_user(username="kai", email="kai@example.com", password="A-long-passphrase-294!")

    def test_follow_toggle_and_self_follow_prevention(self):
        self.client.force_login(self.mira)
        url = reverse("relationships:toggle", args=[self.kai.username])
        self.assertRedirects(self.client.post(url), reverse("profiles:detail", args=[self.kai.username]))
        self.assertTrue(Follow.objects.filter(follower=self.mira, following=self.kai).exists())
        self.client.post(url)
        self.assertFalse(Follow.objects.filter(follower=self.mira, following=self.kai).exists())
        self.client.post(reverse("relationships:toggle", args=[self.mira.username]))
        self.assertFalse(Follow.objects.filter(follower=self.mira, following=self.mira).exists())

    def test_database_prevents_duplicate_follow(self):
        Follow.objects.create(follower=self.mira, following=self.kai)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Follow.objects.create(follower=self.mira, following=self.kai)

    def test_username_search(self):
        response = self.client.get(reverse("core:search"), {"q": "mi"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "@mira")
        self.assertNotContains(response, "@kai")

    def test_follow_requires_login_and_post(self):
        url = reverse("relationships:toggle", args=[self.kai.username])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.mira)
        self.assertEqual(self.client.get(url).status_code, 405)
