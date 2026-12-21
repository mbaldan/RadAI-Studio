import streamlit as st

st.set_page_config(
    page_title="RadAI Studio",
    page_icon=":material/radiology:",
    layout="wide",
    initial_sidebar_state="expanded",
)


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
            nme_page,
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

    for i, (name, category, desc, active, target_page) in enumerate(tools):
        with columns[i % 3]:
            with st.container(border=True):
                st.caption(category.upper())
                st.subheader(name)
                st.write(desc)

                if active and target_page is not None:
                    st.caption("Available")
                    if st.button(
                        "Launch Tool",
                        key=f"tool_{i}",
                        type="primary",
                        width="stretch",
                    ):
                        st.switch_page(target_page)
                else:
                    st.button(
                        "Coming Soon",
                        key=f"tool_{i}",
                        disabled=True,
                        width="stretch",
                    )

    st.divider()
    st.caption("RadAI Studio | Medical Imaging Tools")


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

# Register all pages (including nme_page) in st.navigation so st.switch_page works.
# Use position="hidden" if you only want custom sidebar links, or pass a dict to show them natively.
navigation = st.navigation(
    [home_page, nme_page, about_page],
    position="hidden",
)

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
