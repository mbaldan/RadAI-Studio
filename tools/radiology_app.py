from pathlib import Path
import tempfile

import torch
import torch.nn as nn
import nibabel as nib
import numpy as np
import streamlit as st
from torchvision.models.video import r3d_18
from torchvision.transforms import Normalize
from monai.transforms import Compose, Resize, NormalizeIntensity, ToTensor


# ============================================================
# MODEL FILE LOCATIONS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

REPO_DIR = next(
    (
        directory
        for directory in (BASE_DIR, *BASE_DIR.parents)
        if (directory / "streamlit_app.py").is_file()
    ),
    BASE_DIR,
)

MODEL_FILENAMES = [
    f"best_model_fold_{fold}.pth"
    for fold in range(1, 6)
]

# Optional: specify the model folder manually.
# MODEL_DIR_OVERRIDE = BASE_DIR / "models"

MODEL_DIR_OVERRIDE = None


def find_model_paths():

    if MODEL_DIR_OVERRIDE is not None:

        candidates = {
            Path(MODEL_DIR_OVERRIDE).resolve()
        }

    else:

        candidates = {
            BASE_DIR,
            BASE_DIR / "models",
            REPO_DIR,
            REPO_DIR / "models",
        }

        search_dirs = {
            BASE_DIR / "models",
            REPO_DIR / "models",
            REPO_DIR / "tools",
        }

        if BASE_DIR != REPO_DIR:

            search_dirs.add(BASE_DIR)

        for directory in search_dirs:

            if directory.is_dir():

                candidates.update(
                    path.parent.resolve()
                    for path in directory.rglob(
                        "best_model_fold_*.pth"
                    )
                    if path.is_file()
                )

    candidates = sorted(
        directory
        for directory in candidates
        if directory.is_dir()
    )

    complete_dirs = [
        directory
        for directory in candidates
        if all(
            (directory / filename).is_file()
            for filename in MODEL_FILENAMES
        )
    ]

    if len(complete_dirs) > 1:

        locations = ", ".join(
            str(path)
            for path in complete_dirs
        )

        raise RuntimeError(
            "Multiple complete checkpoint sets found: "
            f"{locations}. "
            "Set MODEL_DIR_OVERRIDE to the intended directory."
        )

    if len(complete_dirs) == 0:

        best_dir = max(
            candidates or [BASE_DIR],
            key=lambda directory: sum(
                (directory / name).is_file()
                for name in MODEL_FILENAMES
            ),
        )

        missing = [
            name
            for name in MODEL_FILENAMES
            if not (best_dir / name).is_file()
        ]

        raise FileNotFoundError(
            "No complete five-fold model set found. "
            f"Closest directory: {best_dir}. "
            f"Missing model files: {', '.join(missing)}."
        )

    model_dir = complete_dirs[0]

    return [
        model_dir / filename
        for filename in MODEL_FILENAMES
    ]


# ============================================================
# ORIGINAL NIFTI PREPROCESSING
# ============================================================

base_transforms = Compose([
    Resize((32, 128, 128)),
    NormalizeIntensity(nonzero=True),
    ToTensor(),
])


# ============================================================
# ORIGINAL 3D RESNET ARCHITECTURE
# ============================================================

class ResNet3DForClassification(nn.Module):

    def __init__(self, num_classes=2):

        super(ResNet3DForClassification, self).__init__()

        self.input_adapter = nn.Conv3d(
            1,
            3,
            kernel_size=1
        )

        self.model = r3d_18(weights=None)

        self.model.fc = nn.Linear(
            self.model.fc.in_features,
            num_classes
        )

    def forward(self, x):

        x = self.input_adapter(x)

        return self.model(x)


# ============================================================
# LOAD AND PREPROCESS NIFTI
# ============================================================

def load_and_preprocess_nii(nii_file):

    try:

        nii_data = nib.load(
            str(nii_file)
        ).get_fdata()

        nii_data = np.expand_dims(
            nii_data,
            axis=0
        )

        transformed_data = base_transforms(
            nii_data
        )

        if transformed_data.ndim == 3:

            transformed_data = transformed_data.unsqueeze(0)

        if transformed_data.shape != (1, 32, 128, 128):

            raise ValueError(
                f"Unexpected tensor shape: "
                f"{transformed_data.shape}"
            )

        return transformed_data

    except Exception as e:

        st.error(
            f"Error processing NIfTI file: {e}"
        )

        return None


# ============================================================
# ORIGINAL ENSEMBLE PREDICTION
# ============================================================

def get_ensemble_prediction(
    patient_data,
    model_paths,
    device
):

    normalize = Normalize(
        mean=[0.5],
        std=[0.5]
    )

    patient_data = normalize(patient_data)

    patient_data = patient_data.unsqueeze(0).to(
        device,
        dtype=torch.float
    )

    all_probs = []

    for model_path in model_paths:

        model = ResNet3DForClassification(
            num_classes=2
        ).to(device)

        model.load_state_dict(
            torch.load(
                model_path,
                map_location=device
            )
        )

        model.eval()

        with torch.no_grad():

            output = model(patient_data)

            probs = torch.softmax(
                output,
                dim=1
            )

            all_probs.append(
                probs.cpu().numpy()
            )

    all_probs = np.array(all_probs)

    mean_probs = np.mean(
        all_probs,
        axis=0
    )

    predicted_class = np.argmax(mean_probs)

    return mean_probs, predicted_class


# ============================================================
# STREAMLIT APPLICATION
# ============================================================

st.title(
    "Non Mass Enhancement - Breast MRI AI Tool"
)

st.write(
    "Prepared in collaboration with Serhat Akış, MD "
    "(Department of Radiology, Dokuz Eylul University) and "
    "Muhammet Baldan, MD "
    "(Department of Bioinformatics, Acıbadem University)"
)

st.write(
    "Upload a **.nii** file to classify it as "
    "**Benign** or **Malignant**."
)

st.info(
    "For research use only. "
    "Upload de-identified data only."
)


# ============================================================
# VERIFY TRAINED MODELS
# ============================================================

try:

    model_paths = find_model_paths()

except (FileNotFoundError, RuntimeError) as e:

    st.error(str(e))

    st.stop()


# ============================================================
# FILE UPLOAD
# ============================================================

uploaded_file = st.file_uploader(
    "Choose a NIfTI (.nii) file",
    type=["nii"]
)


# ============================================================
# DEVICE CONFIGURATION
# ============================================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ============================================================
# PROCESSING AND PREDICTION
# ============================================================

if uploaded_file is not None:

    with tempfile.TemporaryDirectory(
        prefix="nme_"
    ) as temp_dir:

        temp_nii_path = Path(temp_dir) / "uploaded.nii"

        with open(temp_nii_path, "wb") as f:

            f.write(
                uploaded_file.getbuffer()
            )

        st.success(
            "File uploaded successfully. Processing..."
        )

        patient_data = load_and_preprocess_nii(
            temp_nii_path
        )

        if patient_data is not None:

            try:

                mean_probs, predicted_class = (
                    get_ensemble_prediction(
                        patient_data,
                        model_paths,
                        device
                    )
                )

                st.write(
                    "### Classification Result:"
                )

                st.write(
                    f"**Predicted Class:** "
                    f"{'Malignant' if predicted_class == 1 else 'Benign'}"
                )

                st.write(
                    "**Confidence Scores:**"
                )

                st.write(
                    f"Benign: {mean_probs[0][0]:.4f}, "
                    f"Malignant: {mean_probs[0][1]:.4f}"
                )

            except Exception as e:

                st.error(
                    f"Error during ensemble prediction: {e}"
                )
