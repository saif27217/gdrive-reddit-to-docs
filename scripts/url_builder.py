#!/usr/bin/env python3
"""Convert Drive file IDs to accessible vision-analyze URLs.

Drive file IDs from GOOGLEDRIVE_FIND_FILE can be converted to direct
image URLs for use with vision_analyze or browser display.

Usage:
    python url_builder.py --ids "FILE_ID1,FILE_ID2,FILE_ID3"
    python url_builder.py --csv inventory.csv --column id
"""

import csv
import sys
import json

# The stable URL format that works with vision_analyze
DRIVE_UC_URL = "https://drive.google.com/uc?export=download&id={file_id}"

# Fallback (sometimes works when UC doesn't)
DRIVE_THUMBNAIL_URL = "https://drive.google.com/thumbnail?id={file_id}&sz=w1000"


def build_url(file_id):
    """Build accessible URL for a Drive file ID."""
    return DRIVE_UC_URL.format(file_id=file_id)


def build_urls_from_csv(csv_path, id_column="id", max_rows=None):
    """Extract file IDs from CSV and build URLs."""
    urls = []
    with open(csv_path) as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if max_rows and i >= max_rows:
                break
            if id_column in row and row[id_column]:
                urls.append({
                    'name': row.get('name', f'row_{i}'),
                    'url': build_url(row[id_column])
                })
    return urls


def test_url(file_id):
    """Quick connectivity test for a Drive URL.
    
    Note: vision_analyze handles the actual HTTP fetch. This is a 
    structural check only.
    """
    url = build_url(file_id)
    return {
        'file_id': file_id,
        'url': url,
        'format': 'uc?export=download',
        'usage': f"vision_analyze(image_url='{url}', question='...')"
    }


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Build vision URLs from Drive file IDs')
    parser.add_argument('--ids', help='Comma-separated file IDs')
    parser.add_argument('--csv', help='CSV file with file IDs')
    parser.add_argument('--column', default='id', help='Column name in CSV')
    parser.add_argument('--limit', type=int, help='Max URLs to output')
    args = parser.parse_args()
    
    if args.ids:
        file_ids = args.ids.split(',')
        for fid in file_ids:
            info = test_url(fid.strip())
            print(f"{info['file_id']}")
            print(f"  URL: {info['url']}")
            print()
    
    elif args.csv:
        urls = build_urls_from_csv(args.csv, id_column=args.column, 
                                    max_rows=args.limit)
        for u in urls:
            print(f"{u['name']}: {u['url']}")
        print(f"\nTotal: {len(urls)} URLs")
    
    else:
        print("Usage: python url_builder.py --ids FILE_ID1,FILE_ID2")
        print("       python url_builder.py --csv inventory.csv")
