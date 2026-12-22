import streamlit as st
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="RadAI Studio",
    page_icon=":material/radiology:",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_URL = "https://radai-studio.streamlit.app"
BASE_DIR = Path(__file__).resolve().parent
TOOLS_DIR = BASE_DIR / "tools"


# ============================================================
# FIND NME PREDICTOR
# ============================================================

def find_nme_script():

    candidates = []

    root_file = BASE_DIR / "radiology_app.py"

    if root_file.is_file():
        candidates.append(root_file)

    if TOOLS_DIR.is_dir():
        candidates.extend(
            TOOLS_DIR.rglob("radiology_app.py")
        )

    if len(candidates) == 1:
        return candidates[0], None

    if len(candidates) > 1:
        return None, "Multiple radiology_app.py files found."

    return None, "radiology_app.py could not be found."


NME_SCRIPT, NME_ERROR = find_nme_script()


# ============================================================
# ABOUT
# ============================================================

def about():

    st.title("About RadAI Studio")

    st.write(
        """
        RadAI Studio is a modular research platform
        for artificial intelligence and medical imaging.

        The platform integrates deep learning models,
        quantitative imaging methods and medical
        image processing tools.
        """
    )

    st.info("Not intended for clinical diagnosis.")


# ============================================================
# NME ERROR PAGE
# ============================================================

def nme_unavailable():

    st.title("NME Predictor")
    st.error(NME_ERROR)


# ============================================================
# DASHBOARD
# ============================================================

def dashboard():

    # Handle tools launched from a separate browser tab

    requested_tool = st.query_params.get("tool")

    if requested_tool == "nme-predictor":

        del st.query_params["tool"]

        st.switch_page(nme_page)

    # Main dashboard

    st.title("RadAI Studio")
    st.caption("Radiology & Artificial Intelligence")

    st.markdown(
        """
        ### Radiology AI Toolbox

        A unified platform for medical imaging,
        deep learning and quantitative analysis.
        """
    )

    st.divider()
    st.subheader("Explore Tools")

    tools = [
        (
        "DICOM Converter",
        "Image Processing",
        "DICOM to NIfTI conversion.",
        True,
        "https://radai-dicom-converter.streamlit.app/",
        ),
        (
            "NME Predictor",
            "Breast MRI",
            "Non-mass enhancement classification.",
            NME_SCRIPT is not None,
            f"{BASE_URL}/?tool=nme-predictor",
        ),
        (
            "Endometrial Cancer Pathology Prediction",
            "Deep Learning",
            "Automated medical image segmentation.",
            False,
            None,
        ),
        (
            "Usg detection",
            "Ultrasound Imaging",
            "Automated Usg measurement calculations.",
            False,
            None,
        ),
    ]

    columns = st.columns(3)

    for i, (name, category, desc, active, target_url) in enumerate(tools):

        with columns[i % 3]:

            with st.container(border=True):

                st.caption(category.upper())
                st.subheader(name)
                st.write(desc)

                if active and target_url is not None:

                    st.caption("Available")

                    st.link_button(
                        label="Launch Tool",
                        url=target_url,
                        type="primary",
                        use_container_width=True,
                    )

                elif name == "NME Predictor" and NME_ERROR:

                    st.caption("Configuration Error")
                    st.error(NME_ERROR)

                else:

                    st.button(
                        "Coming Soon",
                        key=f"tool_{i}",
                        disabled=True,
                        use_container_width=True,
                    )

    st.divider()
    st.caption("RadAI Studio | Medical Imaging Tools")


# ============================================================
# PAGE REGISTRATION
# ============================================================

home_page = st.Page(
    dashboard,
    title="Dashboard",
    icon=":material/dashboard:",
    default=True,
)


if NME_SCRIPT is not None:

    nme_page = st.Page(
        str(NME_SCRIPT),
        title="NME Predictor",
        icon=":material/monitor_heart:",
        url_path="nme-predictor",
    )

else:

    nme_page = st.Page(
        nme_unavailable,
        title="NME Predictor",
        icon=":material/monitor_heart:",
        url_path="nme-predictor",
    )


about_page = st.Page(
    about,
    title="About",
    icon=":material/info:",
)


# ============================================================
# NAVIGATION
# ============================================================

navigation = st.navigation(
    [
        home_page,
        nme_page,
        about_page,
    ],
    position="hidden",
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("RadAI Studio")
    st.caption("Medical Imaging Tools")

    st.divider()
    st.caption("WORKSPACE")

    st.page_link(home_page)
    st.page_link(nme_page)

    st.divider()
    st.caption("INFORMATION")

    st.page_link(about_page)


navigation.run()
