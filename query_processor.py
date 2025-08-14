# src/agents/query_processor.py
import os

def generate_subqueries(main_query, n_sub=4):
    """
    Generate focused sub-queries for research.
    Tries to use Groq API if available, otherwise uses intelligent fallback.
    """
    # Try to use Groq API if available
    groq_api_key = os.getenv("GROQ_API_KEY")
    
    if groq_api_key:
        try:
            from groq import Groq
            client = Groq(api_key=groq_api_key)
            
            prompt = f"""Generate exactly {n_sub} concise sub-queries for research on "{main_query}".

Requirements:
- Each sub-query should be 3-6 words maximum
- Focus on different aspects: overview, benefits, challenges, applications, future trends
- Output ONLY the sub-queries, one per line, no explanations or extra text
- Make them specific and researchable

Example format:
AI applications in medical diagnosis
Machine learning in patient care
Ethical considerations of healthcare AI
Future prospects of AI in healthcare

Now generate {n_sub} sub-queries for "{main_query}":"""
            
            completion = client.chat.completions.create(
                model="llama3-8b-8192",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=150
            )
            
            text = completion.choices[0].message.content.strip()
            lines = [l.strip("-• ") for l in text.splitlines() if l.strip() and not l.startswith(('Here are', 'Example', 'Requirements', 'Now generate'))]
            
            # Clean and validate the lines
            clean_lines = []
            for line in lines:
                line = line.strip()
                if line and len(line) < 50 and not line.startswith(('Here are', 'Example', 'Requirements', 'Now generate')):
                    clean_lines.append(line)
            
            # If we don't have enough clean lines, use fallback
            if len(clean_lines) < n_sub:
                print(f"LLM returned {len(clean_lines)} valid sub-queries, using fallback for remaining")
                clean_lines += generate_fallback_subqueries(main_query, n_sub - len(clean_lines))
            
            return clean_lines[:n_sub]
            
        except Exception as e:
            print(f"Groq API error: {e}")
            print("Falling back to heuristic sub-query generation...")
            return generate_fallback_subqueries(main_query, n_sub)
    else:
        print("No GROQ_API_KEY found. Using heuristic sub-query generation...")
        return generate_fallback_subqueries(main_query, n_sub)

def generate_fallback_subqueries(main_query, n_sub=4):
    """Generate intelligent fallback sub-queries based on common research patterns."""
    
    # Common research patterns for different types of queries
    patterns = {
        "energy": ["overview and basics", "benefits and advantages", "challenges and limitations", "future developments"],
        "healthcare": ["current applications", "benefits and improvements", "ethical considerations", "future prospects"],
        "technology": ["current state", "advantages and benefits", "challenges and risks", "future trends"],
        "education": ["current methods", "benefits and effectiveness", "challenges and limitations", "innovations and trends"],
        "business": ["current practices", "benefits and advantages", "challenges and risks", "future opportunities"],
        "environment": ["current status", "benefits and importance", "challenges and threats", "conservation efforts"]
    }
    
    # Find the best matching pattern
    query_lower = main_query.lower()
    selected_pattern = None
    
    for key, pattern in patterns.items():
        if key in query_lower:
            selected_pattern = pattern
            break
    
    if selected_pattern:
        return [f"{main_query} - {aspect}" for aspect in selected_pattern[:n_sub]]
    
    # Generic fallback for any query
    generic_patterns = [
        "overview and basics",
        "benefits and advantages", 
        "challenges and limitations",
        "current applications",
        "future trends and developments"
    ]
    
    return [f"{main_query} - {aspect}" for aspect in generic_patterns[:n_sub]]
