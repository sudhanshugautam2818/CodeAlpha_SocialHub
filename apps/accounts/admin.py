from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class SocialHubUserAdmin(UserAdmin):
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Contact", {"fields": ("email",)}),
    )
    list_display = ("username", "email", "is_staff", "is_active")
    search_fields = ("username", "email")
