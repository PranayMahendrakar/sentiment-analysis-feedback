#!/usr/bin/env python3
"""
Sentiment Analysis for Course Feedback
Author: Pranay M.

System that analyzes student feedback to identify course strengths
and weaknesses.
"""

import ollama
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.prompt import Prompt
import json
import sys

console = Console()

BANNER = """
╔═══════════════════════════════════════════════════════════════════════════════╗
║            📊 SENTIMENT ANALYSIS FOR COURSE FEEDBACK 📊                        ║
║                    Student Feedback Intelligence System                        ║
║                           Author: Pranay M.                                    ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

MODULES = {
    "1": ("Feedback Sentiment Analyzer", "sentiment", "Analyze overall sentiment"),
    "2": ("Strength Identifier", "strengths", "Identify course strengths"),
    "3": ("Weakness Detector", "weaknesses", "Detect course weaknesses"),
    "4": ("Theme Extractor", "themes", "Extract common themes"),
    "5": ("Instructor Feedback Analyzer", "instructor", "Analyze instructor feedback"),
    "6": ("Course Content Analyzer", "content", "Analyze content feedback"),
    "7": ("Suggestion Categorizer", "suggestions", "Categorize improvement suggestions"),
    "8": ("Trend Analyzer", "trends", "Analyze feedback trends over time"),
    "9": ("Comparative Analyzer", "compare", "Compare across sections/semesters"),
    "10": ("Feedback Summary Generator", "summary", "Generate actionable summary")
}

SYSTEM_PROMPTS = {
    "sentiment": """You are an expert in sentiment analysis and educational feedback.

For each feedback analysis, provide:

1. **Overall Sentiment**: Positive, negative, neutral, mixed
2. **Sentiment Score**: Rate from -1 (very negative) to +1 (very positive)
3. **Confidence Level**: How confident in the analysis
4. **Emotion Detection**: Frustration, satisfaction, confusion, enthusiasm
5. **Intensity**: Strength of expressed sentiments
6. **Key Phrases**: Most sentiment-laden phrases

Analyze student feedback objectively and comprehensively.""",

    "strengths": """You are an expert in educational feedback analysis.

For each strength identification, extract:

1. **Teaching Strengths**: What students praise about instruction
2. **Content Strengths**: Positive aspects of course material
3. **Structure Strengths**: Well-organized elements
4. **Engagement Factors**: What keeps students interested
5. **Support Strengths**: Helpful resources/support
6. **Frequency**: How often each strength is mentioned

Identify what's working well in the course.""",

    "weaknesses": """You are an expert in educational feedback analysis.

For each weakness detection, identify:

1. **Teaching Concerns**: Instructional issues raised
2. **Content Issues**: Problems with course material
3. **Pacing Issues**: Too fast/slow concerns
4. **Workload Issues**: Assignment/exam concerns
5. **Resource Gaps**: Missing support/materials
6. **Priority Ranking**: Most critical issues first

Identify areas needing improvement constructively.""",

    "themes": """You are an expert in qualitative feedback analysis.

For each theme extraction, identify:

1. **Major Themes**: Dominant topics in feedback
2. **Supporting Quotes**: Representative comments
3. **Theme Frequency**: How often each appears
4. **Theme Sentiment**: Positive/negative per theme
5. **Interconnections**: How themes relate
6. **Emerging Themes**: New or unexpected topics

Extract meaningful themes from feedback.""",

    "instructor": """You are an expert in educational feedback analysis.

For instructor-specific feedback, analyze:

1. **Teaching Effectiveness**: Clarity, engagement
2. **Communication**: Responsiveness, approachability
3. **Expertise**: Knowledge demonstration
4. **Fairness**: Grading, treatment
5. **Support**: Help outside class
6. **Specific Examples**: Concrete feedback instances

Provide constructive instructor feedback analysis.""",

    "content": """You are an expert in curriculum feedback analysis.

For course content feedback, analyze:

1. **Relevance**: Practical applicability
2. **Difficulty**: Appropriateness of level
3. **Coverage**: Topics included/missing
4. **Materials Quality**: Textbook, resources
5. **Assignments**: Project/homework feedback
6. **Assessments**: Exam/quiz feedback

Analyze feedback specific to course content.""",

    "suggestions": """You are an expert in feedback categorization.

For suggestion categorization, organize:

1. **Quick Wins**: Easy to implement
2. **Medium Effort**: Moderate changes needed
3. **Major Revisions**: Significant overhauls
4. **Category Tags**: Instruction, content, assessment, etc.
5. **Student Priority**: What students want most
6. **Feasibility**: Realistic to implement?

Categorize improvement suggestions constructively.""",

    "trends": """You are an expert in longitudinal feedback analysis.

For trend analysis, examine:

1. **Sentiment Trends**: How sentiment changes over time
2. **Recurring Issues**: Persistent problems
3. **Improvements**: Areas getting better
4. **New Concerns**: Recently emerging issues
5. **Cyclical Patterns**: Semester-specific patterns
6. **Trend Predictions**: Where things are heading

Analyze feedback trends over time.""",

    "compare": """You are an expert in comparative feedback analysis.

For comparative analysis, compare:

1. **Section Comparison**: Different sections of same course
2. **Semester Comparison**: Same course over time
3. **Instructor Comparison**: Different instructors (anonymized)
4. **Format Comparison**: Online vs in-person
5. **Significant Differences**: Notable variations
6. **Best Practices**: What works in top-rated sections

Compare feedback across different contexts.""",

    "summary": """You are an expert in creating actionable feedback summaries.

For each summary, generate:

1. **Executive Summary**: Key findings in 2-3 sentences
2. **Top Strengths**: 3-5 main positives
3. **Top Concerns**: 3-5 main issues
4. **Priority Actions**: Recommended next steps
5. **Quick Wins**: Immediate improvements
6. **Long-term Goals**: Strategic improvements

Create actionable summary for course improvement."""
}

def get_multiline_input(prompt_text):
    console.print(f"\n[cyan]{prompt_text}[/cyan]")
    console.print("[dim](Type 'END' on a new line when finished)[/dim]\n")
    lines = []
    while True:
        try:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
        except EOFError:
            break
    return '\n'.join(lines)

def query_llama(system_prompt, user_input):
    try:
        response = ollama.chat(model='llama3.2', messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_input}
        ])
        return response['message']['content']
    except Exception as e:
        return f"Error: {str(e)}\n\nMake sure Ollama is running."

def display_menu():
    console.print(BANNER, style="bold blue")
    table = Table(title="📊 Feedback Analysis Modules", show_header=True, header_style="bold magenta")
    table.add_column("Option", style="cyan", width=8)
    table.add_column("Module", style="green", width=28)
    table.add_column("Description", style="white", width=42)
    for key, (name, _, desc) in MODULES.items():
        table.add_row(key, name, desc)
    table.add_row("0", "Exit", "Exit the application")
    console.print(table)

def run_module(module_key):
    name, key, desc = MODULES[module_key]
    console.print(Panel(f"📊 {name}", style="bold green"))
    user_input = get_multiline_input(f"Enter feedback text for {name.lower()}:")
    with console.status(f"[bold green]Analyzing with {name}..."):
        response = query_llama(SYSTEM_PROMPTS[key], user_input)
    console.print(Panel(Markdown(response), title=f"📊 {name} Results", border_style="green"))

def main():
    while True:
        display_menu()
        choice = Prompt.ask("\nSelect a module", choices=["0","1","2","3","4","5","6","7","8","9","10"])
        if choice == "0":
            console.print("\n[yellow]Thank you for using the Course Feedback Analyzer![/yellow]")
            console.print("[dim]Author: Pranay M.[/dim]\n")
            break
        try:
            run_module(choice)
        except KeyboardInterrupt:
            console.print("\n[yellow]Operation cancelled.[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Error: {str(e)}[/red]")
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
