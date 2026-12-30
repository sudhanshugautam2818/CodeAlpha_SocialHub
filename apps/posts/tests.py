from io import BytesIO
from types import SimpleNamespace

from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.test import Client
from django.urls import reverse
from PIL import Image

from apps.accounts.models import User
from apps.relationships.models import Follow
from apps.testing import IsolatedMediaTestMixin

from .forms import PostForm
from .models import Comment, Like, Post, PostImage, validate_post_image_size


def png_upload(name="post.png", color="orange"):
    output = BytesIO()
    Image.new("RGB", (40, 32), color=color).save(output, format="PNG")
    return SimpleUploadedFile(name, output.getvalue(), content_type="image/png")


class PostFeatureTests(IsolatedMediaTestMixin, TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="mira", email="mira@example.com", password="A-long-passphrase-294!")
        self.other = User.objects.create_user(username="kai", email="kai@example.com", password="A-long-passphrase-294!")
        self.post = Post.objects.create(author=self.owner, caption="First little moment")

    def test_post_create_uploads_images_and_rejects_non_image(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("posts:create"),
            {"caption": "New post", "images": [png_upload("one.png"), png_upload("two.png", "blue")]},
        )
        self.assertRedirects(response, reverse("core:home"))
        created = Post.objects.get(caption="New post")
        self.assertEqual(created.images.count(), 2)
        self.assertTrue(default_storage.exists(created.images.first().image.name))
        response = self.client.post(
            reverse("posts:create"),
            {"caption": "Bad upload", "images": SimpleUploadedFile("bad.txt", b"not an image", content_type="text/plain")},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Post.objects.filter(caption="Bad upload").exists())

    def test_upload_field_enforces_five_images_and_five_megabytes(self):
        files = [png_upload(f"{i}.png") for i in range(6)]
        form = PostForm(data={"caption": "Too many"}, files={"images": files})
        self.assertFalse(form.is_valid())
        self.assertIn("no more than 5 images", str(form.errors))
        with self.assertRaises(ValidationError):
            validate_post_image_size(SimpleNamespace(size=5 * 1024 * 1024 + 1))
        validate_post_image_size(SimpleNamespace(size=5 * 1024 * 1024))

    def test_create_rejects_more_than_five_images(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("posts:create"),
            {"caption": "Too many", "images": [png_upload(f"{i}.png") for i in range(6)]},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Post.objects.filter(caption="Too many").exists())

    def test_edit_and_delete_are_owner_only(self):
        edit_url = reverse("posts:edit", args=[self.post.pk])
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(edit_url).status_code, 404)
        self.assertEqual(self.client.post(reverse("posts:delete", args=[self.post.pk])).status_code, 404)
        self.client.force_login(self.owner)
        response = self.client.post(edit_url, {"caption": "Updated"})
        self.assertRedirects(response, reverse("profiles:detail", args=[self.owner.username]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.caption, "Updated")
        response = self.client.post(reverse("posts:delete", args=[self.post.pk]))
        self.assertRedirects(response, reverse("profiles:detail", args=[self.owner.username]))
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())

    def test_like_toggle_and_database_duplicate_constraint(self):
        self.client.force_login(self.other)
        url = reverse("posts:like", args=[self.post.pk])
        self.client.post(url)
        self.client.post(url)
        self.assertFalse(Like.objects.filter(user=self.other, post=self.post).exists())
        Like.objects.create(user=self.other, post=self.post)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Like.objects.create(user=self.other, post=self.post)

    def test_comment_add_and_delete_permissions(self):
        self.client.force_login(self.other)
        self.client.post(reverse("posts:comment_add", args=[self.post.pk]), {"body": "Lovely"})
        comment = Comment.objects.get(post=self.post)
        self.client.force_login(User.objects.create_user(username="nina", email="nina@example.com", password="A-long-passphrase-294!"))
        self.assertEqual(self.client.post(reverse("posts:comment_delete", args=[comment.pk])).status_code, 403)
        self.client.force_login(self.owner)
        self.assertRedirects(
            self.client.post(reverse("posts:comment_delete", args=[comment.pk])), reverse("core:home")
        )
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())

    def test_like_comment_and_follow_actions_are_post_only_and_csrf_protected(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.other)
        response = csrf_client.post(reverse("posts:like", args=[self.post.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            csrf_client.post(reverse("relationships:toggle", args=[self.owner.username])).status_code,
            403,
        )
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("posts:like", args=[self.post.pk])).status_code, 405)
