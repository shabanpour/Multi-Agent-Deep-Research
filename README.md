# DeepResearchAI: Multi-Agent Optimized Pipeline

DeepResearchAI is a state-of-the-art, multi-agent AI research pipeline designed to autonomously plan, research, and write comprehensive, well-structured, and fully-cited long-form analytical reports. 

Traditional single-prompt AI approaches struggle with complex cognitive tasks—acting simultaneously as a planner, researcher, writer, and editor often leads to hallucinations and generic text. DeepResearchAI solves this by orchestrating a team of specialized agents using LangGraph. Each AI agent has a clear, isolated objective (e.g., scoping a topic, retrieving web context, drafting content, and critiquing drafts) to drastically elevate the factual grounding and quality of the final output.

## Features

- **Evidence-Based Planning:** Agents conduct preliminary research before structuring the report, ensuring sections are grounded in real-world data rather than hallucinated tables of contents.
- **Parallel Research Execution:** Driven by LangGraph's dynamic `Send` routing, the pipeline fans out to research multiple report sections concurrently, cutting processing time by up to 80%.
- **Robust Reflection & Critique Loops:** If a drafted section strays from the topic or fails to cite sources appropriately, an internal 'Editor' agent critiques the text and forces a rewrite, guaranteeing high-quality content.
- **Contextual Summarization:** Prevents the "Lost in the Middle" context window degradation by generating concise executive summaries of the core body sections before passing context to the Introduction and Conclusion writers.
- **Resilient Web Search:** Powered by Tavily and `asyncio.gather`, individual search query failures are caught safely without crashing the entire parallel research branch.
- **Robust Markdown Rendering:** Implements complex Regex escaping logic to perfectly sanitize pricing/numerical data without impacting math LaTeX formatting or generating placeholder artifacts.
- **Streamlit Frontend:** A clean, easy-to-use graphical interface that streams real-time execution node updates.

## Tech Stack

- **Framework:** [LangGraph](https://python.langchain.com/docs/langgraph/) & [LangChain](https://python.langchain.com/) for multi-agent graph orchestration.
- **LLM Provider:** [OpenAI](https://openai.com/) (GPT-4o) via `langchain-openai`.
- **Search Engine API:** [Tavily](https://tavily.com/) for deep, asynchronous web crawling and data extraction.
- **Data Validation:** [Pydantic](https://docs.pydantic.dev/) & Python `TypedDict` for rigid state management and structured LLM outputs.
- **Frontend UI:** [Streamlit](https://streamlit.io/).

## Installation

1. **Clone the repository** (if hosted remotely) or navigate to the project root:
   ```bash
   git clone <repository-url>
   cd Multi-Agent-Deep-Research
   ```

2. **Set up a Virtual Environment** (Recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies:**
   Ensure you have Python 3.9+ installed.
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

This project requires active API keys for both OpenAI and Tavily. The Streamlit frontend allows you to securely input these keys at runtime, meaning you do not need to hardcode them or use `.env` files locally.

- Get an OpenAI API Key: [OpenAI Platform](https://platform.openai.com/)
- Get a Tavily API Key: [Tavily Search](https://tavily.com/)

Alternatively, you could set them in your environment:
```bash
export OPENAI_API_KEY="sk-..."
export TAVILY_API_KEY="tvly-..."
```

## Usage

To start the local web interface, launch the Streamlit server from the root of the directory:

```bash
streamlit run app.py
```

1. Open your browser to the local URL provided by Streamlit (usually `http://localhost:8501`).
2. Enter your API credentials securely in the sidebar.
3. Input your complex research topic (e.g., *"The adoption rate of Serverless architectures vs. Kubernetes scaling in 2026"*).
4. Click **Generate Report**. You will see the agent graph stream its exact execution steps as it plans, searches, drafts, and critiques the report in real-time.
5. Once finalized, you can view the fully cited document in the browser and download the generated Markdown file.

## Project Structure

```text
├── agent.py               # Core LangGraph compilation, Reflection Nodes, and state routing.
├── app.py                 # Streamlit frontend application interface.
├── prompts.py             # System messages and unified execution prompts.
├── requirements.txt       # Project dependencies.
├── schema.py              # Pydantic models (Section, Queries) and LangGraph State Definitions.
└── utils.py               # Asynchronous Tavily search utilities and regex text formatters.
```

## License

This project is free to use, modify, and distribute for any purpose. It is provided "as is" without any warranties.
