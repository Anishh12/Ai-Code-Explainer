import streamlit as st
from config import MODE_DESCRIPTIONS

def render_input_panel():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("📝 Enter Your Code")

    code_input = st.text_area("", height=300, label_visibility="collapsed", 
                             placeholder="Paste your code here...")

    language = st.selectbox("Select Programming Language:", 
                           ["Python", "Java", "C++", "JavaScript", "C#", "Go", "Rust", "TypeScript", "PHP", "Ruby", "Other"])
    
    level = st.radio("Choose Explanation Level:", ["Beginner", "Intermediate", "Advanced"], horizontal=True)
    
    # Enhanced AI Mode Selection
    st.subheader("🤖 AI Modes")
    
    # Mode categories
    col_analysis, col_improvement = st.columns(2)
    
    with col_analysis:
        st.markdown("<div class='feature-card'>", unsafe_allow_html=True)
        analysis_mode = st.selectbox("Analysis Modes:", 
                                   ["Explain", "Debug", "Code Review", "Security Audit", "Complexity Analysis"])
        st.caption(MODE_DESCRIPTIONS[analysis_mode])
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col_improvement:
        st.markdown("<div class='feature-card'>", unsafe_allow_html=True)
        improvement_mode = st.selectbox("Improvement Modes:", 
                                      ["Optimize", "Refactor", "Add Comments", "Generate Tests", "Code Style Check"])
        st.caption(MODE_DESCRIPTIONS[improvement_mode])
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Special modes
    col_special, col_docs = st.columns(2)
    
    with col_special:
        st.markdown("<div class='feature-card'>", unsafe_allow_html=True)
        special_mode = st.selectbox("Special Modes:", 
                                  ["Convert Language", "Documentation"])
        st.caption(MODE_DESCRIPTIONS[special_mode])
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Additional options based on mode
    additional_config = {}
    if special_mode == "Convert Language":
        additional_config['target_language'] = st.selectbox("Convert to:", 
                                     ["Python", "Java", "JavaScript", "C++", "C#", "Go", "Rust"])
    
    if improvement_mode == "Generate Tests":
        additional_config['framework'] = st.selectbox("Test Framework:", 
                                    ["pytest (Python)", "JUnit (Java)", "Jest (JavaScript)", "Google Test (C++)", "Custom"])
    
    # Advanced options
    with st.expander("⚙️ Advanced Options"):
        col_temp, col_max = st.columns(2)
        with col_temp:
            temperature = st.slider("Creativity", 0.0, 1.0, 0.3, help="Higher values = more creative, Lower values = more deterministic")
        with col_max:
            max_tokens = st.slider("Max Response Length", 100, 2000, 1000, help="Maximum length of AI response")
        
        include_examples = st.checkbox("Include code examples", value=True)
        focus_on_edge_cases = st.checkbox("Focus on edge cases")
        
        additional_config.update({
            'temperature': temperature,
            'max_tokens': max_tokens,
            'include_examples': include_examples,
            'focus_on_edge_cases': focus_on_edge_cases
        })

    st.markdown("</div>", unsafe_allow_html=True)
    
    return {
        'code_input': code_input,
        'language': language,
        'level': level,
        'analysis_mode': analysis_mode,
        'improvement_mode': improvement_mode,
        'special_mode': special_mode,
        'additional_config': additional_config
    }