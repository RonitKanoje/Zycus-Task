import streamlit as st
import pandas as pd
import plotly.express as px
import requests


st.set_page_config(page_title="Project Health Reporting", layout="wide")

st.title("Project Health Reporting Agent")

# Sidebar
st.sidebar.header("Upload Project Plan")
uploaded_file = st.sidebar.file_uploader("Upload Excel File", type=["xlsx", "xls"])

if uploaded_file is not None:
    with st.spinner("Analyzing project data and generating AI insights..."):
        try:
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
            response = requests.post("http://localhost:8000/analyze", files=files)
            
            if response.status_code == 200:
                data = response.json()
                
                proj_sum = data.get("project_summary", {})
                llm = data.get("llm_summary", {})
                
                # Main Page Header Metrics
                col1, col2, col3 = st.columns(3)
                col1.metric("Project Name", proj_sum.get("project_name", "Unknown"))
                col2.metric("Overall Score", f"{proj_sum.get('score', 0):.1f}" if proj_sum.get("score") else "N/A")
                col3.metric("Overall RAG", proj_sum.get("rag", "Unknown"))
                
                # Tabs
                tab1, tab2, tab3, tab4, tab5 = st.tabs([
                    "Executive Summary", "Phase Health", "Critical Tasks", "Task Table", "Charts"
                ])
                
                # Tab 1: Executive Summary
                with tab1:
                    st.header("Executive Summary")
                    st.write(llm.get("executive_summary", "No summary generated."))
                    
                    st.subheader("Project Health Explanation")
                    st.write(llm.get("project_health_explanation", "No explanation generated."))
                    
                    st.subheader("Recommendations")
                    recs = llm.get("recommendations", [])
                    if isinstance(recs, list):
                        for rec in recs:
                            st.markdown(f"- {rec}")
                    else:
                        st.write("No recommendations generated.")

                # Tab 2: Phase Health
                with tab2:
                    st.header("Phase Health")
                    phase_data = data.get("phase_summary", [])
                    if phase_data:
                        phase_df = pd.DataFrame(phase_data)
                        st.dataframe(phase_df[["task_name", "rollup_score", "rollup_rag", "rollup_reason"]], use_container_width=True)
                    
                    st.subheader("Phase AI Insights")
                    phase_llm = llm.get("phase_summaries", [])
                    for p in phase_llm:
                        with st.expander(f"Phase: {p.get('phase_name', 'Unknown')}"):
                            st.write(f"**Current Health**: {p.get('current_health', 'N/A')}")
                            st.write(f"**Why**: {p.get('why_rag', 'N/A')}")
                            st.write(f"**Risks**: {p.get('major_risks', 'N/A')}")
                            st.write(f"**Suggested Action**: {p.get('suggested_action', 'N/A')}")

                # Tab 3: Critical Tasks
                with tab3:
                    st.header("Critical Tasks")
                    crit_tasks = data.get("critical_tasks", [])
                    if crit_tasks:
                        crit_df = pd.DataFrame(crit_tasks)
                        st.dataframe(crit_df[["task_name", "status", "score", "rag", "reasons"]], use_container_width=True)
                        
                    st.subheader("Task AI Explanations")
                    crit_llm = llm.get("critical_task_explanations", [])
                    for t in crit_llm:
                        with st.expander(f"Task: {t.get('task_name', 'Unknown')}"):
                            st.write(f"**Why Red/Critical**: {t.get('why_red', 'N/A')}")
                            st.write(f"**Impact**: {t.get('impact_on_project', 'N/A')}")
                            st.write(f"**Mitigation**: {t.get('recommended_mitigation', 'N/A')}")

                # Tab 4: Complete Task Table
                with tab4:
                    st.header("Complete Task Table")
                    table_data = data.get("task_table", [])
                    if table_data:
                        task_df = pd.DataFrame(table_data)
                        st.dataframe(task_df, use_container_width=True)
                    else:
                        st.write("No tasks found.")

                # Tab 5: Charts
                with tab5:
                    st.header("Charts")
                    charts_data = data.get("charts", {})
                    
                    col1, col2 = st.columns(2)
                    
                    # RAG Distribution
                    rag_dist = charts_data.get("rag_distribution", {})
                    if rag_dist:
                        fig1 = px.pie(
                            names=list(rag_dist.keys()), 
                            values=list(rag_dist.values()), 
                            title="RAG Distribution",
                            color=list(rag_dist.keys()),
                            color_discrete_map={"Green": "green", "Amber": "orange", "Red": "red", "Insufficient Data": "gray"}
                        )
                        col1.plotly_chart(fig1, use_container_width=True)
                        
                    # Status Distribution (Completed vs Active)
                    status_dist = charts_data.get("status_distribution", {})
                    if status_dist:
                        fig2 = px.bar(
                            x=list(status_dist.keys()), 
                            y=list(status_dist.values()), 
                            title="Task Status",
                            labels={'x': 'Status', 'y': 'Count'}
                        )
                        col2.plotly_chart(fig2, use_container_width=True)
                        
                    # Score Distribution
                    scores = charts_data.get("scores", [])
                    if scores:
                        fig3 = px.histogram(
                            x=scores,
                            nbins=20,
                            title="Score Distribution",
                            labels={'x': 'Score'}
                        )
                        st.plotly_chart(fig3, use_container_width=True)
                        
            else:
                st.error(f"Error from Backend: {response.status_code}")
                st.error(response.text)
                
            # Add Presentation Generation Button in Sidebar if data exists
            if "analysis_data" not in st.session_state:
                st.session_state.analysis_data = data if response.status_code == 200 else None
                
            if st.session_state.analysis_data:
                st.sidebar.markdown("---")
                st.sidebar.header("Executive Presentation")
                
                if st.sidebar.button("Generate PPTX Report"):
                    with st.spinner("Generating presentation and AI narratives..."):
                        ppt_response = requests.post(
                            "http://localhost:8000/generate-presentation", 
                            json=st.session_state.analysis_data
                        )
                        if ppt_response.status_code == 200:
                            st.sidebar.success("Presentation ready!")
                            st.sidebar.download_button(
                                label="Download PPTX",
                                data=ppt_response.content,
                                file_name="Executive_Presentation.pptx",
                                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                            )
                        else:
                            st.sidebar.error("Failed to generate presentation.")
                            st.sidebar.error(ppt_response.text)
                
        except requests.exceptions.ConnectionError:
            st.error("Failed to connect to the backend. Please ensure the FastAPI server is running on http://localhost:8000")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
else:
    st.info("Please upload an Excel project plan in the sidebar to begin analysis.")
