"""Environment-driven media storage configuration for production."""

from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured


def media_storage_config(environ):
    """Return the default Django storage setting for local or S3-compatible media.

    S3 credentials are intentionally not read here. django-storages delegates
    credential resolution to boto3's standard credential provider chain, which
    supports workload roles and environment variables without putting secrets
    in Django settings.
    """
    backend = environ.get("SOCIALHUB_MEDIA_STORAGE", "s3").strip().lower()
    if backend == "local":
        return {"BACKEND": "django.core.files.storage.FileSystemStorage"}
    if backend != "s3":
        raise ImproperlyConfigured(
            "SOCIALHUB_MEDIA_STORAGE must be either 's3' or 'local'."
        )

    bucket_name = environ.get("AWS_STORAGE_BUCKET_NAME", "").strip()
    if not bucket_name:
        raise ImproperlyConfigured(
            "AWS_STORAGE_BUCKET_NAME must be set when SOCIALHUB_MEDIA_STORAGE=s3."
        )

    endpoint_url = environ.get("AWS_S3_ENDPOINT_URL", "").strip() or None
    region_name = environ.get("AWS_S3_REGION_NAME", "").strip() or None
    addressing_style = environ.get("AWS_S3_ADDRESSING_STYLE", "").strip().lower() or None

    if endpoint_url:
        parsed_endpoint = urlsplit(endpoint_url)
        if parsed_endpoint.scheme != "https" or not parsed_endpoint.hostname:
            raise ImproperlyConfigured(
                "AWS_S3_ENDPOINT_URL must be an HTTPS URL with a hostname."
            )
        if parsed_endpoint.username or parsed_endpoint.password:
            raise ImproperlyConfigured(
                "AWS_S3_ENDPOINT_URL cannot contain credentials; use the AWS credential chain."
            )
        if parsed_endpoint.query or parsed_endpoint.fragment:
            raise ImproperlyConfigured(
                "AWS_S3_ENDPOINT_URL cannot contain a query string or fragment."
            )
        if not region_name:
            raise ImproperlyConfigured(
                "AWS_S3_REGION_NAME must be set when using an S3-compatible endpoint."
            )

    if addressing_style and addressing_style not in {"path", "virtual"}:
        raise ImproperlyConfigured(
            "AWS_S3_ADDRESSING_STYLE must be either 'path' or 'virtual'."
        )

    location = environ.get("SOCIALHUB_MEDIA_LOCATION", "socialhub-media").strip("/")
    if "\\" in location or any(part in {".", ".."} for part in location.split("/")):
        raise ImproperlyConfigured(
            "SOCIALHUB_MEDIA_LOCATION must be a safe relative object-key prefix."
        )

    options = {
        "bucket_name": bucket_name,
        "location": location,
        "default_acl": None,
        "file_overwrite": False,
        "querystring_auth": True,
        "querystring_expire": 900,
        "signature_version": "s3v4",
        "object_parameters": {"CacheControl": "private, max-age=900"},
    }
    if region_name:
        options["region_name"] = region_name
    if endpoint_url:
        options["endpoint_url"] = endpoint_url
    if addressing_style:
        options["addressing_style"] = addressing_style

    return {"BACKEND": "storages.backends.s3.S3Storage", "OPTIONS": options}
