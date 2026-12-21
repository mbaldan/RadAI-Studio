import streamlit as st


st.set_page_config(
    page_title="RadAI Studio",
    page_icon=":material/radiology:",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# APPLICATION URL
# ============================================================

BASE_URL = "https://radai-studio.streamlit.app"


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
            None,
        ),
        (
            "NME Predictor",
            "Breast MRI",
            "Non-mass enhancement classification.",
            True,
            f"{BASE_URL}/nme-predictor",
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

                    # Open tool in a separate browser tab

                    st.link_button(
                        label="Launch Tool",
                        url=target_url,
                        type="primary",
                        use_container_width=True,
                    )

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
# PAGE DEFINITIONS
# ============================================================

home_page = st.Page(
    dashboard,
    title="Dashboard",
    icon=":material/dashboard:",
    default=True,
)


nme_page = st.Page(
    "radiology_app.py",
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


# ============================================================
# RUN APPLICATION
# ============================================================

navigation.run()
