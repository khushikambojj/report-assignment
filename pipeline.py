# src/pipeline.py
from agents.query_processor import generate_subqueries
from agents.data_collector import collect_data
from agents.content_analyzer import analyze_content
from agents.report_generator import generate_pdf
import urllib.parse

def main():
    main_query = input("Enter your research query: ").strip()
    if not main_query:
        print("Please enter a non-empty query.")
        return

    print("\n[1] Generating sub-queries...")
    subs = generate_subqueries(main_query, n_sub=4)
    print("Sub-queries:", subs)

    print("\n[2] Collecting data...")
    collected = collect_data(subs, per_query=2)

    if not collected:
        print("No data collected — check network, search API key, or try a simpler query.")
        return

    print("\n[3] Analyzing & summarizing...")
    report_text = analyze_content(collected, main_query)

    # safe filename
    fname = f"sample_outputs/{urllib.parse.quote_plus(main_query)[:100]}.pdf"
    print("\n[4] Generating PDF...")
    generate_pdf(report_text, filename=fname, title=main_query)
    print("Done. Check the PDF in sample_outputs/")

if __name__ == "__main__":
    main()
