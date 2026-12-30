from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.posts.models import Post
from apps.relationships.models import Follow


class FeedTests(TestCase):
    def setUp(self):
        self.viewer = User.objects.create_user(username="mira", email="mira@example.com", password="A-long-passphrase-294!")
        self.followed = User.objects.create_user(username="kai", email="kai@example.com", password="A-long-passphrase-294!")
        self.other = User.objects.create_user(username="nina", email="nina@example.com", password="A-long-passphrase-294!")
        Follow.objects.create(follower=self.viewer, following=self.followed)

    def test_home_landing_for_anonymous_and_feed_includes_self_and_followed_only(self):
        self.assertContains(self.client.get(reverse("core:home")), "Create your account")
        own_post = Post.objects.create(author=self.viewer, caption="My own post")
        followed_post = Post.objects.create(author=self.followed, caption="Followed post")
        Post.objects.create(author=self.other, caption="Not in my feed")
        self.client.force_login(self.viewer)
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, own_post.caption)
        self.assertContains(response, followed_post.caption)
        self.assertNotContains(response, "Not in my feed")

    def test_feed_is_newest_first_with_ten_posts_per_page(self):
        posts = [Post.objects.create(author=self.viewer, caption=f"Post {i}") for i in range(11)]
        self.client.force_login(self.viewer)
        response = self.client.get(reverse("core:home"))
        self.assertEqual(len(response.context["page_obj"].object_list), 10)
        self.assertEqual(response.context["page_obj"].object_list[0].pk, posts[-1].pk)
        second = self.client.get(reverse("core:home") + "?page=2")
        self.assertEqual(len(second.context["page_obj"].object_list), 1)

    def test_key_public_and_authenticated_routes_render(self):
        self.assertEqual(self.client.get(reverse("accounts:login")).status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts:register")).status_code, 200)
        self.assertEqual(self.client.get(reverse("core:search")).status_code, 200)
        self.client.force_login(self.viewer)
        post = Post.objects.create(author=self.viewer, caption="Route smoke test")
        urls = [
            reverse("core:home"),
            reverse("profiles:detail", args=[self.viewer.username]),
            reverse("profiles:edit"),
            reverse("posts:create"),
            reverse("posts:edit", args=[post.pk]),
            reverse("posts:detail", args=[post.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)
        admin = User.objects.create_user(
            username="admin", email="admin@example.com", password="A-long-passphrase-294!", is_staff=True
        )
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
