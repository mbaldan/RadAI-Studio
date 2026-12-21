import streamlit as st
from pathlib import Path
import importlib.util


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
# FIND TOOL SCRIPT
# ============================================================

def find_tool_script(filename):

    candidates = []

    root_file = BASE_DIR / filename

    if root_file.is_file():
        candidates.append(root_file)

    if TOOLS_DIR.is_dir():

        candidates.extend(
            path
            for path in TOOLS_DIR.rglob(filename)
            if path.is_file()
        )

    if len(candidates) == 1:
        return candidates[0]

    return None


NME_SCRIPT = find_tool_script(
    "radiology_app.py"
)


# ============================================================
# RUN TOOL DIRECTLY
# ============================================================

def run_tool(script_path):

    if script_path is None:

        st.error("Tool script could not be found.")

        return

    spec = importlib.util.spec_from_file_location(
        "radai_nme_tool",
        str(script_path)
    )

    if spec is None or spec.loader is None:

        st.error("Unable to load tool.")

        return

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)


# ============================================================
# ABOUT PAGE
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
# DASHBOARD
# ============================================================

def dashboard():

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
            False,
            None
        ),
        (
            "NME Predictor",
            "Breast MRI",
            "Non-mass enhancement classification.",
            NME_SCRIPT is not None,
            f"{BASE_URL}/?tool=nme-predictor"
        ),
        (
            "Endometrial Cancer Pathology Prediction",
            "Deep Learning",
            "Automated medical image segmentation.",
            False,
            None
        ),
        (
            "Usg detection",
            "Ultrasound Imaging",
            "Automated Usg measurement calculations.",
            False,
            None
        ),
    ]

    columns = st.columns(3)

    for i, (name, category, desc, active, url) in enumerate(tools):

        with columns[i % 3]:

            with st.container(border=True):

                st.caption(category.upper())

                st.subheader(name)

                st.write(desc)

                if active and url is not None:

                    st.caption("Available")

                    st.link_button(
                        label="Launch Tool",
                        url=url,
                        type="primary",
                        use_container_width=True
                    )

                else:

                    st.button(
                        "Coming Soon",
                        key=f"tool_{i}",
                        disabled=True,
                        use_container_width=True
                    )

    st.divider()

    st.caption(
        "RadAI Studio | Medical Imaging Tools"
    )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("RadAI Studio")

    st.caption("Medical Imaging Tools")

    st.divider()

    st.caption("WORKSPACE")

    if st.button(
        "Dashboard",
        use_container_width=True
    ):

        st.query_params.clear()

        st.rerun()

    st.link_button(
        "NME Predictor",
        url=f"{BASE_URL}/?tool=nme-predictor",
        use_container_width=True
    )

    st.divider()

    st.caption("INFORMATION")

    if st.button(
        "About",
        use_container_width=True
    ):

        st.query_params.clear()

        st.query_params["page"] = "about"

        st.rerun()


# ============================================================
# MAIN APPLICATION ROUTER
# ============================================================

selected_tool = st.query_params.get(
    "tool",
    ""
)

selected_page = st.query_params.get(
    "page",
    ""
)


if selected_tool == "nme-predictor":

    run_tool(NME_SCRIPT)

elif selected_page == "about":

    about()

else:

    dashboard()
