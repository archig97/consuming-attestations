#!/usr/bin/env python3
"""
Predicate Type Visualizer
Creates visualizations of predicate type distribution from the extracted data
"""

import json
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import textwrap

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)

# Types to exclude from visualization (add more as needed)
EXCLUDED_TYPES = {
    "int",
    "verb",
    "{\"type\": \"string\"}",
    "{\"description\": \"URI identifying the type of the Predicate.\", \"type\": \"string\"}",
    "float",
    "{\"id\": 3, \"type\": \"string\"}",
    "{\"description\": \"PredicateType defines which predicate type to verify. Matches cosign\\nverify-attestation options.\", \"type\": \"string\"}",
    "{\"id\": 2, \"type\": \"string\"}",
    "fips-in",
    "fips-for",
    "string",
    "number",
    "CONTAINS"
}

def load_results(filename="predicate_types_summary.json"):
    """Load the extracted predicate types summary"""
    with open(filename, 'r') as f:
        return json.load(f)

def filter_data(data):
    """Filter out excluded predicate types"""
    filtered_details = {}
    excluded_count = 0
    
    for pred_type, info in data['details'].items():
        # Check if this type should be excluded
        should_exclude = False
        
        # Check exact matches
        if pred_type.lower() in EXCLUDED_TYPES:
            should_exclude = True
        
        # Check if any excluded type is in the predicate type string
        for excluded in EXCLUDED_TYPES:
            if excluded in pred_type.lower() and len(pred_type) < 20:
                # Only exclude short strings that contain these words
                # to avoid filtering URLs like "https://slsa.dev/provenance/v1"
                should_exclude = True
                break
        
        if not should_exclude:
            filtered_details[pred_type] = info
        else:
            excluded_count += info['count']
    
    # Update statistics
    filtered_data = data.copy()
    filtered_data['details'] = filtered_details
    filtered_data['statistics'] = data['statistics'].copy()
    filtered_data['statistics']['unique_types'] = len(filtered_details)
    filtered_data['statistics']['excluded_types'] = len(data['details']) - len(filtered_details)
    filtered_data['statistics']['excluded_files'] = excluded_count
    
    return filtered_data

def shorten_url(url, max_length=60):
    """Shorten long URLs for better display"""
    if len(url) <= max_length:
        return url
    
    # Try to keep the important part (after the last /)
    parts = url.split('/')
    if len(parts) > 1:
        important = parts[-1]
        prefix = '/'.join(parts[:-1])
        if len(important) < max_length - 10:
            return prefix[:max_length-len(important)-5] + '.../' + important
    
    return url[:max_length-3] + '...'

def create_bar_chart(data, output_file="predicate_types_bar.png"):
    """Create a horizontal bar chart of predicate types"""
    details = data['details']
    
    # Sort by count
    sorted_types = sorted(details.items(), key=lambda x: x[1]['count'], reverse=True)
    
    # Prepare data
    types = [shorten_url(t[0]) for t in sorted_types]
    counts = [t[1]['count'] for t in sorted_types]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(14, max(8, len(types) * 0.5)))
    
    # Create bars with color gradient
    colors = plt.cm.viridis(range(len(types)))
    bars = ax.barh(types, counts, color=colors)
    
    # Add count labels on bars
    for i, (bar, count) in enumerate(zip(bars, counts)):
        width = bar.get_width()
        ax.text(width, bar.get_y() + bar.get_height()/2, 
                f' {count}',
                ha='left', va='center', fontsize=10, fontweight='bold')
    
    # Styling
    ax.set_xlabel('Number of Files', fontsize=12, fontweight='bold')
    ax.set_ylabel('Predicate Type', fontsize=12, fontweight='bold')
    ax.set_title('Distribution of Predicate Types in GitHub Repositories', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Invert y-axis so highest is on top
    ax.invert_yaxis()
    
    # Adjust layout
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Bar chart saved to: {output_file}")
    
    return fig

def create_pie_chart(data, output_file="predicate_types_pie.png"):
    """Create a pie chart of predicate type distribution"""
    details = data['details']
    
    # Get counts
    types_counts = [(shorten_url(t, 40), info['count']) 
                    for t, info in details.items()]
    types_counts.sort(key=lambda x: x[1], reverse=True)
    
    # Separate top types from "Others" if there are too many
    max_slices = 10
    if len(types_counts) > max_slices:
        top_types = types_counts[:max_slices]
        other_count = sum(count for _, count in types_counts[max_slices:])
        top_types.append(('Others', other_count))
        types_counts = top_types
    
    types = [t[0] for t in types_counts]
    counts = [t[1] for t in types_counts]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Create pie chart
    colors = plt.cm.Set3(range(len(types)))
    wedges, texts, autotexts = ax.pie(counts, labels=types, autopct='%1.1f%%',
                                        colors=colors, startangle=90,
                                        textprops={'fontsize': 10})
    
    # Make percentage text bold
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(10)
    
    # Equal aspect ratio ensures circular pie
    ax.axis('equal')
    
    plt.title('Predicate Type Distribution', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Pie chart saved to: {output_file}")
    
    return fig

def create_detailed_report(data, output_file="predicate_types_report.txt"):
    """Create a detailed text report"""
    details = data['details']
    stats = data['statistics']
    
    with open(output_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("PREDICATE TYPES ANALYSIS REPORT\n")
        f.write("=" * 80 + "\n\n")
        
        # Statistics
        f.write("SUMMARY STATISTICS\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total files searched:        {stats['total_files_searched']}\n")
        f.write(f"Files successfully processed: {stats['total_files_processed']}\n")
        f.write(f"Errors encountered:          {stats['errors']}\n")
        f.write(f"Unique predicate types:      {stats['unique_types']}\n")
        if 'excluded_types' in stats:
            f.write(f"Excluded types:              {stats['excluded_types']}\n")
            f.write(f"Excluded files:              {stats['excluded_files']}\n")
        f.write("\n")
        
        if 'excluded_types' in stats and stats['excluded_types'] > 0:
            f.write("EXCLUDED TYPES\n")
            f.write("-" * 80 + "\n")
            f.write("The following types were filtered out:\n")
            for excluded in sorted(EXCLUDED_TYPES):
                f.write(f"  • {excluded}\n")
            f.write("\n")
        
        # Detailed breakdown
        f.write("PREDICATE TYPES BREAKDOWN\n")
        f.write("=" * 80 + "\n\n")
        
        sorted_types = sorted(details.items(), key=lambda x: x[1]['count'], reverse=True)
        
        for i, (pred_type, info) in enumerate(sorted_types, 1):
            f.write(f"{i}. {pred_type}\n")
            f.write(f"   {'─' * 76}\n")
            f.write(f"   Found in: {info['count']} file(s)\n")
            f.write(f"   Examples:\n")
            for j, example in enumerate(info['examples'][:3], 1):
                f.write(f"      {j}. {example}\n")
            f.write("\n")
    
    print(f"✓ Detailed report saved to: {output_file}")

def create_treemap(data, output_file="predicate_types_treemap.png"):
    """Create a treemap visualization"""
    try:
        import squarify
    except ImportError:
        print("⚠ Skipping treemap - install squarify: pip install squarify")
        return None
    
    details = data['details']
    
    # Prepare data
    sorted_types = sorted(details.items(), key=lambda x: x[1]['count'], reverse=True)
    
    # Limit to top 15 for readability
    if len(sorted_types) > 15:
        top_types = sorted_types[:15]
        other_count = sum(info['count'] for _, info in sorted_types[15:])
        if other_count > 0:
            top_types.append(('Others', {'count': other_count, 'examples': []}))
        sorted_types = top_types
    
    labels = [f"{shorten_url(t[0], 30)}\n({t[1]['count']})" for t in sorted_types]
    sizes = [t[1]['count'] for t in sorted_types]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Create treemap
    colors = plt.cm.Spectral(range(len(labels)))
    squarify.plot(sizes=sizes, label=labels, color=colors, alpha=0.8, 
                  text_kwargs={'fontsize': 9, 'weight': 'bold'}, ax=ax)
    
    plt.title('Predicate Types - Treemap Visualization', 
              fontsize=14, fontweight='bold', pad=20)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Treemap saved to: {output_file}")
    
    return fig

def main():
    print("=" * 80)
    print("Predicate Type Visualizer")
    print("=" * 80)
    
    # Load data
    print("\n[1/6] Loading results...")
    try:
        data = load_results()
        original_count = len(data['details'])
        print(f"✓ Loaded {original_count} predicate types")
    except FileNotFoundError:
        print("✗ Error: predicate_types_summary.json not found!")
        print("Please run the extractor script first.")
        return
    
    # Filter data
    print("\n[2/6] Filtering excluded types...")
    filtered_data = filter_data(data)
    filtered_count = len(filtered_data['details'])
    excluded_count = original_count - filtered_count
    print(f"✓ Filtered to {filtered_count} types (excluded {excluded_count})")
    
    if filtered_count == 0:
        print("\n✗ No predicate types left after filtering!")
        print("Consider adjusting EXCLUDED_TYPES list.")
        return
    
    # Create visualizations
    print("\n[3/6] Creating bar chart...")
    create_bar_chart(filtered_data)
    
    print("\n[4/6] Creating pie chart...")
    create_pie_chart(filtered_data)
    
    print("\n[5/6] Creating detailed report...")
    create_detailed_report(filtered_data)
    
    print("\n[6/6] Creating treemap...")
    create_treemap(filtered_data)
    
    print("\n" + "=" * 80)
    print("Visualization Complete!")
    print("=" * 80)
    print("\nGenerated files:")
    print("  • predicate_types_bar.png      - Bar chart")
    print("  • predicate_types_pie.png      - Pie chart")
    print("  • predicate_types_treemap.png  - Treemap (if squarify installed)")
    print("  • predicate_types_report.txt   - Detailed text report")
    print("\n" + "=" * 80)

if __name__ == "__main__":
    main()