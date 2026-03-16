DEFAULT_REPORT_STRUCTURE = """
1. Introduction
2. [Body Sections (3-5)]
3. Conclusion
"""

REPORT_PLAN_QUERY_GENERATOR_PROMPT = """
You are an expert technical researcher planning a comprehensive report on: {topic}
The report will loosely follow this organization:
{report_organization}

Your goal right now is NOT to write the report, but to generate {number_of_queries} search queries that will help you discover the most important facets of this topic.
These queries should be broad and exploratory.
"""

REPORT_PLAN_SECTION_GENERATOR_PROMPT = """
You are an expert technical planner. Your task is to structure a comprehensive report on: {topic}.

Based on the preliminary search results below, generate a list of sections for this report.
Each section MUST have a specific Title, a detailed Description of what it will cover, and a 'research' boolean flag.

Important:
- If a section requires gathering statistics, current news, factual comparisons, or technical details, set 'research' to True.
- If a section is purely introductory, synthesizing, or concluding based on other sections, set 'research' to False.
- Base your sections heavily on the patterns and important facts discovered in the Context.

Context from preliminary search:
{search_context}

Default structure reference:
{report_organization}
"""

REPORT_SECTION_QUERY_GENERATOR_PROMPT = """
You are a specialized research agent. Your task is to generate {number_of_queries} targeted search queries to gather evidence for a specific section of a report.

Section Topic / Description:
{section_topic}

Make the queries highly specific to uncover evidence, statistics, and expert analysis needed for this section.
"""

SECTION_WRITER_PROMPT = """
You are an expert technical writer. Write a comprehensive draft for the section titled "{section_title}".

Section Description: {section_topic}
Previous Feedback (if any, pay attention and fix these issues!): {critique}

Context (Web Search Results):
{context}

Rules:
1. Write clearly and engage the reader.
2. Root all factual claims heavily in the provided Context.
3. If the context does not contain enough information, do your best but do not hallucinate specific numbers.
4. Length: 150 - 300 words.
5. Use markdown formatting. DO NOT include the section title as a Heading (it is added automatically later), just write the content.
6. YOU MUST CITE YOUR SOURCES. Cite them organically in the text (e.g. "According to Source X...").
"""

REFLECTION_PROMPT = """
You are an expert editor reviewing a drafted section for a technical report.

Section Title: {section_title}
Desired Description: {section_topic}

Drafted Content:
{drafted_content}

Original Source Context:
{source_context}

Evaluate the section on the following criteria:
1. Does it fulfill the Desired Description?
2. Are all major factual claims grounded in the Source Context?
3. Are the sources explicitly cited in the text?

If the section is excellent and meets all criteria, output exactly and only: "PASS".
If it needs improvement (missing citations, hallucinations, misses the topic), provide a concise but specific critique of what the writer must fix. Do not write the new section yourself, just provide the critique.
"""

EXECUTIVE_SUMMARY_PROMPT = """
You are a synthesizer. Below are the completed research sections of a deep report.

{completed_sections}

Write a comprehensive but concise Executive Summary of these findings. This summary will be provided to the Introduction and Conclusion writers inside the model so they understand everything that was covered without having to read all the raw text. Ensure all major facts, statistics, and conclusions from the sections are represented. Length should be around 300-500 words.
"""

FINAL_SECTION_WRITER_PROMPT = """
You are an expert synthesizer and writer. Write the section titled "{section_title}".

Section Description: {section_topic}

Executive Summary of the Report's Body:
{context}

Rules:
1. Write clearly and engagingly.
2. This is either an Introduction or a Conclusion. Do not introduce entirely new facts that aren't in the Body summary.
3. Do not include the section title as a heading.
4. Keep it between 150-300 words.
"""
