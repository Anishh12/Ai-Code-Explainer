import streamlit as st
import google.generativeai as genai
from io import BytesIO
import datetime
from docx import Document  # pip install python-docx
import re

# ---------------- CONFIGURE GEMINI ----------------
genai.configure(api_key="enter your API Key")  # Replace with your actual API key

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="AI Code Explainer", page_icon="💻", layout="wide")

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []
if "last_explanation" not in st.session_state:
    st.session_state.last_explanation = ""
if "last_mode" not in st.session_state:
    st.session_state.last_mode = ""

# ---------------- DARK THEME ----------------
bg_color, card_color, textarea_color, text_color, accent_color, label_color, select_bg, select_text = "#1a1a2e", "#2c2c54", "#1e1e3a", "#e0e0ff", "#a855f7", "#d8d8f0", "#36365a", "#e0e0ff"

# ---------------- CUSTOM CSS ----------------
st.markdown(f"""
    <style>
        body, .stApp {{
            background-color: {bg_color};
            font-family: 'Segoe UI', sans-serif;
        }}
        .card {{
            background: {card_color};
            padding: 25px;
            border-radius: 16px;
            box-shadow: 0px 6px 18px rgba(0,0,0,0.1);
            margin-bottom: 20px;
            border: 1px solid {accent_color}20;
        }}
        .stTextArea textarea {{
            background-color: {textarea_color} !important;
            color: {text_color} !important;
            border: 1px solid {accent_color}40 !important;
            border-radius: 10px !important;
            font-family: 'Courier New', monospace !important;
            font-size: 14px !important;
            padding: 12px !important;
        }}
        .explanation-box {{
            background-color: {textarea_color};
            padding: 15px;
            border-radius: 10px;
            border: 1px solid {accent_color}40;
            color: {text_color};
            font-size: 15px;
            line-height: 1.5;
            white-space: pre-line;
        }}
        .feature-card {{
            background: {card_color};
            padding: 15px;
            border-radius: 12px;
            border: 1px solid {accent_color}30;
            margin: 10px 0;
            transition: transform 0.2s;
        }}
        .feature-card:hover {{
            transform: translateY(-2px);
            border-color: {accent_color}60;
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: {accent_color} !important;
        }}
        .stSubheader {{
            color: {accent_color} !important;
            background: transparent !important;
            padding: 0 !important;
            margin-bottom: 10px !important;
        }}
        p, label, .stRadio > label, .stSelectbox > label, .stTextInput > label {{
            color: {label_color} !important;
            font-weight: 500;
        }}
        /* Select box styling */
        .stSelectbox > div > div {{
            background-color: {select_bg} !important;
            color: {select_text} !important;
            border: 1px solid {accent_color}40 !important;
            border-radius: 8px !important;
        }}
        .stSelectbox > div > div:hover {{
            border: 1px solid {accent_color}80 !important;
        }}
        /* Radio button styling */
        .stRadio > div {{
            background-color: transparent !important;
            border: none !important;
            padding: 0 !important;
        }}
        .stRadio > div > label {{
            color: {label_color} !important;
        }}
        .stRadio > div > label:hover {{
            color: {accent_color} !important;
        }}
        /* Text input styling */
        .stTextInput > div > div > input {{
            background-color: {textarea_color} !important;
            color: {text_color} !important;
            border: 1px solid {accent_color}40 !important;
            border-radius: 8px !important;
        }}
        /* Remove all white boxes and containers */
        .stTextArea > div > div {{
            background-color: transparent !important;
            border: none !important;
        }}
        .stSelectbox > div {{
            background-color: transparent !important;
        }}
        .stRadio > div {{
            background-color: transparent !important;
        }}
        .stTextInput > div {{
            background-color: transparent !important;
        }}
        /* Remove the container boxes around widgets */
        div[data-testid="stVerticalBlock"] > div > div {{
            background-color: transparent !important;
        }}
        /* Remove the boxes above section headers */
        .stSubheader + div {{
            display: none !important;
        }}
        /* Style expanders */
        div[data-testid="stExpander"] {{
            border: 1px solid {accent_color}30 !important;
            border-radius: 10px !important;
            background-color: {card_color} !important;
        }}
        div[data-testid="stExpander"] > details > summary {{
            color: {accent_color} !important;
            font-weight: 600;
        }}
        .stCodeBlock {{
            border: 1px solid {accent_color}30 !important;
            border-radius: 10px !important;
        }}
        /* Button styling */
        .stButton>button {{
            background: linear-gradient(90deg, {accent_color}, {accent_color}dd);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 12px 24px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: 0.3s;
            width: 100%;
            margin: 5px 0;
        }}
        .stButton>button:hover {{
            transform: translateY(-2px);
            box-shadow: 0px 4px 12px {accent_color}40;
            background: linear-gradient(90deg, {accent_color}dd, {accent_color});
        }}
        h1 {{
            text-align: center;
            color: {accent_color};
            font-size: 2.5rem !important;
            margin-bottom: 10px;
            text-shadow: 0px 2px 4px rgba(0,0,0,0.1);
        }}
        /* Remove spacing and containers around section headers */
        .element-container:has(.stSubheader) {{
            padding: 0 !important;
            margin: 0 !important;
        }}
        .stSubheader {{
            margin-top: 0 !important;
            margin-bottom: 15px !important;
        }}
        .mode-badge {{
            display: inline-block;
            background: {accent_color}20;
            color: {accent_color};
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            margin: 2px;
        }}
        /* Remove horizontal bars */
        hr {{
            display: none !important;
        }}
        /* Remove any other dividers */
        [data-testid="stHorizontalBlock"] + hr {{
            display: none !important;
        }}
        .compact-section {{
            margin-bottom: 5px !important;
            padding: 0 !important;
        }}
        .compact-label {{
            margin-bottom: 5px !important;
            font-size: 14px !important;
        }}
        .active-modes-container {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 10px 0;
            justify-content: center;
        }}
        .analysis-complete {{
            text-align: center;
            padding: 10px;
            background: {accent_color}15;
            border-radius: 10px;
            margin: 10px 0;
        }}
        .results-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-top: 20px;
        }}
        .result-card {{
            background: {card_color};
            padding: 15px;
            border-radius: 10px;
            border: 1px solid {accent_color}30;
        }}
        /* Scrollable container styles */
        .scrollable-container {{
            background-color: {textarea_color};
            border: 1px solid {accent_color}40;
            border-radius: 10px;
            padding: 15px;
            max-height: 400px;
            overflow-y: auto;
            color: {text_color};
            line-height: 1.5;
            white-space: pre-line;
            font-size: 14px;
        }}
        .scrollable-container::-webkit-scrollbar {{
            width: 8px;
        }}
        .scrollable-container::-webkit-scrollbar-track {{
            background: {card_color};
            border-radius: 4px;
        }}
        .scrollable-container::-webkit-scrollbar-thumb {{
            background: {accent_color};
            border-radius: 4px;
        }}
        .scrollable-container::-webkit-scrollbar-thumb:hover {{
            background: {accent_color}dd;
        }}
        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
        }}
        .stTabs [data-baseweb="tab"] {{
            height: 50px;
            white-space: pre-wrap;
            background-color: {card_color};
            border-radius: 8px 8px 0px 0px;
            gap: 8px;
            padding-top: 10px;
            padding-bottom: 10px;
            font-weight: 600;
            color: {text_color};
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {accent_color} !important;
            color: white !important;
        }}
        .stTabs [data-baseweb="tab-highlight"] {{
            background-color: transparent;
        }}
    </style>
""", unsafe_allow_html=True)

# ---------------- AI MODE DESCRIPTIONS ----------------
MODE_DESCRIPTIONS = {
    "Explain": "Get simple explanations of how the code works",
    "Optimize": "Make code faster and more efficient",
    "Debug": "Find and fix problems in your code",
    "Refactor": "Make code cleaner and easier to read",
    "Add Comments": "Add helpful comments to understand the code",
    "Code Review": "Get suggestions to improve your code",
    "Generate Tests": "Create tests to check if code works correctly",
    "Security Audit": "Find security problems and fix them",
    "Convert Language": "Change code to another programming language",
    "Documentation": "Create simple documentation for your code",
    "Complexity Analysis": "Check how fast and efficient your code is",
    "Code Style Check": "Make code look consistent and clean"
}

# ---------------- SIMPLIFIED PROMPTS FOR SHORT OUTPUTS ----------------
SIMPLE_PROMPTS = {
    "Explain": "Explain this {language} code in 3-4 bullet points for a {level} programmer. Be concise and focus on main functionality:\n{code_input}",
    "Debug": "Find the top 2-3 issues in this {language} code with brief fixes. Maximum 100 words:\n{code_input}",
    "Code Review": "Give 3 key suggestions to improve this {language} code. Be direct and practical:\n{code_input}",
    "Security Audit": "List 2-3 security issues in this {language} code with simple fixes. Keep it brief:\n{code_input}",
    "Complexity Analysis": "Briefly explain the efficiency of this {language} code and suggest 1-2 improvements:\n{code_input}",
    "Optimize": "Show optimized version and list 2-3 main improvements. Keep explanation short:\n{code_input}",
    "Refactor": "Show cleaned code and explain 2-3 key changes. Be concise:\n{code_input}",
    "Add Comments": "Add clear comments to key parts of this {language} code. Focus on main logic:\n{code_input}",
    "Generate Tests": "Create 2-3 essential test cases for this {language} code. Keep it simple:\n{code_input}",
    "Code Style Check": "List 3 main style issues and fixes for this {language} code:\n{code_input}",
    "Convert Language": "Convert this {language} code to {target_language}. Show code and brief explanation:\n{code_input}",
    "Documentation": "Create brief documentation for this {language} code. Focus on usage:\n{code_input}"
}

# ---------------- HEADER ----------------
st.markdown("<h1>AI Code Explainer</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: " + label_color + ";'>Understand your code in Simple Terms</p>", unsafe_allow_html=True)

# ---------------- LAYOUT ----------------
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    
    # Code input section
    st.markdown("**Enter your code**")
    code_input = st.text_area("", height=300, label_visibility="collapsed", 
                             placeholder="Paste your code here...")

    # Language and level at the bottom of code input
    col_lang, col_level = st.columns([2, 1])
    
    with col_lang:
        st.markdown("**Select programming language**")
        language = st.selectbox("Language", ["Python", "Java", "C++", "JavaScript", "C#", "Go", "Rust", "TypeScript", "PHP", "Ruby", "Other"], label_visibility="collapsed")
    
    with col_level:
        st.markdown("**Choose Explanation level**")
        level = st.radio("Level", ["Beginner", "Intermediate", "Advanced"], label_visibility="collapsed", horizontal=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("AI Analysis Modes")
    
    # Analysis Modes
    st.markdown("**Analysis Modes**")
    analysis_mode = st.selectbox("Select Analysis Mode", 
                               ["Explain", "Debug", "Code Review", "Security Audit", "Complexity Analysis"],
                               label_visibility="collapsed")
    
    # Improvement Modes
    st.markdown("**Improvement Modes**")
    improvement_mode = st.selectbox("Select Improvement Mode", 
                                  ["Optimize", "Refactor", "Add Comments", "Generate Tests", "Code Style Check"],
                                  label_visibility="collapsed")
    
    # Special Modes
    st.markdown("**Special Modes**")
    special_mode = st.selectbox("Select Special Mode", 
                              ["Convert Language", "Documentation"],
                              label_visibility="collapsed")
    
    # Convert Language Options
    if special_mode == "Convert Language":
        st.markdown("**Convert to**")
        target_language = st.selectbox("Target Language", 
                                     ["Python", "Java", "JavaScript", "C++", "C#", "Go", "Rust"],
                                     label_visibility="collapsed")
    
    # Advanced Options
    with st.expander("Advanced Options"):
        col_temp, col_max = st.columns(2)
        with col_temp:
            temperature = st.slider("Creativity", 0.0, 1.0, 0.3, help="Higher values = more creative")
        with col_max:
            max_tokens = st.slider("Max Response Length", 100, 2000, 800, help="Shorter responses for brevity")
        
        include_examples = st.checkbox("Include code examples", value=True)
        focus_on_edge_cases = st.checkbox("Focus on edge cases")
    
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- ACTIVE MODES DISPLAY ----------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
st.subheader("Active Modes")

# Display active modes as badges
active_modes = [analysis_mode, improvement_mode]
if special_mode:
    active_modes.append(special_mode)

st.markdown('<div class="active-modes-container">', unsafe_allow_html=True)
for mode in active_modes:
    st.markdown(f'<span class="mode-badge">{mode}</span>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Action buttons centered
col_run, col_clear, col_clear_all = st.columns([1, 1, 1])
with col_run:
    run_btn = st.button("Run Analysis", key="run", use_container_width=True)
with col_clear:
    clear_btn = st.button("Clear", key="clear", use_container_width=True)
with col_clear_all:
    clear_all_btn = st.button("Clear All", key="clear_all", use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# ---------------- OUTPUT SECTION ----------------
if run_btn and code_input.strip():
    with st.spinner("Analyzing your code..."):
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        # Generate prompts based on selected modes
        results = {}
        
        # Analysis Modes
        if analysis_mode == "Explain":
            prompt = SIMPLE_PROMPTS["Explain"].format(language=language, level=level.lower(), code_input=code_input)
            response = model.generate_content(prompt)
            results["Simple Explanation"] = response.text
        
        elif analysis_mode == "Debug":
            prompt = SIMPLE_PROMPTS["Debug"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Debug Analysis"] = response.text
        
        elif analysis_mode == "Code Review":
            prompt = SIMPLE_PROMPTS["Code Review"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Code Review"] = response.text
        
        elif analysis_mode == "Security Audit":
            prompt = SIMPLE_PROMPTS["Security Audit"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Security Check"] = response.text
        
        elif analysis_mode == "Complexity Analysis":
            prompt = SIMPLE_PROMPTS["Complexity Analysis"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Efficiency Analysis"] = response.text
        
        # Improvement Modes
        if improvement_mode == "Optimize":
            prompt = SIMPLE_PROMPTS["Optimize"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Optimized Version"] = response.text
        
        elif improvement_mode == "Refactor":
            prompt = SIMPLE_PROMPTS["Refactor"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Refactored Code"] = response.text
        
        elif improvement_mode == "Add Comments":
            prompt = SIMPLE_PROMPTS["Add Comments"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Code with Comments"] = response.text
        
        elif improvement_mode == "Generate Tests":
            prompt = SIMPLE_PROMPTS["Generate Tests"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Test Cases"] = response.text
        
        elif improvement_mode == "Code Style Check":
            prompt = SIMPLE_PROMPTS["Code Style Check"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Style Suggestions"] = response.text
        
        # Special Modes
        if special_mode == "Convert Language":
            prompt = SIMPLE_PROMPTS["Convert Language"].format(language=language, target_language=target_language, code_input=code_input)
            response = model.generate_content(prompt)
            results[f"Converted to {target_language}"] = response.text
        
        elif special_mode == "Documentation":
            prompt = SIMPLE_PROMPTS["Documentation"].format(language=language, code_input=code_input)
            response = model.generate_content(prompt)
            results["Documentation"] = response.text
        
        # Store results
        combined_explanation = "\n\n".join([f"## {key}\n{value}" for key, value in results.items()])
        st.session_state.last_explanation = combined_explanation
        st.session_state.last_mode = f"{analysis_mode} + {improvement_mode}" + (f" + {special_mode}" if special_mode else "")

        # Save to history
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.history.append((timestamp, code_input, combined_explanation, st.session_state.last_mode))

        # Analysis Complete section
        st.markdown('<div class="analysis-complete">', unsafe_allow_html=True)
        st.markdown("**✓ Analysis Complete**")
        
        # Stats
        col_stats1, col_stats2, col_stats3 = st.columns(3)
        with col_stats1:
            st.metric("Lines of Code", len(code_input.splitlines()))
        with col_stats2:
            st.metric("Words", len(code_input.split()))
        with col_stats3:
            st.metric("AI Modes Used", len(results))
        st.markdown('</div>', unsafe_allow_html=True)

        # Display results in scrollable containers
        st.subheader("Analysis Results")
        
        if len(results) > 0:
            # Create tabs for each result type
            tabs = st.tabs(list(results.keys()))
            
            for idx, (key, value) in enumerate(results.items()):
                with tabs[idx]:
                    # Display full content in scrollable container
                    st.markdown(f'<div class="scrollable-container">{value}</div>', unsafe_allow_html=True)
                    
                    # Add word count info
                    word_count = len(value.split())
                    st.caption(f"Word count: {word_count} words")

        # Download buttons
        st.subheader("Export Results")
        
        # Create simplified text version
        simple_text = f"AI Code Analysis Report\n"
        simple_text += f"Generated on: {timestamp}\n"
        simple_text += f"Language: {language}\n"
        simple_text += f"Modes: {st.session_state.last_mode}\n"
        simple_text += f"\n{'='*50}\n\n"
        
        for key, value in results.items():
            simple_text += f"{key.upper()}\n"
            simple_text += f"{'-'*30}\n"
            simple_text += f"{value}\n\n"
        
        col_txt, col_docx = st.columns(2)
        
        with col_txt:
            txt_bytes = BytesIO(simple_text.encode())
            st.download_button("Download as TXT", data=txt_bytes, file_name="code_analysis.txt", mime="text/plain", use_container_width=True)
        
        with col_docx:
            doc = Document()
            doc.add_heading("Code Analysis Report", level=1)
            doc.add_paragraph(f"Generated on: {timestamp}")
            doc.add_paragraph(f"Modes: {st.session_state.last_mode}")
            doc.add_paragraph(f"Language: {language}")
            
            for key, value in results.items():
                doc.add_heading(key, level=2)
                doc.add_paragraph(value)
            
            doc_bytes = BytesIO()
            doc.save(doc_bytes)
            doc_bytes.seek(0)
            st.download_button("Download as DOCX", data=doc_bytes, file_name="code_analysis.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)

# Clear buttons functionality
if clear_btn:
    st.session_state.last_explanation = ""
    st.session_state.last_mode = ""
    st.rerun()

if clear_all_btn:
    st.session_state.history.clear()
    st.session_state.last_explanation = ""
    st.session_state.last_mode = ""
    st.rerun()

# ---------------- FOLLOW-UP CHAT ----------------
if st.session_state.last_explanation:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("💬 Ask a Follow-up Question")
    follow_up = st.text_input("What do you want to know more about?", "", key="follow_up")
    if st.button("Ask Question", use_container_width=True):
        if follow_up.strip():
            model = genai.GenerativeModel("gemini-2.5-flash")
            simple_prompt = f"Answer this question in simple, easy-to-understand terms. Use plain language and avoid technical jargon.\n\nQuestion: {follow_up}\n\nContext: {st.session_state.last_explanation}"
            response = model.generate_content(simple_prompt)
            st.markdown(f"<div class='explanation-box'>{response.text}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- HISTORY PANEL ----------------
if st.session_state.history:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🕘 Recent Analysis")
    for idx, (time, prev_code, prev_expl, mode) in enumerate(reversed(st.session_state.history[-3:]), 1):
        with st.expander(f"Analysis #{idx} ({mode} | {time})"):
            st.code(prev_code, language="python")
            # Extract first part of explanation for preview
            preview = prev_expl.split('\n')[0:10]  # Show first 10 lines
            st.markdown(f"<div class='explanation-box'>{chr(10).join(preview)}...</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- FEEDBACK ----------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("⭐ Was this helpful?")
rating = st.radio("Rate your experience:", ["⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐⭐⭐"], horizontal=True)
comment = st.text_area("Any suggestions?", placeholder="Tell us how we can improve...")
if st.button("Submit Feedback", use_container_width=True):
    st.success("✅ Thank you for your feedback!")
st.markdown("</div>", unsafe_allow_html=True)