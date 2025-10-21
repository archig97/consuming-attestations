#!/usr/bin/env python3
"""
GitHub Predicate Type Extractor
Extracts all unique predicateType values from GitHub search results
"""

import json
import base64
import requests
from collections import defaultdict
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

def load_search_results(filename="predicate_search_results.json"):
    """Load the GitHub search results JSON file"""
    with open(filename, 'r') as f:
        return json.load(f)

def fetch_file_content(api_url):
    """Fetch and decode file content from GitHub API"""
    try:
        response = requests.get(api_url, headers=HEADERS)
        response.raise_for_status()
        
        data = response.json()
        
        # Decode base64 content
        if 'content' in data:
            content = base64.b64decode(data['content']).decode('utf-8')
            return json.loads(content)
        
        return None
    except Exception as e:
        print(f"Error fetching {api_url}: {e}")
        return None

def extract_predicate_types(data, path=""):
    """Recursively extract predicateType values from nested JSON"""
    predicate_types = []
    
    if isinstance(data, dict):
        for key, value in data.items():
            current_path = f"{path}.{key}" if path else key
            
            if key == "predicateType":
                # Handle both string and complex predicateType values
                if isinstance(value, str):
                    predicate_types.append(value)
                elif isinstance(value, dict):
                    # Convert dict to JSON string for consistent handling
                    predicate_types.append(json.dumps(value, sort_keys=True))
                else:
                    predicate_types.append(str(value))
            elif isinstance(value, (dict, list)):
                predicate_types.extend(extract_predicate_types(value, current_path))
    
    elif isinstance(data, list):
        for i, item in enumerate(data):
            current_path = f"{path}[{i}]"
            predicate_types.extend(extract_predicate_types(item, current_path))
    
    return predicate_types

def main():
    print("=" * 80)
    print("GitHub Predicate Type Extractor")
    print("=" * 80)
    
    # Load search results
    print("\n[1/4] Loading search results...")
    search_results = load_search_results()
    total_files = len(search_results['items'])
    print(f"Found {total_files} files to process")
    
    # Track results
    all_predicate_types = defaultdict(list)  # {predicateType: [repo_names]}
    processed = 0
    errors = 0
    
    print(f"\n[2/4] Fetching and parsing files...")
    print("This may take a few minutes due to API rate limits...\n")
    
    for i, item in enumerate(search_results['items'], 1):
        repo_name = item['repository']['full_name']
        file_path = item['path']
        api_url = item['url']
        
        print(f"[{i}/{total_files}] Processing: {repo_name}/{file_path}")
        
        # Fetch file content
        content = fetch_file_content(api_url)
        
        if content:
            # Extract predicate types
            types = extract_predicate_types(content)
            
            if types:
                for pred_type in types:
                    all_predicate_types[pred_type].append(f"{repo_name}/{file_path}")
                print(f"  ✓ Found {len(types)} predicate type(s)")
                processed += 1
            else:
                print(f"  ⚠ No predicateType found")
        else:
            print(f"  ✗ Failed to fetch/parse")
            errors += 1
        
        # Rate limiting - be nice to GitHub API
        time.sleep(0.5)
    
    # Display results
    print("\n" + "=" * 80)
    print(f"[3/4] Processing Complete!")
    print("=" * 80)
    print(f"Files processed: {processed}/{total_files}")
    print(f"Errors: {errors}")
    print(f"Unique predicate types found: {len(all_predicate_types)}")
    
    # Show unique predicate types
    print("\n" + "=" * 80)
    print("[4/4] Unique Predicate Types Found:")
    print("=" * 80)
    
    for i, (pred_type, repos) in enumerate(sorted(all_predicate_types.items()), 1):
        print(f"\n{i}. {pred_type}")
        print(f"   Found in {len(repos)} file(s)")
        print(f"   Example: {repos[0]}")
    
    # Save results
    output_file = "predicate_types_summary.json"
    with open(output_file, 'w') as f:
        json.dump({
            "unique_predicate_types": list(all_predicate_types.keys()),
            "details": {
                pred_type: {
                    "count": len(repos),
                    "examples": repos[:5]  # First 5 examples
                }
                for pred_type, repos in all_predicate_types.items()
            },
            "statistics": {
                "total_files_processed": processed,
                "total_files_searched": total_files,
                "errors": errors,
                "unique_types": len(all_predicate_types)
            }
        }, f, indent=2)
    
    print(f"\n✓ Results saved to: {output_file}")
    print("\n" + "=" * 80)

if __name__ == "__main__":
    main()