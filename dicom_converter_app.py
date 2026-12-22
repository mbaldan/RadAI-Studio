import streamlit as st

st.set_page_config(
    page_title="DICOM Converter | RadAI Studio",
    page_icon=":material/radiology:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from tools.dicom_to_nifti import render_dicom_converter

render_dicom_converter()
