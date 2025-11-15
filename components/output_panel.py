import streamlit as st
import datetime
from ai_processor import AIProcessor
from utils import create_download_files

def render_output_panel(input_data):
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🚀 Actions & Output")
    
    # Active mode display
    active_modes = [input_data['analysis_mode'], input_data['improvement_mode']]
    if input_data['special_mode']:
        active_modes.append(input_data['special_mode'])
    
    st.markdown("**Active Modes:**")
    for mode in active_modes:
        st.markdown(f'<span class="mode-badge">{mode}</span>', unsafe_allow_html=True)
    
    # Button layout with equal spacing
    col_run, col_clear, col_clear_all = st.columns([1, 1, 1])
    
    with col_run:
        run_btn = st.button("🚀 Run Analysis", key="run", use_container_width=True)
    
    with col_clear:
        clear_btn = st.button("🧹 Clear", key="clear", use_container_width=True)
    
    with col_clear_all:
        clear_all_btn = st.button("❌ Clear All", key="clear_all", use_container_width=True)
    
    # Output section
    if run_btn and input_data['code_input'].strip():
        with st.spinner("🔄 Processing your code with multiple AI modes..."):
            ai_processor = AIProcessor()
            
            # Generate prompts based on selected modes
            results = {}
            
            # Analysis Modes
            if input_data['analysis_mode'] == "Explain":
                prompt = f"Explain this {input_data['language']} code at a {input_data['level']} level. Be very detailed and comprehensive:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Explanation"] = response.text
            
            elif input_data['analysis_mode'] == "Debug":
                prompt = f"Debug this {input_data['language']} code. Identify potential bugs, errors, and issues. Provide fixes:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Debug Analysis"] = response.text
            
            elif input_data['analysis_mode'] == "Code Review":
                prompt = f"Perform a professional code review on this {input_data['language']} code. Focus on best practices, potential improvements, and issues:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Code Review"] = response.text
            
            elif input_data['analysis_mode'] == "Security Audit":
                prompt = f"Perform a security audit on this {input_data['language']} code. Identify vulnerabilities, security risks, and provide secure alternatives:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Security Audit"] = response.text
            
            elif input_data['analysis_mode'] == "Complexity Analysis":
                prompt = f"Analyze the time and space complexity of this {input_data['language']} code. Use Big O notation and provide optimization suggestions:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Complexity Analysis"] = response.text
            
            # Improvement Modes
            if input_data['improvement_mode'] == "Optimize":
                prompt = f"Optimize this {input_data['language']} code for better performance and efficiency. Provide the optimized version and explain changes:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Optimized Code"] = response.text
            
            elif input_data['improvement_mode'] == "Refactor":
                prompt = f"Refactor this {input_data['language']} code for better readability, maintainability, and following best practices:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Refactored Code"] = response.text
            
            elif input_data['improvement_mode'] == "Add Comments":
                prompt = f"Add comprehensive comments to this {input_data['language']} code. Explain the purpose of each major section and complex logic:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Commented Code"] = response.text
            
            elif input_data['improvement_mode'] == "Generate Tests":
                framework = input_data['additional_config']['framework'].split(" ")[0] if input_data['additional_config']['framework'] != "Custom" else "appropriate testing framework"
                prompt = f"Generate comprehensive unit tests for this {input_data['language']} code using {framework}. Include edge cases and different scenarios:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Generated Tests"] = response.text
            
            elif input_data['improvement_mode'] == "Code Style Check":
                prompt = f"Check and improve the code style of this {input_data['language']} code. Focus on consistency, naming conventions, and formatting:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Style Improvements"] = response.text
            
            # Special Modes
            if input_data['special_mode'] == "Convert Language":
                prompt = f"Convert this {input_data['language']} code to {input_data['additional_config']['target_language']}. Maintain the same functionality and logic:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results[f"Converted to {input_data['additional_config']['target_language']}"] = response.text
            
            elif input_data['special_mode'] == "Documentation":
                prompt = f"Generate comprehensive documentation for this {input_data['language']} code. Include function descriptions, parameters, return values, and usage examples:\n{input_data['code_input']}"
                response = ai_processor.model.generate_content(prompt)
                results["Documentation"] = response.text
            
            # Store results
            combined_explanation = "\n\n".join([f"## {key}\n{value}" for key, value in results.items()])
            st.session_state.last_explanation = combined_explanation
            st.session_state.last_mode = f"{input_data['analysis_mode']} + {input_data['improvement_mode']}" + (f" + {input_data['special_mode']}" if input_data['special_mode'] else "")

            # Save to history
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.session_state.history.append((timestamp, input_data['code_input'], combined_explanation, st.session_state.last_mode))

            st.success("✅ Analysis Complete!")
            
            # Show stats
            col_stats1, col_stats2, col_stats3 = st.columns(3)
            with col_stats1:
                st.metric("Lines of Code", len(input_data['code_input'].splitlines()))
            with col_stats2:
                st.metric("Words", len(input_data['code_input'].split()))
            with col_stats3:
                st.metric("AI Modes Used", len(results))

            # Display results in tabs
            tabs = st.tabs(list(results.keys()))
            
            for tab, (key, value) in zip(tabs, results.items()):
                with tab:
                    if any(x in key.lower() for x in ['code', 'optimized', 'refactored', 'tests']):
                        st.code(value, language=input_data['language'].lower() if input_data['language'] != "Other" else "python")
                    else:
                        st.markdown(f"<div class='explanation-box'>{value}</div>", unsafe_allow_html=True)

            # Download buttons
            st.subheader("📥 Export Results")
            
            col_txt, col_docx, col_md = st.columns(3)
            
            with col_txt:
                txt_bytes = BytesIO(combined_explanation.encode())
                st.download_button("📥 Download as TXT", data=txt_bytes, file_name="ai_analysis.txt", mime="text/plain", use_container_width=True)
            
            with col_docx:
                doc_bytes = create_download_files(results, timestamp, st.session_state.last_mode, input_data['language'])["docx"][0]
                st.download_button("📥 Download as DOCX", data=doc_bytes, file_name="ai_analysis.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)
            
            with col_md:
                md_bytes = BytesIO()
                md_content = f"# AI Code Analysis Report\n\n**Generated on:** {timestamp}\n**Modes:** {st.session_state.last_mode}\n**Language:** {input_data['language']}\n\n"
                for key, value in results.items():
                    md_content += f"## {key}\n\n{value}\n\n"
                md_bytes.write(md_content.encode())
                md_bytes.seek(0)
                st.download_button("📥 Download as MD", data=md_bytes, file_name="ai_analysis.md", mime="text/markdown", use_container_width=True)

    # Clear buttons functionality
    if clear_btn:
        st.session_state.history.clear()
        st.rerun()
    if clear_all_btn:
        st.session_state.history.clear()
        st.session_state.last_explanation = ""
        st.session_state.last_mode = ""
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)