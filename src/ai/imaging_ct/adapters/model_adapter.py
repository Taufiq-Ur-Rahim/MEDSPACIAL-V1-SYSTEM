from abc import ABC, abstractmethod


class CTModelAdapter(ABC):
    """
    Interface for CT segmentation model adapters.

    This keeps the CT pipeline independent of a particular
    segmentation framework.
    """

    @abstractmethod
    def segment(self, input_volume, output_directory, **kwargs):
        raise NotImplementedError