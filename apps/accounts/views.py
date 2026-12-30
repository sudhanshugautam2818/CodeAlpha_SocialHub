from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render

from apps.profiles.models import Profile

from .forms import RegistrationForm


class SocialHubLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class SocialHubLogoutView(LogoutView):
    http_method_names = ["post", "options"]


def register(request):
    if request.user.is_authenticated:
        return redirect("core:home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Profile.objects.get_or_create(user=user)
        login(request, user)
        messages.success(request, "Welcome to SocialHub. Your space is ready.")
        return redirect("core:home")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def account_redirect(request):
    return redirect("profiles:detail", username=request.user.username)
