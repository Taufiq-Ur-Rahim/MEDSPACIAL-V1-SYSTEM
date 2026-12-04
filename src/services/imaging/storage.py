from django.conf import settings
from django.core.files.storage import FileSystemStorage


def get_imaging_storage():
    """
    Original DICOM files must not be stored under public MEDIA_ROOT.
    They are served only through authenticated Imaging views.
    """
    location = getattr(
        settings,
        "PRIVATE_IMAGING_ROOT",
        settings.BASE_DIR / "private_imaging",
    )

    return FileSystemStorage(location=location)