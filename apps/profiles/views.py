from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.posts.models import Post
from apps.relationships.models import Follow

from .forms import ProfileForm
from .models import Profile

User = get_user_model()


def profile_detail(request, username):
    user = get_object_or_404(User, username=username)
    profile, _ = Profile.objects.get_or_create(user=user)
    posts = Post.objects.filter(author=user).prefetch_related("images").order_by("-created_at", "-pk")
    is_following = request.user.is_authenticated and Follow.objects.filter(
        follower=request.user, following=user
    ).exists()
    return render(
        request,
        "profiles/detail.html",
        {
            "profile_user": user,
            "profile": profile,
            "posts": posts,
            "post_count": posts.count(),
            "follower_count": user.follower_relations.count(),
            "following_count": user.following_relations.count(),
            "is_following": is_following,
        },
    )


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("profiles:detail", username=request.user.username)
    return render(request, "profiles/edit.html", {"form": form})
