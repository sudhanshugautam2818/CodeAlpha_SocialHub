from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from apps.accounts.models import User
from apps.testing import IsolatedMediaTestMixin

from .models import Profile


def png_upload(name="portrait.png", color="green"):
    output = BytesIO()
    Image.new("RGB", (32, 32), color=color).save(output, format="PNG")
    return SimpleUploadedFile(name, output.getvalue(), content_type="image/png")


class ProfileTests(IsolatedMediaTestMixin, TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="mira", email="mira@example.com", password="A-long-passphrase-294!")

    def test_profile_page_is_public_and_creates_profile(self):
        response = self.client.get(reverse("profiles:detail", args=[self.user.username]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=self.user).exists())
        self.assertContains(response, "@mira")

    def test_profile_edit_requires_login_and_updates_bio_photo(self):
        url = reverse("profiles:edit")
        self.assertRedirects(self.client.get(url), f"{reverse('accounts:login')}?next={url}")
        self.client.force_login(self.user)
        response = self.client.post(url, {"bio": "Finding the small joys.", "photo": png_upload()})
        self.assertRedirects(response, reverse("profiles:detail", args=[self.user.username]))
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.bio, "Finding the small joys.")
        self.assertTrue(profile.photo.name.endswith(".png"))
