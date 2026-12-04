import hashlib
import uuid

import pydicom

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum

from src.services.studies.models import Study

from .models import ImagingInstance, ImagingSeries


DICOM_MODALITY_MAP = {
    "CT": "ct",
    "MR": "mri",
    "CR": "xray",
    "DX": "xray",
    "DR": "xray",
    "RF": "xray",
    "US": "ultrasound",
    "PT": "pet",
    "MG": "mammography",
}


def _value(dataset, key, default=None):
    value = getattr(dataset, key, default)

    if value is None:
        return default

    return value


def _float_list(value):
    if value is None:
        return None

    try:
        return [float(item) for item in value]
    except (TypeError, ValueError):
        return None


def _float_value(value):
    if value is None:
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _int_value(value):
    if value is None:
        return None

    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _checksum(uploaded_file):
    digest = hashlib.sha256()

    uploaded_file.seek(0)

    for chunk in uploaded_file.chunks():
        digest.update(chunk)

    uploaded_file.seek(0)

    return digest.hexdigest()


def _read_dicom(uploaded_file):
    """
    Read only the DICOM header.
    Pixel data is not decoded during ingestion.
    """
    try:
        uploaded_file.seek(0)

        dataset = pydicom.dcmread(
            uploaded_file,
            stop_before_pixels=True,
            force=False,
        )

        uploaded_file.seek(0)

    except Exception as exc:
        raise ValidationError(
            f"One uploaded file is not a valid readable DICOM file: {exc}"
        )

    required = [
        "StudyInstanceUID",
        "SeriesInstanceUID",
        "SOPInstanceUID",
        "Modality",
    ]

    missing = [
        field
        for field in required
        if not getattr(dataset, field, None)
    ]

    if missing:
        raise ValidationError(
            "DICOM file is missing required fields: "
            + ", ".join(missing)
        )

    return dataset


def _extract_metadata(dataset):
    """
    Store only technical metadata needed by the Imaging module.
    Direct patient identifiers are intentionally excluded.
    """
    return {
        "modality": str(_value(dataset, "Modality", "")),
        "manufacturer": str(_value(dataset, "Manufacturer", "")),
        "manufacturer_model_name": str(
            _value(dataset, "ManufacturerModelName", "")
        ),
        "software_versions": str(
            _value(dataset, "SoftwareVersions", "")
        ),
        "photometric_interpretation": str(
            _value(dataset, "PhotometricInterpretation", "")
        ),
        "bits_allocated": _int_value(
            _value(dataset, "BitsAllocated")
        ),
        "bits_stored": _int_value(
            _value(dataset, "BitsStored")
        ),
        "pixel_representation": _int_value(
            _value(dataset, "PixelRepresentation")
        ),
        "samples_per_pixel": _int_value(
            _value(dataset, "SamplesPerPixel")
        ),
        "rescale_intercept": _float_value(
            _value(dataset, "RescaleIntercept")
        ),
        "rescale_slope": _float_value(
            _value(dataset, "RescaleSlope")
        ),
        "window_center": _float_list(
            _value(dataset, "WindowCenter")
            if isinstance(_value(dataset, "WindowCenter"), (list, tuple))
            else (
                [_value(dataset, "WindowCenter")]
                if _value(dataset, "WindowCenter") is not None
                else None
            )
        ),
        "window_width": _float_list(
            _value(dataset, "WindowWidth")
            if isinstance(_value(dataset, "WindowWidth"), (list, tuple))
            else (
                [_value(dataset, "WindowWidth")]
                if _value(dataset, "WindowWidth") is not None
                else None
            )
        ),
    }


def _validate_modality(study, dicom_modality):
    mapped = DICOM_MODALITY_MAP.get(dicom_modality.upper())

    if mapped is None:
        raise ValidationError(
            f"Unsupported DICOM modality: {dicom_modality}"
        )

    if study.modality != mapped and study.modality != Study.Modality.OTHER:
        raise ValidationError(
            f"This Study is registered as {study.get_modality_display()}, "
            f"but the uploaded DICOM files contain {dicom_modality}."
        )


@transaction.atomic
def import_dicom_series(*, study, uploaded_files, actor):
    """
    Import one DICOM series into an existing clinical Study.

    The caller must provide files belonging to the same DICOM Series.
    Original source files are retained.
    """

    if not study.pk:
        raise ValidationError("Save the Study before uploading DICOM files.")

    study = Study.objects.select_for_update().select_related(
        "organization"
    ).get(pk=study.pk)

    if study.status == Study.Status.CANCELLED:
        raise ValidationError("Cannot upload imaging to a cancelled Study.")

    files = [
        uploaded_file
        for uploaded_file in uploaded_files
        if uploaded_file
    ]

    if not files:
        raise ValidationError("Select at least one DICOM file.")

    if len(files) > 2000:
        raise ValidationError(
            "A single series upload cannot contain more than 2,000 files."
        )

    parsed = []

    for uploaded_file in files:
        dataset = _read_dicom(uploaded_file)

        _validate_modality(
            study,
            str(dataset.Modality),
        )

        parsed.append({
            "file": uploaded_file,
            "dataset": dataset,
            "checksum": _checksum(uploaded_file),
        })

    first = parsed[0]["dataset"]

    study_uid = str(first.StudyInstanceUID)
    series_uid = str(first.SeriesInstanceUID)
    modality = str(first.Modality).upper()

    # All uploaded files must belong to the same series and DICOM Study.
    for item in parsed:
        dataset = item["dataset"]

        if str(dataset.StudyInstanceUID) != study_uid:
            raise ValidationError(
                "The uploaded files contain more than one DICOM Study."
            )

        if str(dataset.SeriesInstanceUID) != series_uid:
            raise ValidationError(
                "The uploaded files contain more than one DICOM Series. "
                "Upload each series separately."
            )

        if str(dataset.Modality).upper() != modality:
            raise ValidationError(
                "The uploaded files contain inconsistent modalities."
            )

    organization = study.organization

    if ImagingSeries.objects.filter(
        organization=organization,
        series_instance_uid=series_uid,
    ).exists():
        raise ValidationError(
            "This DICOM Series has already been imported."
        )

    sop_uids = [
        str(item["dataset"].SOPInstanceUID)
        for item in parsed
    ]

    if len(sop_uids) != len(set(sop_uids)):
        raise ValidationError(
            "The upload contains duplicate SOP Instance UIDs."
        )

    existing_uids = ImagingInstance.objects.filter(
        organization=organization,
        sop_instance_uid__in=sop_uids,
    ).values_list("sop_instance_uid", flat=True)

    if existing_uids:
        raise ValidationError(
            "One or more DICOM instances already exist in this organization."
        )

    series = ImagingSeries(
        organization=organization,
        study=study,
        study_instance_uid=study_uid,
        series_instance_uid=series_uid,
        modality=modality,
        series_number=_int_value(_value(first, "SeriesNumber")),
        series_description=str(
            _value(first, "SeriesDescription", "")
        )[:255],
        rows=_int_value(_value(first, "Rows")),
        columns=_int_value(_value(first, "Columns")),
        pixel_spacing=_float_list(_value(first, "PixelSpacing")),
        image_orientation_patient=_float_list(
            _value(first, "ImageOrientationPatient")
        ),
        image_position_patient=_float_list(
            _value(first, "ImagePositionPatient")
        ),
        slice_thickness=_float_value(
            _value(first, "SliceThickness")
        ),
        spacing_between_slices=_float_value(
            _value(first, "SpacingBetweenSlices")
        ),
        frame_of_reference_uid=str(
            _value(first, "FrameOfReferenceUID", "")
        ),
        import_status=ImagingSeries.ImportStatus.VALIDATING,
        uploaded_by=actor,
    )

    series.full_clean()
    series.save()

    stored_paths = []

    try:
        for item in parsed:
            uploaded_file = item["file"]
            dataset = item["dataset"]

            instance = ImagingInstance(
                organization=organization,
                series=series,
                sop_instance_uid=str(dataset.SOPInstanceUID),
                sop_class_uid=str(
                    _value(dataset, "SOPClassUID", "")
                ),
                instance_number=_int_value(
                    _value(dataset, "InstanceNumber")
                ),
                transfer_syntax_uid=str(
                    getattr(
                        getattr(dataset, "file_meta", None),
                        "TransferSyntaxUID",
                        "",
                    )
                ),
                checksum_sha256=item["checksum"],
                file_size_bytes=uploaded_file.size,
                rows=_int_value(_value(dataset, "Rows")),
                columns=_int_value(_value(dataset, "Columns")),
                pixel_spacing=_float_list(
                    _value(dataset, "PixelSpacing")
                ),
                image_orientation_patient=_float_list(
                    _value(dataset, "ImageOrientationPatient")
                ),
                image_position_patient=_float_list(
                    _value(dataset, "ImagePositionPatient")
                ),
                slice_thickness=_float_value(
                    _value(dataset, "SliceThickness")
                ),
                image_type=[
                    str(value)
                    for value in _value(dataset, "ImageType", [])
                ],
                metadata=_extract_metadata(dataset),
            )

            filename = f"{uuid.uuid4().hex}.dcm"

            uploaded_file.seek(0)

            instance.file.save(
                filename,
                uploaded_file,
                save=False,
            )

            stored_paths.append(instance.file.name)

            instance.full_clean()
            instance.save()

        total_size = ImagingInstance.objects.filter(
            series=series
        ).aggregate(total=Sum("file_size_bytes"))["total"] or 0

        series.instance_count = len(parsed)
        series.total_size_bytes = total_size
        series.import_status = ImagingSeries.ImportStatus.READY
        series.import_error = ""

        series.save(
            update_fields=[
                "instance_count",
                "total_size_bytes",
                "import_status",
                "import_error",
                "updated_at",
            ]
        )

    except Exception:
        storage = series.instances.model._meta.get_field("file").storage

        for path in stored_paths:
            if storage.exists(path):
                storage.delete(path)

        raise

    return series