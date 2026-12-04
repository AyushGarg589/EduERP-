import mimetypes
from pathlib import Path

from django.conf import settings
from django.db.models import Q
from django.http import FileResponse, Http404

from apps.faculty.models import Faculty
from apps.institute_app.tenancy import get_user_institute
from apps.students.models import DocumentDetails, Student


def institute_media(request, path):
    if not request.user.is_authenticated:
        raise Http404

    institute = get_user_institute(request.user)
    is_superuser = request.user.is_superuser
    faculty_file = Faculty.objects.filter(
        user=request.user,
        status=True,
        profile_photo=path,
    ).exists()

    if institute is None and not is_superuser:
        if not faculty_file:
            raise Http404
        return _serve_media_file(
            path,
            as_attachment=Path(path).suffix.lower() not in {".jpg", ".jpeg", ".png"},
        )

    faculty_files = Faculty.objects.filter(profile_photo=path)
    student_files = Student.objects.filter(profile_photo=path)
    document_files = DocumentDetails.objects.all()
    if not is_superuser:
        faculty_files = faculty_files.filter(campus__institute=institute)
        student_files = student_files.filter(campus__institute=institute)
        document_files = document_files.filter(student__campus__institute=institute)

    faculty_file = faculty_file or faculty_files.exists()
    student_file = student_files.exists()
    document_file = document_files.filter(
        Q(marksheet_10=path)
        | Q(marksheet_12=path)
        | Q(aadhaar=path)
        | Q(migration_certificate=path)
        | Q(certificate=path)
    ).exists()

    if not (faculty_file or student_file or document_file):
        raise Http404

    return _serve_media_file(
        path,
        as_attachment=(
            not (faculty_file or student_file)
            or Path(path).suffix.lower() not in {".jpg", ".jpeg", ".png"}
        ),
    )


def _serve_media_file(path, *, as_attachment):
    media_root = Path(settings.MEDIA_ROOT).resolve()
    media_file = (media_root / path).resolve()
    try:
        media_file.relative_to(media_root)
    except ValueError:
        raise Http404 from None

    if not media_file.is_file():
        raise Http404

    content_type = (
        mimetypes.guess_type(media_file.name)[0] or "application/octet-stream"
    )
    try:
        response = FileResponse(
            media_file.open("rb"),
            as_attachment=as_attachment,
            filename=media_file.name,
            content_type=content_type,
        )
    except OSError:
        raise Http404 from None
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response
