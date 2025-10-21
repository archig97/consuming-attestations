#!/usr/bin/env python3
"""
GitHub Paginated Search for Predicate Types
Fetches up to 500 search results from GitHub API with pagination
"""

import requests
import json
import time

from dotenv import load_dotenv
import os

load_dotenv()  # load .env file into environment



# Configuration
GITHUB_TOKEN =  os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

# Search parameters
SEARCH_QUERY = "predicateType language:json"
MAX_RESULTS = 500  # Maximum you want (API allows up to 1000)
PER_PAGE = 100     # Maximum per page (GitHub limit)

def search_github_code(query, page=1, per_page=100):
    """
    Search GitHub code with pagination
    
    Args:
        query: Search query string
        page: Page number (1-indexed)
        per_page: Results per page (max 100)
    
    Returns:
        Dictionary with search results
    """
    url = "https://api.github.com/search/code"
    params = {
        "q": query,
        "page": page,
        "per_page": per_page
    }
    
    try:
        response = requests.get(url, headers=HEADERS, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching page {page}: {e}")
        return None

def fetch_all_results(query, max_results=500):
    """
    Fetch multiple pages of search results
    
    Args:
        query: Search query string
        max_results: Maximum number of results to fetch
    
    Returns:
        Dictionary with all combined results
    """
    all_items = []
    total_count = 0
    page = 1
    per_page = min(PER_PAGE, max_results)
    
    print(f"Fetching up to {max_results} results...")
    print("=" * 80)
    
    while len(all_items) < max_results:
        print(f"\nFetching page {page} (items {len(all_items)+1}-{len(all_items)+per_page})...")
        
        result = search_github_code(query, page=page, per_page=per_page)
        
        if not result:
            print("Failed to fetch results. Stopping.")
            break
        
        # Store total count from first page
        if page == 1:
            total_count = result.get('total_count', 0)
            print(f"Total items available: {total_count}")
            print(f"Will fetch: {min(max_results, total_count)} items")
        
        items = result.get('items', [])
        
        if not items:
            print("No more items found. Stopping.")
            break
        
        all_items.extend(items)
        print(f"✓ Retrieved {len(items)} items (total: {len(all_items)})")
        
        # Check if we've reached the end
        if len(all_items) >= max_results:
            all_items = all_items[:max_results]
            print(f"\n✓ Reached target of {max_results} results")
            break
        
        if len(all_items) >= total_count:
            print(f"\n✓ Retrieved all {total_count} available results")
            break
        
        # GitHub API rate limiting - sleep between requests
        # Authenticated requests: 30 searches per minute
        time.sleep(2)  # Be nice to the API
        
        page += 1
    
    return {
        "total_count": total_count,
        "incomplete_results": False,
        "items": all_items
    }

def save_results(results, filename="predicate_search_results.json"):
    """Save search results to JSON file"""
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n✓ Saved {len(results['items'])} results to: {filename}")

def main():
    print("=" * 80)
    print("GitHub Paginated Search for Predicate Types")
    print("=" * 80)
    
    # Validate token
    if GITHUB_TOKEN == "YOUR_GITHUB_TOKEN_HERE":
        print("\n✗ Error: Please set your GitHub token in the script!")
        print("Update the GITHUB_TOKEN variable at the top of the script.")
        return
    
    # Fetch results
    print(f"\nSearch query: {SEARCH_QUERY}")
    print(f"Target: {MAX_RESULTS} results\n")
    
    results = fetch_all_results(SEARCH_QUERY, max_results=MAX_RESULTS)
    
    if not results or not results['items']:
        print("\n✗ No results found.")
        return
    
    # Save results
    print("\n" + "=" * 80)
    print("Search Complete!")
    print("=" * 80)
    save_results(results)
    
    print("\nSummary:")
    print(f"  • Total available: {results['total_count']}")
    print(f"  • Retrieved: {len(results['items'])}")
    print(f"  • Unique repositories: {len(set(item['repository']['full_name'] for item in results['items']))}")
    
    print("\n" + "=" * 80)
    print("\nNext steps:")
    print("  1. Run the extractor script with this new data")
    print("  2. Run the visualizer to see the results")
    print("=" * 80)

if __name__ == "__main__":
    main()