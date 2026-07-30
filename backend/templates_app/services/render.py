import shutil
import subprocess
import tempfile
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image

from .pptx_merge import merge_template

SOFFICE_TIMEOUT_SECONDS = 60


def find_soffice_binary():
    for candidate in ("soffice", "soffice.exe"):
        path = shutil.which(candidate)
        if path:
            return path
    # winget installs don't always land on PATH for an already-running
    # process, so fall back to the standard Windows install location.
    windows_default = Path("C:/Program Files/LibreOffice/program/soffice.exe")
    if windows_default.exists():
        return str(windows_default)
    raise RuntimeError("LibreOffice (soffice) not found. Install it and ensure it's on PATH.")


def render_binding(binding, target_size=None):
    """Merge `binding`'s template with fresh data from its data source,
    render it to an image via headless LibreOffice, and save a new
    RenderedSlide.

    Assumes single-slide templates (matches the fixed-slot template design
    -- LibreOffice's --convert-to png only exports the first slide anyway).

    On any failure this records a "failed" RenderedSlide rather than
    silently doing nothing, but never touches prior successful renders --
    PlaylistItem always resolves to the latest *successful* RenderedSlide,
    so a bad render never breaks what's currently on screens.
    """
    # Imported here (not at module load) to avoid a hard circular import
    # between models.py and this services module.
    from ..models import RenderedSlide

    next_version = binding.next_version
    slide = RenderedSlide.objects.create(binding=binding, version=next_version, status="pending")

    try:
        menu_data = binding.data_source.fetch_menu_data()

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_dir_path = Path(tmp_dir)
            merged_path = tmp_dir_path / "merged.pptx"
            merge_template(binding.template, binding.field_mapping, menu_data, str(merged_path))

            profile_dir = tmp_dir_path / "lo_profile"
            soffice = find_soffice_binary()
            subprocess.run(
                [
                    soffice,
                    "--headless",
                    "--convert-to", "png",
                    "--outdir", str(tmp_dir_path),
                    f"-env:UserInstallation=file:///{profile_dir.as_posix()}",
                    str(merged_path),
                ],
                check=True,
                timeout=SOFFICE_TIMEOUT_SECONDS,
                capture_output=True,
            )

            png_path = merged_path.with_suffix(".png")
            if not png_path.exists():
                raise RuntimeError("LibreOffice did not produce an output PNG")

            image = Image.open(png_path)
            if target_size:
                image = image.resize(target_size)
            final_path = tmp_dir_path / "final.png"
            image.save(final_path, format="PNG")

            with open(final_path, "rb") as f:
                slide.image.save(
                    f"binding_{binding.id}_v{next_version}.png", ContentFile(f.read()), save=False
                )

        slide.status = "success"
        slide.save()
    except Exception as exc:
        slide.status = "failed"
        slide.error_message = str(exc)
        slide.save()
        raise

    return slide
