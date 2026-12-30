"""Shared helpers for tests that write uploaded files."""

from tempfile import TemporaryDirectory

from django.test import override_settings


class IsolatedMediaTestMixin:
    """Keep upload tests out of the project's persistent media directory."""

    @classmethod
    def setUpClass(cls):
        cls._media_directory = TemporaryDirectory()
        cls._media_settings = override_settings(MEDIA_ROOT=cls._media_directory.name)
        cls._media_settings.enable()
        try:
            super().setUpClass()
        except Exception:
            cls._media_settings.disable()
            cls._media_directory.cleanup()
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._media_settings.disable()
            cls._media_directory.cleanup()
