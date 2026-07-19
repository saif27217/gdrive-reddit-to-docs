---
name: drive-image-analysis
description: >-
  Systematically audit and classify images in a Google Drive folder using
  vision analysis AI. Produces a structured style-to-image-ID mapping for
  populating Google Docs or other catalogs.
---

# Drive Image Analysis Skill

## Problem

You have a Google Drive folder with hundreds of unnamed image files (e.g.,
`Pass_00001_.png`) and need to map each to its visual style or content
category. Manual inspection doesn't scale.

## Solution

A structured process combining Google Drive API enumeration, AI vision
analysis, and structured mapping.

## Prerequisites

- Composio Google Drive connection active (`GOOGLEDRIVE_*` tools available)
- AI model with vision capabilities (for `vision_analyze`)
- Target Drive folder ID (publicly shared or accessible)

## Step-by-Step

### Step 1: Enumerate Folder Inventory

Use `GOOGLEDRIVE_FIND_FILE` with folder-local queries to get all file IDs
with their names. Batch across date subfolders if the data is organized by
date.

```python
# Pattern: query specific folder with pagination
GOOGLEDRIVE_FIND_FILE({
    "fields": "nextPageToken,files(id,name)",
    "folder_id": "FOLDER_ID",
    "orderBy": "name_natural asc",
    "pageSize": 100,
    "q": "mimeType='image/png' and trashed=false"
})
```

Save the full inventory to a structured JSON or CSV file for iterative
processing. Use the sandbox (`/mnt/files/mex/`) for persistence between
sessions.

### Step 2: Build Accessible URLs

Convert Drive file IDs to direct-view URLs that `vision_analyze` can read:

```
https://drive.google.com/uc?export=download&id=FILE_ID
```

**Pitfall**: Some file IDs return 404 when accessed this way — mark them
as `inaccessible` and skip. The `drive.usercontent.google.com` host
sometimes blocks; retry with `drive.google.com/uc` prefix, but if that
also fails, the file is genuinely unreachable.

### Step 3: Batch Vision Analysis

Process 4 images per `vision_analyze` call to balance throughput vs.
context window. Use a concise prompt:

```
"One concise art style phrase only."
```

This returns a focused classification of the predominant art style or
visual technique. For images with visible text labels (e.g. "LOWBRO",
"MCBESS"), the model naturally incorporates them.

### Step 4: Build Style Mapping

For each classified image, record:
- Drive file ID
- Original filename (e.g., `Pass_00007_.png`)
- Classified art style phrase
- Confidence assessment (verified / best-guess)

Save as a JSON dict keyed by lowercase style name:

```json
{
  "lowbrow": ["FILE_ID", "Pop Surrealism (Lowbrow)"],
  "mcbess": ["FILE_ID", "Modern linocut illustration (McBess)"]
}
```

### Step 5: Deduplicate and Select

Where multiple variants of a Pass number exist, select the best match by
comparing the vision-classified style phrase against the reference style
description. Favor exact label matches over semantic similarity.

## Tools Reference

| Tool | Purpose |
|------|---------|
| `GOOGLEDRIVE_FIND_FILE` | List folder contents with pagination |
| `GOOGLEDRIVE_GET_FILE_METADATA` | Verify single file metadata |
| `vision_analyze` | Classify image style via AI vision |
| `COMPOSIO_REMOTE_WORKBENCH` | Process JSON inventory at scale |
| `GOOGLEDRIVE_COPY_FILE` | Create renamed copies in target folder |

## Known Pitfalls

1. **Drive file URL 404s**: Some shared Drive files become inaccessible
   via the UC download host. Always verify with a single call before
   batch-processing.

2. **Duty.json index errors**: If the inventory JSON nest structure doesn't
   match expectations, inspect the raw keys first before iterating.

3. **Sandbox auth expiry**: The workbench `run_composio_tool` session keys
   expire periodically. Create fresh sessions via
   `COMPOSIO_SEARCH_TOOLS` when `Auth_Unauthorized` errors appear.

4. **Vision cost**: Each call consumes AI tokens. Process strategically —
   don't classify all 303 files to find 1 matching style per entry if
   visible labels provide the answer.

## Verification

After analysis, verify the mapping by:
1. Opening 3-5 random Drive image URLs in browser
2. Visually confirming the classification matches
3. Checking `vision_analyze` description text for the inline label text
4. Comparing classified styles against the reference style list
