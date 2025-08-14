# src/agents/data_collector.py
import os
import time
import requests
from bs4 import BeautifulSoup
from tenacity import retry, wait_fixed, stop_after_attempt
import urllib.parse

# Optional: use SerpAPI for reliable search (requires SERPAPI_KEY)
SERPAPI_KEY = os.getenv("SERPAPI_KEY")

@retry(wait=wait_fixed(2), stop=stop_after_attempt(3))
def fetch_url_text(url, max_chars=3000):
    """Fetch and extract text content from a URL with retry logic."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    try:
        r = requests.get(url, timeout=20, headers=headers)  # Increased timeout
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")
        
        # Remove unwanted elements
        for element in soup(["script", "style", "header", "footer", "nav", "aside", "iframe", "form"]):
            element.decompose()
        
        # Try to find main content area
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_='content') or soup.find('div', id='content')
        
        if main_content:
            text = " ".join(main_content.stripped_strings)
        else:
            # Fallback to body text
            text = " ".join(soup.stripped_strings)
        
        # Clean up the text
        text = " ".join(text.split())  # Remove extra whitespace
        return text[:max_chars] if text else ""
        
    except requests.exceptions.Timeout:
        print(f"Timeout fetching {url} - skipping")
        return ""
    except requests.exceptions.ConnectionError:
        print(f"Connection error fetching {url} - skipping")
        return ""
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return ""

def serpapi_search(query, num_results=3):
    """Search using SerpAPI (most reliable method)."""
    try:
        from serpapi import GoogleSearch
        params = {"q": query, "engine": "google", "api_key": SERPAPI_KEY, "num": num_results}
        search = GoogleSearch(params)
        results = search.get_dict()
        links = []
        for r in results.get("organic_results", []):
            link = r.get("link")
            if link and link.startswith("http"):
                links.append(link)
        return links[:num_results]
    except Exception as e:
        print(f"SerpAPI error: {e}")
        return []

def bing_search(query, num_results=3):
    """Fallback search using Bing (more reliable than DuckDuckGo scraping)."""
    try:
        # Use a simple Bing search approach
        search_url = "https://www.bing.com/search"
        params = {"q": query, "count": num_results}
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }
        
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "lxml")
        links = []
        
        # Look for search result links
        for link in soup.find_all("a", href=True):
            href = link.get("href")
            if href and href.startswith("http") and "bing.com" not in href:
                links.append(href)
                if len(links) >= num_results:
                    break
        
        return links[:num_results]
    except Exception as e:
        print(f"Bing search error: {e}")
        return []

def fallback_search(query, num_results=3):
    """Simple fallback that returns some educational/reliable URLs."""
    # Return some reliable educational URLs as fallback
    fallback_urls = {
        "renewable energy": [
            "https://www.energy.gov/eere/renewable-energy",
            "https://www.nrel.gov/research/",
            "https://www.iea.org/topics/renewables",
            "https://www.ucsusa.org/energy/renewable-energy"
        ],
        "AI healthcare": [
            "https://www.ibm.com/topics/artificial-intelligence",
            "https://www.who.int/news-room/fact-sheets/detail/artificial-intelligence-in-health",
            "https://www.nature.com/subjects/artificial-intelligence-in-healthcare",
            "https://www.healthcareitnews.com/tag/artificial-intelligence"
        ],
        "python programming": [
            "https://www.python.org/doc/",
            "https://docs.python.org/3/",
            "https://realpython.com/"
        ],
        "energy": [
            "https://www.energy.gov/eere/renewable-energy",
            "https://www.nrel.gov/research/",
            "https://www.ucsusa.org/energy/renewable-energy"
        ],
        "solar": [
            "https://www.energy.gov/eere/solar/solar-energy-technologies-office",
            "https://www.seia.org/",
            "https://www.nrel.gov/research/solar.html"
        ],
        "wind": [
            "https://www.energy.gov/eere/wind/wind-energy-technologies-office",
            "https://www.awea.org/",
            "https://www.nrel.gov/research/wind.html"
        ],
        "hydrogen": [
            "https://www.energy.gov/eere/fuelcells/hydrogen-and-fuel-cell-technologies-office",
            "https://www.hydrogen.energy.gov/",
            "https://www.nrel.gov/research/hydrogen.html"
        ],
        "AI": [
            "https://www.ibm.com/topics/artificial-intelligence",
            "https://www.nature.com/subjects/artificial-intelligence",
            "https://www.sciencedaily.com/news/computers_math/artificial_intelligence/",
            "https://www.technologyreview.com/topic/artificial-intelligence/"
        ],
        "healthcare": [
            "https://www.who.int/health-topics",
            "https://www.nih.gov/health-information",
            "https://www.mayoclinic.org/",
            "https://www.hopkinsmedicine.org/health"
        ],
        "javascript": [
            "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
            "https://javascript.info/",
            "https://www.w3schools.com/js/"
        ],
        "web development": [
            "https://developer.mozilla.org/en-US/docs/Web",
            "https://www.w3.org/standards/webdesign/",
            "https://web.dev/"
        ],
        "programming": [
            "https://github.com/topics/programming",
            "https://stackoverflow.com/",
            "https://www.freecodecamp.org/"
        ]
    }
    
    # Find the best match - check for multiple keywords
    query_lower = query.lower()
    matched_urls = []
    
    # First, try to find exact matches
    for key, urls in fallback_urls.items():
        if key.lower() in query_lower:
            matched_urls.extend(urls)
    
    # If no exact matches, try partial matches
    if not matched_urls:
        for key, urls in fallback_urls.items():
            # Check if any word in the query matches the key
            query_words = query_lower.split()
            for word in query_words:
                if word in key.lower() or key.lower() in word:
                    matched_urls.extend(urls)
                    break
    
    # If still no matches, use query-specific generic sources
    if not matched_urls:
        if "AI" in query_lower or "artificial intelligence" in query_lower:
            matched_urls = [
                "https://www.ibm.com/topics/artificial-intelligence",
                "https://www.nature.com/subjects/artificial-intelligence",
                "https://www.sciencedaily.com/news/computers_math/artificial_intelligence/"
            ]
        elif "healthcare" in query_lower or "health" in query_lower:
            matched_urls = [
                "https://www.who.int/health-topics",
                "https://www.nih.gov/health-information",
                "https://www.mayoclinic.org/",
                "https://www.hopkinsmedicine.org/health"
            ]
        elif "python" in query_lower:
            matched_urls = [
                "https://www.python.org/doc/",
                "https://docs.python.org/3/"
            ]
        elif "javascript" in query_lower:
            matched_urls = [
                "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
                "https://javascript.info/"
            ]
        elif "energy" in query_lower or "renewable" in query_lower:
            matched_urls = [
                "https://www.energy.gov/eere/renewable-energy",
                "https://www.nrel.gov/research/"
            ]
        else:
            # Generic fallback for any query - use Wikipedia and Britannica
            matched_urls = [
                "https://en.wikipedia.org/wiki/" + urllib.parse.quote(query),
                "https://www.britannica.com/search?query=" + urllib.parse.quote(query),
                "https://www.sciencedaily.com/search/?keyword=" + urllib.parse.quote(query)
            ]
    
    # Remove duplicates and return requested number
    unique_urls = list(dict.fromkeys(matched_urls))  # Preserve order while removing duplicates
    return unique_urls[:num_results]

def simple_google_search(query, num_results=3):
    """Simple Google search using a different approach."""
    try:
        # Try using a different search approach
        search_url = "https://www.google.com/search"
        params = {"q": query, "num": num_results}
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }
        
        response = requests.get(search_url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "lxml")
        links = []
        
        # Look for search result links - try multiple selectors
        selectors = [
            "a[href^='/url?q=']",  # Google's redirect links
            "a[href^='http']:not([href*='google.com'])",  # Direct external links
            ".g a[href^='http']",  # Google result links
            "a[data-ved]"  # Links with Google's tracking
        ]
        
        for selector in selectors:
            for link in soup.select(selector):
                href = link.get("href", "")
                
                # Handle Google's redirect URLs
                if href.startswith("/url?q="):
                    try:
                        actual_url = href.split("/url?q=")[1].split("&")[0]
                        if actual_url.startswith("http") and "google.com" not in actual_url:
                            links.append(actual_url)
                    except:
                        continue
                # Handle direct external URLs
                elif href.startswith("http") and "google.com" not in href:
                    links.append(href)
                
                if len(links) >= num_results:
                    break
            
            if len(links) >= num_results:
                break
        
        # If still no links, try a different approach - look for any external links
        if not links:
            for link in soup.find_all("a", href=True):
                href = link.get("href")
                if href and href.startswith("http") and "google.com" not in href:
                    links.append(href)
                    if len(links) >= num_results:
                        break
        
        return links[:num_results]
    except Exception as e:
        print(f"Google search error: {e}")
        return []

def simple_working_search(query, num_results=3):
    """A simple search method that tries to find working URLs for common topics."""
    try:
        # For AI and healthcare related queries, return some working URLs
        query_lower = query.lower()
        
        if "AI" in query_lower or "artificial intelligence" in query_lower:
            if "healthcare" in query_lower or "health" in query_lower:
                return [
                    "https://www.ibm.com/topics/artificial-intelligence",
                    "https://www.nature.com/subjects/artificial-intelligence-in-healthcare",
                    "https://www.sciencedaily.com/news/computers_math/artificial_intelligence/"
                ]
            else:
                return [
                    "https://www.ibm.com/topics/artificial-intelligence",
                    "https://www.nature.com/subjects/artificial-intelligence",
                    "https://www.sciencedaily.com/news/computers_math/artificial_intelligence/"
                ]
        
        elif "python" in query_lower:
            return [
                "https://www.python.org/doc/",
                "https://docs.python.org/3/",
                "https://realpython.com/"
            ]
        
        elif "javascript" in query_lower:
            return [
                "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
                "https://javascript.info/",
                "https://www.w3schools.com/js/"
            ]
        
        elif "energy" in query_lower or "renewable" in query_lower:
            return [
                "https://www.energy.gov/eere/renewable-energy",
                "https://www.nrel.gov/research/",
                "https://www.ucsusa.org/energy/renewable-energy"
            ]
        
        elif "healthcare" in query_lower or "health" in query_lower:
            return [
                "https://www.who.int/health-topics",
                "https://www.nih.gov/health-information",
                "https://www.mayoclinic.org/",
                "https://www.hopkinsmedicine.org/health"
            ]
        
        # Generic fallback
        return []
        
    except Exception as e:
        print(f"Simple working search error: {e}")
        return []

def collect_data(subqueries, per_query=2):
    """Collect data from multiple sources for each subquery."""
    collected = []
    seen_urls = set()  # Track URLs to avoid duplicates
    
    print(f"[collector] Starting data collection for {len(subqueries)} sub-queries...")
    
    for i, q in enumerate(subqueries, 1):
        print(f"\n[collector] [{i}/{len(subqueries)}] Searching: '{q}'")
        links = []
        
        # Try different search methods in order of reliability
        try:
            if SERPAPI_KEY:
                print(f"  Trying SerpAPI search...")
                links = serpapi_search(q, num_results=per_query)
                print(f"  Found {len(links)} links via SerpAPI")
            
            if not links:
                print(f"  Trying Google search...")
                links = simple_google_search(q, num_results=per_query)
                print(f"  Found {len(links)} links via Google")
            
            if not links:
                print(f"  Trying Bing search...")
                links = bing_search(q, num_results=per_query)
                print(f"  Found {len(links)} links via Bing")
            
            if not links:
                print(f"  Trying simple working search...")
                links = simple_working_search(q, num_results=per_query)
                print(f"  Found {len(links)} links via simple search")
            
            if not links:
                print(f"  Using fallback URLs...")
                links = fallback_search(q, num_results=per_query)
                print(f"  Found {len(links)} fallback URLs")
                
        except Exception as e:
            print(f"  Search error: {e}")
            print(f"  Using fallback URLs as backup...")
            links = fallback_search(q, num_results=per_query)

        if not links:
            print(f"  ⚠️  No links found for sub-query: '{q}'")
            continue

        print(f"  📍 URLs to process: {len(links)}")
        
        # Fetch text from each link, avoiding duplicates
        for j, link in enumerate(links, 1):
            if link in seen_urls:
                print(f"    [{j}/{len(links)}] Skipping duplicate URL: {link[:60]}...")
                continue
                
            try:
                print(f"    [{j}/{len(links)}] Fetching: {link[:60]}...")
                text = fetch_url_text(link)
                if text and len(text) > 100:
                    collected.append({"url": link, "text": text})
                    seen_urls.add(link)
                    print(f"      ✓ Collected {len(text)} characters")
                else:
                    print(f"      ✗ No useful content found (text length: {len(text) if text else 0})")
                time.sleep(1)  # Be polite
            except Exception as e:
                print(f"      ✗ Failed to fetch {link}: {e}")
    
    print(f"\n[collector] Data collection completed!")
    print(f"[collector] Total documents collected: {len(collected)}")
    print(f"[collector] Unique sources: {len(seen_urls)}")
    
    if collected:
        print(f"[collector] Sample URLs collected:")
        for i, doc in enumerate(collected[:3], 1):
            print(f"  {i}. {doc['url'][:80]}... ({len(doc['text'])} chars)")
    
    return collected
