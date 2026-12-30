from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Count, Exists, OuterRef, Q
from django.shortcuts import render

from apps.posts.forms import CommentForm
from apps.posts.models import Like, Post
from apps.relationships.models import Follow

User = get_user_model()


def home(request):
    if not request.user.is_authenticated:
        return render(request, "core/home.html")

    followed = Follow.objects.filter(follower=request.user, following=OuterRef("author"))
    liked = Like.objects.filter(user=request.user, post=OuterRef("pk"))
    posts = (
        Post.objects.filter(Q(author=request.user) | Q(author__follower_relations__follower=request.user))
        .select_related("author")
        .prefetch_related("images", "comments__author", "author__profile")
        .annotate(
            like_count=Count("likes", distinct=True),
            comment_count=Count("comments", distinct=True),
            viewer_liked=Exists(liked),
            viewer_follows_author=Exists(followed),
        )
        .distinct()
        .order_by("-created_at", "-pk")
    )
    page_obj = Paginator(posts, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "core/feed.html",
        {"page_obj": page_obj, "comment_form": CommentForm()},
    )


def search_users(request):
    query = request.GET.get("q", "").strip()[:150]
    users = User.objects.filter(username__icontains=query).order_by("username")[:50] if query else []
    followed_ids = set()
    if request.user.is_authenticated:
        followed_ids = set(
            Follow.objects.filter(follower=request.user, following__in=users)
            .values_list("following_id", flat=True)
        )
    return render(
        request,
        "core/search.html",
        {"query": query, "users": users, "followed_ids": followed_ids},
    )
