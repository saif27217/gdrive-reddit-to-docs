---
name: drive-images-to-docs
description: >-
  End-to-end pipeline: extract Reddit post + linked Drive folder → audit
  images via vision analysis → build style mapping → populate public
  Google Doc catalog. Proven on the Krea 2 wildcards 143-style catalog.
---

# Drive Images to Google Docs Workflow

## Overview

This is the complete pipeline that was proven on the Krea 2 wildcards
project. It takes a Reddit post that links to a Google Drive image folder
and a reference doc of style definitions, and produces a polished public
Google Doc catalog with all styles, prompts, and verified representative
images.

**Architecture**:
```
Reddit Post ──→ External Links ──→ Drive Images + Style Prompts
                                          │
                                    Vision Analysis
                                          │
                                    Style Mapping
                                          │
                                    Google Doc Catalog
```

## Prerequisites

- Active Composio connections: Google Drive, Google Docs, Reddit
- AI model with vision capabilities
- Target Reddit post ID (or post URL)
- File-based persistence: `/mnt/files/mex/` (sandbox) or local temp

## Pipeline Steps

### Phase 1: Extract Source Data

**Load skill**: `reddit-extraction`

1. Identify the correct Reddit post ID
2. Extract post metadata and comments via `REDDIT_RETRIEVE_REDDIT_POST`
3. Find linked external resources (Pastebin URLs, Google Drive folder IDs,
   Google Doc reference links)
4. Extract style definitions from Pastebin/Google Docs
5. Parse into structured format: `{number, title, prompt}`

**Output**: `/tmp/styles_clean.md` — cleaned style definitions

### Phase 2: Enumerate and Inventory Drive Folder

**Load skill**: `drive-image-analysis`

1. List all files in the Drive folder (and date subfolders)
2. Save full inventory as JSON: 303 PNGs with file IDs and names
3. Group by Pass number (each Pass usually has 3-4 variants)
4. Count total images and identify any subfolder structure

**Output**: `/mnt/files/mex/inventory.csv` or local JSON

### Phase 3: Audit Images via Vision Analysis

1. Convert Drive file IDs to `uc?export=download` URLs
2. Process images in batches of 4 using `vision_analyze`
3. Classify each image with: `"One concise art style phrase only."`
4. Record both the inline label text (e.g., "LOWBRO") and the style phrase
5. Mark inaccessible files (404s) and skip them

**Output**: Running style map dict of `{style_key: [file_id, phrase]}`

### Phase 4: Build Full Style Mapping

1. Cross-reference the vision-classified styles with the reference doc's
   style names
2. Map each of the 143 reference styles to the best-matching Drive image
3. For unmatched styles (drawing techniques, photography), note as pending
4. Save complete mapping as JSON

**Output**: `/mnt/files/mex/full_style_map.json`

### Phase 5: Generate Representative Images (Optional)

When FAL generation quota is available, generate images for unmatched
styles using a fixed-subject prompt template:

```python
image_generate(prompt=f"{fixed_subject}, {style_prompt}, ...",
               aspect_ratio="portrait")
```

**Note**: Match subject/scene for visual consistency across styles.

### Phase 6: Populate Google Doc Catalog

**Load skill**: `copy-images-to-docs`

1. Create new public Google Doc with descriptive title
2. Build complete markdown: header + 91 style entries with prompts + images
3. Push full content via `GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN`
4. Append remaining entries via `GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN`
5. Verify all images render correctly in the doc

**Output**: Public Google Doc URL

### Phase 7: Verify and Publish

1. Open the doc URL and verify visual output
2. Spot-check 3-5 random entries: style name matches image?
3. Check that prompts are correctly formatted
4. Confirm public sharing permission is active
5. Share the link

## Full Command Sequence

```bash
# Phase 1-2: Extract and inventory
# (via Composio and web tools)

# Phase 3: Vision audit (repeat per batch)
vision_analyze(image_url="https://drive.google.com/uc?export=download&id=FILE_ID",
               question="One concise art style phrase only.")

# Phase 6: Doc update
COMPOSIO_MULTI_EXECUTE_TOOL(tools=[{
    "tool_slug": "GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN",
    "arguments": {"id": "DOC_ID", "markdown": FULL_MD}
}])
```

## Artifacts Produced

| Artifact | Location | Description |
|----------|----------|-------------|
| Style JSON | `/mnt/files/mex/full_style_map.json` | All mapped styles |
| Inventory CSV | `/mnt/files/mex/inventory.csv` | 303 file IDs |
| Clean styles | `/tmp/styles_clean.md` | Parsed style defs |
| Full markdown | `/tmp/full_catalog_complete.md` | Complete doc content |
| Public Google Doc | `https://docs.google.com/document/d/DOC_ID/edit` | Final catalog |

## Estimated Time

| Phase | Time | Notes |
|-------|------|-------|
| Reddit extraction | 15-30 min | May need fallback methods |
| Folder enumeration | 5-10 min | Depends on folder size |
| Vision audit | 60-120 min | ~75 batches of 4 images |
| Mapping | 20-30 min | Cross-referencing work |
| Doc population | 10-20 min | Multiple API calls |
| **Total** | **2-4 hours** | Most time in vision audit |

## Known Pitfalls

1. **FAL generation quota**: Exhausts after ~20-25 generations.
   Schedule remaining generations post-quota-reset via cron.
2. **Session key expiry**: Sandbox `run_composio_tool` sessions expire.
   Create fresh sessions via `COMPOSIO_SEARCH_TOOLS`.
3. **Markdown size limit**: ~20K chars per `_UPDATE_DOCUMENT_MARKDOWN` call.
   Use `_SECTION_MARKDOWN` append mode for overflow.
4. **Vision 404s**: Some Drive files inaccessible via UC host despite
   being listed. Skip and note.
5. **Reddit Cloudflare**: Direct access frequently blocked. Prioritize
   linked external resources over Reddit-native extraction.

## Dependencies

- **Skills**: `drive-image-analysis`, `reddit-extraction`, `copy-images-to-docs`
- **Composio connections**: `googledrive`, `googledocs`, `reddit`
- **External**: FAL.ai account (for image generation), Google account
