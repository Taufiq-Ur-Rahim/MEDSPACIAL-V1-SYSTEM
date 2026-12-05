from pathlib import Path

import numpy as np
import SimpleITK as sitk
import trimesh
from skimage.measure import marching_cubes

from src.ai.imaging_ct.exceptions import ReconstructionError


def create_surface_mesh(mask_path, output_path):
    """
    Generate a surface mesh from one binary segmentation mask.

    marching_cubes returns coordinates in z,y,x array order.
    Vertices are transformed into the DICOM physical coordinate
    system using the mask's origin, spacing, and direction.
    """
    mask_path = Path(mask_path)
    output_path = Path(output_path)

    try:
        image = sitk.ReadImage(str(mask_path))
        array = sitk.GetArrayFromImage(image) > 0

        if array.ndim != 3 or not np.any(array):
            return None

        if not np.any(array == 0):
            raise ReconstructionError(
                "A full-volume mask cannot be converted into a closed surface."
            )

        spacing_x, spacing_y, spacing_z = image.GetSpacing()

        vertices_zyx, faces, normals, _ = marching_cubes(
            array.astype(np.uint8),
            level=0.5,
            spacing=(spacing_z, spacing_y, spacing_x),
        )

        # Convert z,y,x to x,y,z physical offsets.
        vertices_xyz = vertices_zyx[:, [2, 1, 0]]

        direction = np.asarray(
            image.GetDirection(),
            dtype=np.float64,
        ).reshape(3, 3)

        origin = np.asarray(
            image.GetOrigin(),
            dtype=np.float64,
        )

        vertices_lps = (
            vertices_xyz @ direction.T
        ) + origin

        mesh = trimesh.Trimesh(
            vertices=vertices_lps,
            faces=faces,
            process=False,
        )

        if mesh.is_empty:
            raise ReconstructionError("Generated mesh is empty.")

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        mesh.export(str(output_path))

        return {
            "path": output_path,
            "vertex_count": int(len(mesh.vertices)),
            "face_count": int(len(mesh.faces)),
            "coordinate_system": "DICOM_LPS",
            "unit": "mm",
        }

    except ReconstructionError:
        raise

    except Exception as exc:
        raise ReconstructionError(
            f"Could not generate a surface mesh: {exc}"
        ) from exc