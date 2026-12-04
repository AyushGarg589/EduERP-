from pathlib import Path

from PIL import Image, UnidentifiedImageError

from django.core.exceptions import ValidationError

MAX_UPLOAD_SIZE = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
DOCUMENT_FIELDS = (
    "marksheet_10",
    "marksheet_12",
    "aadhaar",
    "migration_certificate",
    "certificate",
)


def validate_student_upload(upload, *, image_only=False):
    if upload is None:
        return

    if upload.size > MAX_UPLOAD_SIZE:
        raise ValidationError("Files must be 10 MB or smaller.")

    extension = Path(upload.name).suffix.lower()
    allowed_extensions = {".jpg", ".jpeg", ".png"}
    if not image_only:
        allowed_extensions.add(".pdf")
    if extension not in allowed_extensions:
        if image_only:
            raise ValidationError("Upload a JPEG or PNG image.")
        raise ValidationError("Upload a PDF, JPEG, or PNG file.")

    upload.seek(0)
    try:
        if extension == ".pdf":
            if upload.read(5) != b"%PDF-":
                raise ValidationError("The uploaded file is not a valid PDF.")
            return

        try:
            with Image.open(upload) as image:
                image_format = image.format
                width, height = image.size
                image.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise ValidationError("The uploaded image is invalid.") from None

        expected_format = "JPEG" if extension in {".jpg", ".jpeg"} else "PNG"
        if image_format != expected_format:
            raise ValidationError("The image extension does not match its content.")
        if width * height > MAX_IMAGE_PIXELS:
            raise ValidationError("The uploaded image dimensions are too large.")
    finally:
        upload.seek(0)


def validate_student_uploads(files):
    validate_student_upload(files.get("profile_photo"), image_only=True)
    for field_name in DOCUMENT_FIELDS:
        validate_student_upload(files.get(field_name))
