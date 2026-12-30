from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Exists, OuterRef
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm
from .models import Comment, Like, Post, PostImage


def safe_next(request):
    target = request.POST.get("next", "")
    if target and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return target
    return "core:home"


@login_required
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        images = form.cleaned_data["images"]
        if len(images) > 5:
            form.add_error("images", "Choose no more than 5 images for one post.")
        else:
            with transaction.atomic():
                post = form.save(commit=False)
                post.author = request.user
                post.save()
                for index, image in enumerate(images):
                    PostImage.objects.create(post=post, image=image, position=index)
            messages.success(request, "Your post is live.")
            return redirect("core:home")
    return render(request, "posts/form.html", {"form": form, "heading": "Create a post"})


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST" and form.is_valid():
        new_images = form.cleaned_data["images"]
        if post.images.count() + len(new_images) > 5:
            form.add_error("images", "A post can have no more than 5 images total. Remove an image first.")
        else:
            with transaction.atomic():
                form.save()
                for image in new_images:
                    PostImage.objects.create(post=post, image=image, position=post.images.count())
            messages.success(request, "Your post has been updated.")
            return redirect("profiles:detail", username=request.user.username)
    return render(request, "posts/form.html", {"form": form, "post": post, "heading": "Edit post"})


@login_required
@require_POST
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    for post_image in post.images.all():
        post_image.image.delete(save=False)
    post.delete()
    return redirect("profiles:detail", username=request.user.username)


@login_required
@require_POST
def post_image_delete(request, pk):
    post_image = get_object_or_404(PostImage.objects.select_related("post"), pk=pk, post__author=request.user)
    post_pk = post_image.post_id
    post_image.image.delete(save=False)
    post_image.delete()
    return redirect("posts:edit", pk=post_pk)


def post_detail(request, pk):
    liked = (
        Like.objects.filter(user=request.user, post=OuterRef("pk"))
        if request.user.is_authenticated
        else Like.objects.none()
    )
    post = get_object_or_404(
        Post.objects.select_related("author")
        .prefetch_related("images", "comments__author", "author__profile")
        .annotate(like_count=Count("likes", distinct=True), viewer_liked=Exists(liked)),
        pk=pk,
    )
    return render(request, "posts/detail.html", {"post": post})


@login_required
@require_POST
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
    return redirect(safe_next(request))


@login_required
@require_POST
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
    else:
        messages.error(request, "Please enter a comment before posting.")
    return redirect(safe_next(request))


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment.objects.select_related("post"), pk=pk)
    if comment.author_id != request.user.pk and comment.post.author_id != request.user.pk:
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied
    target = safe_next(request)
    comment.delete()
    return redirect(target)
