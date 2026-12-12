
import streamlit as st

st.set_page_config(
    page_title="RadAI Studio",
    page_icon=":material/radiology:",
    layout="wide",
    initial_sidebar_state="expanded"
)

def dashboard():
    st.title("RadAI Studio")
    st.caption("Radiology & Artificial Intelligence")

    st.markdown("""
    ### Radiology AI Toolbox
    A unified platform for medical imaging,
    deep learning and quantitative analysis.
    """)

    st.divider()
    st.subheader("Explore Tools")

    tools = [

        ("DICOM Converter",
         "Image Processing",
         "DICOM to NIfTI conversion.",
         False),
        
        ("NME Predictor",
         "Breast MRI",
         "Non-mass enhancement classification.",
         True),

        ("Endometrial Cancer Pathology Prediction",
         "Deep Learning",
         "Automated medical image segmentation.",
         False),

        ("Usg detection",
         "Automated Usg measurement calculations.",
         False),
        
    ]

    columns = st.columns(3)

    for i, (name, category, desc, active) in enumerate(tools):
        with columns[i % 3]:
            with st.container(border=True):
                st.caption(category.upper())
                st.subheader(name)
                st.write(desc)

                if active:
                    st.caption("Available")

                    if st.button(
                        "Launch Tool",
                        key=f"tool_{i}",
                        type="primary",
                        use_container_width=True
                    ):
                        st.switch_page(nme_page)

                else:
                    st.button(
                        "Coming Soon",
                        key=f"tool_{i}",
                        disabled=True,
                        use_container_width=True
                    )

    st.divider()
    st.caption("RadAI Studio | Research use only")


def about():
    st.title("About RadAI Studio")

    st.write("""
    RadAI Studio is a modular research platform
    for artificial intelligence and medical imaging.

    The platform integrates deep learning models,
    quantitative imaging methods and medical
    image processing tools.
    """)

    st.info(
        "Not intended for clinical diagnosis."
    )

home_page = st.Page(
    dashboard,
    title="Dashboard",
    icon=":material/dashboard:",
    default=True
)

nme_page = st.Page(
    "radiology_app.py",
    title="NME Predictor",
    icon=":material/monitor_heart:",
    url_path="nme-predictor"
)

about_page = st.Page(
    about,
    title="About",
    icon=":material/info:"
)

with st.sidebar:
    st.title("RadAI Studio")
    st.caption("Medical Imaging Research")
    st.divider()

navigation = st.navigation({
    "WORKSPACE": [home_page],
    "BREAST IMAGING": [nme_page],
    "INFORMATION": [about_page]
})

navigation.run()
