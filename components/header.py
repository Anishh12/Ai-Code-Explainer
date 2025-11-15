import streamlit as st
from config import DARK_THEME

def render_header():
    st.markdown("<h1>💡AI Code Explainer</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: " + DARK_THEME['label_color'] + ";'>Unlock the Secrets of Your Code </p>", unsafe_allow_html=True)