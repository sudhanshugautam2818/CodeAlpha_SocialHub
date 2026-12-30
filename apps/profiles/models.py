from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


def validate_profile_photo_size(image):
    if image.size > 5 * 1024 * 1024:
        raise ValidationError("Profile photos must be 5 MB or smaller.")


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.CharField(max_length=500, blank=True)
    photo = models.ImageField(
        upload_to="profiles/%Y/%m/",
        blank=True,
        validators=[validate_profile_photo_size],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile for {self.user.username}"
