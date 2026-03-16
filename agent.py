import os
from typing import List
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.constants import Send

from schema import (
    ReportState, ReportStateInput, ReportStateOutput,
    SectionState, SectionOutputState,
    Section, Sections, SearchQuery, Queries
)
from utils import run_search_queries, format_search_query_results, escape_markdown_dollars, format_sections
from prompts import (
    DEFAULT_REPORT_STRUCTURE,
    REPORT_PLAN_QUERY_GENERATOR_PROMPT,
    REPORT_PLAN_SECTION_GENERATOR_PROMPT,
    REPORT_SECTION_QUERY_GENERATOR_PROMPT,
    SECTION_WRITER_PROMPT,
    REFLECTION_PROMPT,
    EXECUTIVE_SUMMARY_PROMPT,
    FINAL_SECTION_WRITER_PROMPT
)

def get_llm():
    return ChatOpenAI(model="gpt-4o", temperature=0.7)

# --- PLANNER NERVE CENTER ---

async def generate_report_plan(state: ReportState):
    topic = state["topic"]
    print('--- Generating Report Plan ---')
    try:
        llm = get_llm()
    except Exception as e:
        print(f"Error initializing LLM: {e}")
        return {"sections": []}
    
    number_of_queries = 4
    structured_llm_queries = llm.with_structured_output(Queries)
    
    system_instructions_query = REPORT_PLAN_QUERY_GENERATOR_PROMPT.format(
        topic=topic,
        report_organization=DEFAULT_REPORT_STRUCTURE,
        number_of_queries=number_of_queries
    )
    
    try:
        results = structured_llm_queries.invoke([
            SystemMessage(content=system_instructions_query),
            HumanMessage(content='Generate search queries that will help with planning the sections of the report.')
        ])
        
        query_list = [
            query.search_query if isinstance(query, SearchQuery) else str(query)
            for query in results.queries
        ]
        
        search_docs = await run_search_queries(query_list, num_results=4, include_raw_content=False)
        if not search_docs:
            search_context = "No search results available."
        else:
            search_context = format_search_query_results(search_docs, include_raw_content=False)
            
        system_instructions_sections = REPORT_PLAN_SECTION_GENERATOR_PROMPT.format(
            topic=topic,
            report_organization=DEFAULT_REPORT_STRUCTURE,
            search_context=search_context
        )
        
        structured_llm_sections = llm.with_structured_output(Sections)
        report_sections = structured_llm_sections.invoke([
            SystemMessage(content=system_instructions_sections),
            HumanMessage(content="Generate the sections of the report.")
        ])
        
        print('--- Generating Report Plan Completed ---')
        return {"sections": report_sections.sections}
        
    except Exception as e:
        print(f"Error in generate_report_plan: {e}")
        return {"sections": []}

# --- SECTION BUILDER SUBGRAPH ---

def generate_queries(state: SectionState):
    section = state["section"]
    print(f'--- Generating Search Queries for Section: {section.name} ---')
    llm = get_llm()
    number_of_queries = 4
    structured_llm = llm.with_structured_output(Queries)
    system_instructions = REPORT_SECTION_QUERY_GENERATOR_PROMPT.format(
        section_topic=section.description,
        number_of_queries=number_of_queries
    )
    
    search_queries = structured_llm.invoke([
        SystemMessage(content=system_instructions),
        HumanMessage(content="Generate search queries on the provided topic.")
    ])
    
    return {"search_queries": search_queries.queries}

async def search_web(state: SectionState):
    search_queries = state.get("search_queries", [])
    print('--- Searching Web for Queries ---')
    query_list = [query.search_query for query in search_queries]
    
    search_docs = await run_search_queries(
        query_list,  
        num_results=4,  
        include_raw_content=True
    )
    search_context = format_search_query_results(
        search_docs,  
        max_tokens=4000,  
        include_raw_content=True
    )
    return {"source_str": search_context}

def write_section(state: SectionState):
    section = state["section"]
    source_str = state.get("source_str", "")
    critique = state.get("critique", "")
    print(f'--- Writing Section : {section.name} ---')
    llm = get_llm()
    
    system_instructions = SECTION_WRITER_PROMPT.format(
        section_title=section.name,
        section_topic=section.description,
        critique=critique if critique else "None",
        context=source_str
    )
    
    section_content = llm.invoke([
        SystemMessage(content=system_instructions),
        HumanMessage(content="Generate a report section based on the provided sources.")
    ])
    
    section.content = section_content.content
    return {"section": section}

def reflect_on_section(state: SectionState):
    section = state["section"]
    source_str = state.get("source_str", "")
    print(f'--- Reflecting on Section : {section.name} ---')
    llm = get_llm()
    
    system_instructions = REFLECTION_PROMPT.format(
        section_title=section.name,
        section_topic=section.description,
        drafted_content=section.content,
        source_context=source_str
    )
    
    result = llm.invoke([
        SystemMessage(content=system_instructions),
        HumanMessage(content="Review the section.")
    ])
    
    content = result.content.strip()
    return {"critique": content}

def route_reflection(state: SectionState):
    critique = state.get("critique", "PASS")
    revision_number = state.get("revision_number", 0)
    
    if critique == "PASS" or revision_number >= 2:
        return END
    
    # Increment revision and loop back
    state["revision_number"] = revision_number + 1
    return "generate_queries"

def compile_section(state: SectionState):
    """End node to finalize completed sections array output."""
    return {"completed_sections": [state["section"]]}

section_builder = StateGraph(SectionState, output=SectionOutputState)
section_builder.add_node("generate_queries", generate_queries)
section_builder.add_node("search_web", search_web)
section_builder.add_node("write_section", write_section)
section_builder.add_node("reflect_on_section", reflect_on_section)
section_builder.add_node("compile_section", compile_section)

section_builder.add_edge(START, "generate_queries")
section_builder.add_edge("generate_queries", "search_web")
section_builder.add_edge("search_web", "write_section")
section_builder.add_edge("write_section", "reflect_on_section")
section_builder.add_conditional_edges(
    "reflect_on_section",
    route_reflection,
    {
        END: "compile_section",
        "generate_queries": "generate_queries"
    }
)
section_builder.add_edge("compile_section", END)
section_builder_subagent = section_builder.compile()


# --- TOP LEVEL COMPONENTS ---

def parallelize_section_writing(state: ReportState):
    sends = []
    for s in state["sections"]:
        if s.research:
            sends.append(Send("section_builder_with_web_search", {
                "section": s,
                "revision_number": 0,
                "critique": ""
            }))
    return sends

def format_completed_sections_node(state: ReportState):
    """Formats sections. Renamed to avoid shadowing the utils import."""
    print('--- Formatting Completed Sections ---')
    completed_sections = state.get("completed_sections", [])
    completed_report_sections = format_sections(completed_sections)
    return {"report_sections_from_research": completed_report_sections}

def generate_executive_summary(state: ReportState):
    print("--- Generating Executive Summary ---")
    llm = get_llm()
    formatted_sections = state.get("report_sections_from_research", "")
    
    system_instructions = EXECUTIVE_SUMMARY_PROMPT.format(
        completed_sections=formatted_sections
    )
    
    summary_content = llm.invoke([
        SystemMessage(content=system_instructions),
        HumanMessage(content="Write the executive summary.")
    ])
    
    # We overwrite the report_sections_from_research with the summary
    # to avoid context stuffing in final section writers.
    return {"report_sections_from_research": summary_content.content}

def parallelize_final_section_writing(state: ReportState):
    sends = []
    for s in state["sections"]:
        if not s.research:
            sends.append(Send("write_final_sections", {
                "section": s, 
                "report_sections_from_research": state["report_sections_from_research"]
            }))
    return sends

def write_final_sections(state: SectionState):
    section = state["section"]
    executive_summary = state["report_sections_from_research"]
    print(f'--- Writing Final Section: {section.name} ---')
    
    llm = get_llm()
    system_instructions = FINAL_SECTION_WRITER_PROMPT.format(
        section_title=section.name,
        section_topic=section.description,
        context=executive_summary
    )
    
    section_content = llm.invoke([
        SystemMessage(content=system_instructions),
        HumanMessage(content="Craft a report section based on the summary context.")
    ])
    
    section.content = section_content.content
    return {"completed_sections": [section]}

def compile_final_report(state: ReportState):
    print('--- Compiling Final Report ---')
    sections = state["sections"]
    completed_sections = {s.name: s.content for s in state.get("completed_sections", [])}
    
    # Preserve order and merge
    for section in sections:
        if section.name in completed_sections:
            section.content = completed_sections[section.name]
            
    all_sections = "\n\n".join([f"## {s.name}\n\n{s.content}" for s in sections])
    
    # Escape robustly using Regex
    formatted_sections = escape_markdown_dollars(all_sections)
    
    print('--- Compiling Final Report Done ---')
    return {"final_report": formatted_sections}

# --- MAIN GRAPH ---

builder = StateGraph(ReportState, input=ReportStateInput, output=ReportStateOutput)

builder.add_node("generate_report_plan", generate_report_plan)
builder.add_node("section_builder_with_web_search", section_builder_subagent)
builder.add_node("format_completed_sections_node", format_completed_sections_node)
builder.add_node("generate_executive_summary", generate_executive_summary)
builder.add_node("write_final_sections", write_final_sections)
builder.add_node("compile_final_report", compile_final_report)

builder.add_edge(START, "generate_report_plan")

# Fan out
builder.add_conditional_edges(
    "generate_report_plan",
    parallelize_section_writing,
    ["section_builder_with_web_search"]
)

# Fan in formatting
builder.add_edge("section_builder_with_web_search", "format_completed_sections_node")

# Summarize for intro/outro
builder.add_edge("format_completed_sections_node", "generate_executive_summary")

# Fan out intro/outro
builder.add_conditional_edges(
    "generate_executive_summary",
    parallelize_final_section_writing,
    ["write_final_sections"]
)

# Fan in final format
builder.add_edge("write_final_sections", "compile_final_report")
builder.add_edge("compile_final_report", END)

reporter_agent = builder.compile()
