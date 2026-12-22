from __future__ import annotations

import argparse
import io
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


# ============================================================
# CONFIGURATION
# ============================================================

MAX_INPUT_BYTES = 1024 * 1024**2
MAX_INPUT_FILES = 30_000
MAX_DOWNLOAD_BYTES = 512 * 1024**2
CONVERSION_TIMEOUT = 600


# ============================================================
# DICOM TO NIFTI CONVERSION
# ============================================================

def convert_dicom_folder(
    dicom_dir: str | Path,
    output_dir: str | Path,
    *,
    sidecars: bool = False,
    executable: str = "dcm2niix",
) -> list[Path]:

    source = Path(dicom_dir).expanduser().resolve()
    destination = Path(output_dir).expanduser().resolve()

    if not source.is_dir():
        raise ValueError(
            "The DICOM input directory does not exist."
        )

    if destination == source or source in destination.parents:
        raise ValueError(
            "Choose an output directory outside the input folder."
        )

    if destination.exists() and (
        not destination.is_dir()
        or any(destination.iterdir())
    ):
        raise ValueError(
            "Choose an empty output directory."
        )

    converter = shutil.which(executable)

    if converter is None:
        raise RuntimeError(
            "dcm2niix was not found on PATH. Install it first."
        )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with tempfile.TemporaryDirectory(
        prefix="nifti_",
        dir=destination.parent
    ) as tmp:

        staging = Path(tmp)

        command = [
            converter,
            "-g", "i",
            "-z", "y",
            "-b", "y" if sidecars else "n",
            "-ba", "y",
            "-c", "",
            "-f", "series_%s",
            "-w", "2",
            "-m", "2",
            "-x", "i",
            "-i", "n",
            "-d", "9",
            "-o", str(staging),
            str(source),
        ]

        try:

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
                timeout=CONVERSION_TIMEOUT,
            )

        except subprocess.TimeoutExpired as exc:

            raise RuntimeError(
                "DICOM conversion exceeded 10 minutes."
            ) from exc

        volumes = sorted(
            staging.glob("*.nii.gz")
        )

        if result.returncode != 0:

            raise RuntimeError(
                f"dcm2niix exited with code "
                f"{result.returncode}. "
                "Check the input and converter locally."
            )

        if not volumes:

            raise RuntimeError(
                "No NIfTI volumes were generated."
            )

        destination.mkdir(exist_ok=True)

        for file in sorted(staging.iterdir()):

            if file.is_file():

                shutil.move(
                    str(file),
                    str(destination / file.name)
                )

        return [
            destination / volume.name
            for volume in volumes
        ]


# ============================================================
# FILE SIZE CONTROL
# ============================================================

def _copy_limited(
    src,
    target: Path,
    remaining: int
) -> int:

    written = 0

    with target.open("wb") as out:

        while chunk := src.read(1024 * 1024):

            written += len(chunk)

            if written > remaining:

                raise ValueError(
                    "Input exceeds the 1 GiB conversion limit."
                )

            out.write(chunk)

    return written


# ============================================================
# DICOM AND ZIP PROCESSING
# ============================================================

def _stage_uploads(uploads, target: Path) -> int:

    if not uploads:

        raise ValueError(
            "Upload at least one DICOM file or a ZIP archive."
        )

    is_zip = (
        len(uploads) == 1
        and zipfile.is_zipfile(uploads[0])
    )

    count = 0
    total = 0

    if is_zip:

        uploads[0].seek(0)

        with zipfile.ZipFile(uploads[0]) as archive:

            files = [
                entry
                for entry in archive.infolist()
                if not entry.is_dir()
                and not entry.filename.startswith("__MACOSX/")
                and not Path(entry.filename).name.startswith(".")
            ]

            if len(files) > MAX_INPUT_FILES:

                raise ValueError(
                    "Too many files in the ZIP archive."
                )

            if sum(
                entry.file_size
                for entry in files
            ) > MAX_INPUT_BYTES:

                raise ValueError(
                    "ZIP exceeds the 1 GiB uncompressed limit."
                )

            for entry in files:

                count += 1

                with archive.open(entry) as src:

                    total += _copy_limited(
                        src,
                        target / f"{count:06d}.dcm",
                        MAX_INPUT_BYTES - total
                    )

    else:

        if len(uploads) > MAX_INPUT_FILES:

            raise ValueError(
                "Too many uploaded files."
            )

        for upload in uploads:

            upload.seek(0)

            if upload.name.lower().endswith(".zip"):

                raise ValueError(
                    "Upload one ZIP on its own, "
                    "or individual DICOM files."
                )

            count += 1

            total += _copy_limited(
                upload,
                target / f"{count:06d}.dcm",
                MAX_INPUT_BYTES - total
            )

    if not count:

        raise ValueError(
            "No input files found."
        )

    return count


# ============================================================
# STREAMLIT APPLICATION
# ============================================================

def render_dicom_converter(
    key: str = "dicom_converter"
) -> None:

    import streamlit as st

    st.header("DICOM to NIfTI Converter")

    st.caption(
        "Convert DICOM examinations into NIfTI volumes."
    )

    st.warning(
        "Research use only. "
        "Upload de-identified DICOM data only."
    )

    result_key = f"{key}_result"

    def clear_result():

        st.session_state.pop(
            result_key,
            None
        )

    # File upload

    uploads = st.file_uploader(
        "Upload DICOM files or one ZIP archive",
        accept_multiple_files=True,
        key=f"{key}_uploads",
        on_change=clear_result,
        help="Extensionless DICOM slices are supported."
    )

    # Optional JSON metadata

    sidecars = st.checkbox(
        "Include JSON acquisition metadata",
        value=True,
        key=f"{key}_sidecars",
        on_change=clear_result,
        help=(
            "Useful for sequence identification. "
            "Verify metadata for patient identifiers."
        )
    )

    confirmed = st.checkbox(
        "I confirm that the input has been de-identified.",
        key=f"{key}_consent",
        on_change=clear_result
    )

    # Conversion

    if st.button(
        "Convert to NIfTI",
        type="primary",
        disabled=not uploads or not confirmed,
        key=f"{key}_convert"
    ):

        clear_result()

        try:

            with st.spinner(
                "Converting DICOM series..."
            ):

                with tempfile.TemporaryDirectory(
                    prefix="dicom_convert_"
                ) as work:

                    root = Path(work)

                    source = root / "input"
                    source.mkdir()

                    _stage_uploads(
                        uploads,
                        source
                    )

                    output = root / "output"

                    nifti_files = convert_dicom_folder(
                        source,
                        output,
                        sidecars=sidecars
                    )

                    companions = [
                        path
                        for path in output.iterdir()
                        if path.is_file()
                    ]

                    total_size = sum(
                        path.stat().st_size
                        for path in companions
                    )

                    if total_size > MAX_DOWNLOAD_BYTES:

                        raise ValueError(
                            "Output exceeds the "
                            "512 MiB download limit."
                        )

                    buffer = io.BytesIO()

                    with zipfile.ZipFile(
                        buffer,
                        "w",
                        zipfile.ZIP_STORED
                    ) as archive:

                        for file in sorted(companions):

                            archive.write(
                                file,
                                arcname=file.name
                            )

                    st.session_state[result_key] = (
                        buffer.getvalue(),
                        [
                            path.name
                            for path in nifti_files
                        ]
                    )

        except (ValueError, RuntimeError) as exc:

            st.error(str(exc))

        except (OSError, zipfile.BadZipFile):

            st.error(
                "Unable to process these files. "
                "Verify the archive and available disk space."
            )

    # Results

    if result_key in st.session_state:

        data, names = st.session_state[result_key]

        st.success(
            f"Successfully generated "
            f"{len(names)} NIfTI file(s)."
        )

        st.subheader("Converted files")

        st.write(
            "\n".join(
                f"- {name}"
                for name in names
            )
        )

        st.download_button(
            label="Download NIfTI files (ZIP)",
            data=data,
            file_name="nifti_output.zip",
            mime="application/zip",
            key=f"{key}_download"
        )

        st.button(
            "Clear results",
            key=f"{key}_clear",
            on_click=clear_result
        )


# ============================================================
# COMMAND-LINE INTERFACE
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Convert DICOM series to NIfTI."
    )

    parser.add_argument(
        "dicom_dir",
        help="Directory containing one DICOM examination"
    )

    parser.add_argument(
        "output_dir",
        help="New or empty NIfTI destination directory"
    )

    parser.add_argument(
        "--sidecars",
        action="store_true",
        help="Generate JSON acquisition metadata"
    )

    parser.add_argument(
        "--executable",
        default="dcm2niix",
        help="Path to the dcm2niix executable"
    )

    args = parser.parse_args()

    try:

        files = convert_dicom_folder(
            args.dicom_dir,
            args.output_dir,
            sidecars=args.sidecars,
            executable=args.executable
        )

    except (ValueError, RuntimeError, OSError) as exc:

        parser.exit(
            1,
            f"Error: {exc}\n"
        )

    print(
        f"Successfully converted "
        f"{len(files)} NIfTI file(s):"
    )

    for file in files:

        print(file)


if __name__ == "__main__":

    main()