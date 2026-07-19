#!/usr/bin/env python3
"""List Drive folder PNGs with IDs, sorted by filename.

Usage:
    python drive_inventory.py --folder FOLDER_ID

Requires:
    Composio Google Drive connection + GOOGLEDRIVE_FIND_FILE access

Output: CSV with 'name,id' columns sorted by Pass number
"""

import csv
import sys
import json
import io

def get_all_files(folder_id, max_pages=5):
    """Use COMPOSIO_MULTI_EXECUTE_TOOL to enumerate Drive folder PNGs.
    
    This function is called from within Hermes execute_code context 
    where hermes_tools are available.
    
    Args:
        folder_id: Google Drive folder ID
        max_pages: Max pagination pages to fetch
    
    Returns:
        list of {name, id} dicts
    """
    from hermes_tools import COMPOSIO_MULTI_EXECUTE_TOOL
    
    all_files = []
    page_token = None
    
    for page in range(max_pages):
        args = {
            "folder_id": folder_id,
            "orderBy": "name_natural asc",
            "pageSize": 100,
            "fields": "nextPageToken,files(id,name)",
            "q": "mimeType='image/png' and trashed=false"
        }
        if page_token:
            args["pageToken"] = page_token
        
        result = COMPOSIO_MULTI_EXECUTE_TOOL(
            tools=[{"tool_slug": "GOOGLEDRIVE_FIND_FILE", "arguments": args}]
        )
        
        # Parse result (structure depends on composio response)
        data = json.loads(result)
        files = data.get('files', [])
        all_files.extend(files)
        
        page_token = data.get('nextPageToken')
        if not page_token:
            break
    
    return all_files


def extract_pass_number(filename):
    """Extract numeric Pass from filename like 'Pass_00173_.png'."""
    try:
        return int(filename.split('_')[1])
    except (IndexError, ValueError):
        return 999999


def save_inventory_csv(files, output_path):
    """Save to CSV sorted by pass number."""
    sorted_files = sorted(files, key=lambda f: extract_pass_number(f['name']))
    
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['name', 'id'])
        for f in sorted_files:
            writer.writerow([f['name'], f['id']])
    
    print(f"Saved {len(sorted_files)} files to {output_path}")
    
    # Show range
    if sorted_files:
        print(f"Range: {sorted_files[0]['name']} to {sorted_files[-1]['name']}")


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='List Drive folder PNGs')
    parser.add_argument('--folder', required=True, help='Drive folder ID')
    parser.add_argument('--output', default='inventory.csv', help='Output CSV path')
    args = parser.parse_args()
    
    # NOTE: When running in Hermes, use execute_code context
    # This standalone version just shows the structure
    print(f"Target folder: {args.folder}")
    print(f"Output: {args.output}")
    print()
    print("To run inside Hermes:")
    print("  from hermes_tools import COMPOSIO_MULTI_EXECUTE_TOOL")
    print("  # Pass folder_id to GOOGLEDRIVE_FIND_FILE")
