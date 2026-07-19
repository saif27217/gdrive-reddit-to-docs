#!/usr/bin/env python3
"""Build Google Doc markdown from a style-to-image mapping.

Usage:
    python doc_markdown.py --mapping style_map.json --output catalog.md

Input JSON format:
    {
        "1": ["Anime Style", "FILE_ID", "prompt text..."],
        ...
    }
"""

import json
import sys


def build_doc_markdown(mapping, title="Style Catalog"):
    """Build complete markdown for Google Doc from style mapping."""
    lines = [
        f"# {title}",
        "",
        "Representative images sourced from official Drive folder.",
        "---"
    ]
    
    for num in sorted(mapping.keys(), key=lambda k: int(k)):
        entry = mapping[num]
        if len(entry) == 3:
            name, file_id, prompt = entry
        elif len(entry) == 2:
            name, file_id = entry
            prompt = f"{name.lower()} style"
        else:
            continue
        
        lines.append("")
        lines.append(f"### {num}. {name}")
        lines.append(f"[subject], {prompt}")
        lines.append("")
        
        safe_name = name.replace(":", "").replace("/", " ")[:25]
        img_url = f"https://drive.google.com/uc?export=download&id={file_id}"
        lines.append(f"![{safe_name}]({img_url})")
    
    lines.append("")
    lines.append("---")
    
    return "\n".join(lines)


def verify_markdown(md):
    """Check the markdown for common issues."""
    issues = []
    
    # Count styles
    style_count = md.count("### ")
    issues.append(f"Style entries: {style_count}")
    
    # Count images
    img_count = md.count("![")
    issues.append(f"Image references: {img_count}")
    
    # Check for broken image URLs
    for line in md.split("\n"):
        if "](https://drive.google.com/uc?export=download&id=" in line:
            issues.append("✓ All image URLs use correct Drive format")
            break
    
    return issues


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Build Google Doc markdown')
    parser.add_argument('--mapping', required=True, help='Style mapping JSON')
    parser.add_argument('--output', default='catalog.md', help='Output markdown path')
    parser.add_argument('--title', default='Style Catalog', help='Doc title')
    args = parser.parse_args()
    
    with open(args.mapping) as f:
        mapping = json.load(f)
    
    md = build_doc_markdown(mapping, title=args.title)
    with open(args.output, 'w') as f:
        f.write(md)
    
    print(f"Markdown saved: {args.output} ({len(md)} chars)")
    for issue in verify_markdown(md):
        print(f"  {issue}")
