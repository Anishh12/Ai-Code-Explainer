import streamlit as st

def render_history_panel():
    if st.session_state.history:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("🕘 History")
        for idx, (time, prev_code, prev_expl, mode) in enumerate(reversed(st.session_state.history[-5:]), 1):
            with st.expander(f"📌 Session #{idx} ({mode} | {time})"):
                st.code(prev_code, language="python")
                st.markdown(f"<div class='explanation-box'>{prev_expl}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)