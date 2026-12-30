"""Authentication user model for SocialHub."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Username-based account with a required, unique email address."""

    email = models.EmailField("email address", unique=True)

    class Meta:
        ordering = ["username"]

    def __str__(self):
        return self.username
