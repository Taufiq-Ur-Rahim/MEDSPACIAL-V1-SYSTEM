class CTImagingError(Exception):
    """Base exception for CT imaging operations."""


class DICOMSeriesError(CTImagingError):
    """The DICOM series is invalid or cannot be reconstructed."""


class CTGeometryError(CTImagingError):
    """The CT series has invalid or inconsistent spatial geometry."""


class HUConversionError(CTImagingError):
    """CT pixel values could not be converted to Hounsfield Units."""


class SegmentationError(CTImagingError):
    """AI segmentation failed."""


class ReconstructionError(CTImagingError):
    """Volume or surface reconstruction failed."""