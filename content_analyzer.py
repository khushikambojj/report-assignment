# src/agents/content_analyzer.py
import os

def build_context(collected):
    """Combine collected content but keep it within token/char limits."""
    snippets = []
    for item in collected:
        # Limit each source to 1200 chars to stay within context limits
        snippets.append(f"Source: {item['url']}\n{item['text'][:1200]}")
    combined = "\n\n".join(snippets)
    return combined

def analyze_content(collected_data, main_query):
    """Analyze collected content and generate a research report."""
    
    # Try to use Groq API if available
    groq_api_key = os.getenv("GROQ_API_KEY")
    
    if groq_api_key:
        try:
            from groq import Groq
            client = Groq(api_key=groq_api_key)
            
            context = build_context(collected_data)
            prompt = f"""
You are an expert research writer. Using the collected content below, create a professional research report (300-500 words) about:
"{main_query}"

Requirements:
- Include a short introduction, 2-3 sections with headings, and a conclusion with 2 key insights.
- Keep language formal and concise.
- Synthesize information from multiple sources, don't just list facts.
- Structure with clear headings like "Introduction", "Key Findings", "Challenges", "Conclusion".

Collected content (do not include the full source text; synthesize):
{context}
"""
            
            completion = client.chat.completions.create(
                model="llama3-8b-8192",
                messages=[{"role":"user","content":prompt}],
                temperature=0.2,
                max_tokens=800
            )
            
            return completion.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Groq API error: {e}")
            print("Falling back to manual content synthesis...")
            return synthesize_content_manually(collected_data, main_query)
    else:
        print("No GROQ_API_KEY found. Using manual content synthesis...")
        return synthesize_content_manually(collected_data, main_query)

def synthesize_content_manually(collected_data, main_query):
    """Manually synthesize content when LLM is not available."""
    
    if not collected_data:
        return f"No data available to analyze for: {main_query}"
    
    # Extract key information from each source
    summaries = []
    for i, item in enumerate(collected_data, 1):
        text = item['text'][:800]  # Limit each source summary
        # Create a simple summary by taking first few sentences
        sentences = text.split('.')[:3]
        summary = '. '.join(sentences) + '.'
        summaries.append(f"Source {i}: {summary}")
    
    # Create a structured report manually
    report = f"""# Research Report: {main_query}

## Introduction
This report synthesizes information from {len(collected_data)} sources to provide insights on {main_query}.

## Key Findings
{chr(10).join(summaries[:2])}

## Additional Insights
{chr(10).join(summaries[2:]) if len(summaries) > 2 else "Limited additional information available."}

## Conclusion
Based on the collected data, {main_query} presents both opportunities and challenges. Further research with additional sources would provide more comprehensive insights.

---
Sources: {', '.join([item['url'] for item in collected_data])}
"""
    
    return report
