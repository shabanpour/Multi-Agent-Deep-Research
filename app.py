import streamlit as st
import os

st.set_page_config(page_title="DeepResearchAI (Optimized)", layout="wide")

st.title("DeepResearchAI: Multi-Agent Optimized Pipeline")
st.markdown("This version features reflection loops, deduplication, regex robustness, and contextual summarization to prevent lost-in-the-middle context issues.")

st.sidebar.header("API Keys")
openai_key = st.sidebar.text_input("OpenAI API Key", type="password")
tavily_key = st.sidebar.text_input("Tavily API Key", type="password")

if openai_key and tavily_key:
    os.environ["OPENAI_API_KEY"] = openai_key
    os.environ["TAVILY_API_KEY"] = tavily_key
else:
    st.warning("Please enter your API keys in the sidebar to proceed.")
    st.stop()

from agent import reporter_agent

topic = st.text_input("Enter your research topic:")
generate = st.button("Generate Report")

if generate and topic:
    st.write(f"Generating report for: **{topic}**")
    
    status_container = st.empty()
    
    with st.spinner("Agent workflow is running..."):
        try:
            # We will use streaming to show progress
            final_report = ""
            for s in reporter_agent.stream({"topic": topic}, stream_mode="updates"):
                for node, state in s.items():
                    status_container.info(f"Completed Node: `{node}`")
                    if "final_report" in state:
                        final_report = state["final_report"]
            
            status_container.success("Report Generation Complete!")
            
            st.markdown("### Final Report")
            st.markdown(final_report)
            
            st.download_button(
                label="Download Markdown",
                data=final_report,
                file_name="DeepResearch_Report.md",
                mime="text/markdown"
            )

        except Exception as e:
            st.error(f"An error occurred during generation: {e}")
