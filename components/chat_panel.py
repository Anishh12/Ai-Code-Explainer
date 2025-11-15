import streamlit as st
from ai_processor import AIProcessor

def render_chat_panel():
    if st.session_state.last_explanation:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("💬 Ask a Follow-up Question")
        follow_up = st.text_input("What do you want to know more about?", "", key="follow_up")
        if st.button("Ask Question", use_container_width=True):
            if follow_up.strip():
                ai_processor = AIProcessor()
                response = ai_processor.follow_up_question(st.session_state.last_explanation, follow_up)
                st.markdown(f"<div class='explanation-box'>{response}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)