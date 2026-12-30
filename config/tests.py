from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from django.utils.module_loading import import_string

from config.settings.storage import media_storage_config


class MediaStorageConfigurationTests(SimpleTestCase):
    def test_development_keeps_local_file_storage(self):
        self.assertEqual(
            settings.STORAGES["default"]["BACKEND"],
            "django.core.files.storage.FileSystemStorage",
        )

    def test_s3_uses_private_signed_urls_and_no_embedded_credentials(self):
        storage = media_storage_config(
            {
                "SOCIALHUB_MEDIA_STORAGE": "s3",
                "AWS_STORAGE_BUCKET_NAME": "socialhub-test-bucket",
                "AWS_S3_REGION_NAME": "us-east-1",
            }
        )
        self.assertEqual(storage["BACKEND"], "storages.backends.s3.S3Storage")
        self.assertEqual(import_string(storage["BACKEND"]).__name__, "S3Storage")
        options = storage["OPTIONS"]
        self.assertEqual(options["bucket_name"], "socialhub-test-bucket")
        self.assertIsNone(options["default_acl"])
        self.assertTrue(options["querystring_auth"])
        self.assertEqual(options["querystring_expire"], 900)
        self.assertFalse(options["file_overwrite"])
        self.assertNotIn("access_key", options)
        self.assertNotIn("secret_key", options)

    def test_s3_compatible_endpoint_requires_https_and_region(self):
        common = {
            "SOCIALHUB_MEDIA_STORAGE": "s3",
            "AWS_STORAGE_BUCKET_NAME": "socialhub-test-bucket",
        }
        with self.assertRaisesMessage(ImproperlyConfigured, "HTTPS URL"):
            media_storage_config({**common, "AWS_S3_ENDPOINT_URL": "http://storage.example"})
        with self.assertRaisesMessage(ImproperlyConfigured, "AWS_S3_REGION_NAME"):
            media_storage_config(
                {**common, "AWS_S3_ENDPOINT_URL": "https://storage.example"}
            )
        with self.assertRaisesMessage(ImproperlyConfigured, "cannot contain credentials"):
            media_storage_config(
                {
                    **common,
                    "AWS_S3_ENDPOINT_URL": "https://access:secret@storage.example",
                    "AWS_S3_REGION_NAME": "us-east-1",
                }
            )

    def test_invalid_storage_backend_and_missing_bucket_fail_closed(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "either 's3' or 'local'"):
            media_storage_config({"SOCIALHUB_MEDIA_STORAGE": "unknown"})
        with self.assertRaisesMessage(ImproperlyConfigured, "AWS_STORAGE_BUCKET_NAME"):
            media_storage_config({"SOCIALHUB_MEDIA_STORAGE": "s3"})
        with self.assertRaisesMessage(ImproperlyConfigured, "safe relative object-key prefix"):
            media_storage_config(
                {
                    "SOCIALHUB_MEDIA_STORAGE": "s3",
                    "AWS_STORAGE_BUCKET_NAME": "socialhub-test-bucket",
                    "SOCIALHUB_MEDIA_LOCATION": "../outside",
                }
            )

    def test_production_can_explicitly_select_local_storage(self):
        self.assertEqual(
            media_storage_config({"SOCIALHUB_MEDIA_STORAGE": "local"}),
            {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        )
