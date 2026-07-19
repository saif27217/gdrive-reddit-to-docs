# Drive → Reddit → Docs Pipeline

## Overview

```mermaid
flowchart LR
    A[Reddit Post] --> B{Extract Links}
    B --> C[Google Drive Images]
    B --> D[Pastebin / Docs Styles]
    C --> E[Vision Analysis]
    D --> F[Parse Style Prompts]
    E --> G{Build Mapping}
    F --> G
    G --> H[Google Doc Catalog]
```

## Phase 1: Extract Source Data

### 1A. Identify Target

1. Find the Reddit post URL and extract the post ID (e.g., `1uzdj7o`)
2. Search for the post via web search if direct URL isn't known
3. Confirm submitter, subreddit, and timestamp

### 1B. Extract Post Data

Via Composio Reddit tools:
- `REDDIT_RETRIEVE_REDDIT_POST` → get post body, linked URLs
- `REDDIT_RETRIEVE_POST_COMMENTS` → full comment tree (style definitions often in comments)

Via web extraction (fallback):
- `web_extract` on Pastebin `/raw/` URLs → raw style text
- `web_extract` on Google Docs export → plain text prompts

### 1C. Parse Style Definitions

The linked docs typically follow this pattern:
```markdown
### N. Style Name
[subject], style prompt with details...
```

Extract with regex and strip HTML/escape artifacts.

**Output**: `{number: int, title: str, prompt: str}` array

## Phase 2: Audit Drive Images

### 2A. Enumerate Folder

1. Get the Drive folder ID from the Reddit post or linked resources
2. Use `GOOGLEDRIVE_FIND_FILE` with `folder_id` to list .png files
3. Handle pagination if >100 files
4. Check for date subfolders — the folder may be organized by generation date

**Output**: Inventory CSV with name and file_id

### 2B. Build Access URLs

```python
url = f"https://drive.google.com/uc?export=download&id={file_id}"
```

### 2C. Classify with Vision

Process in batches of 4. For each image:
```python
vision_analyze(
    image_url=drive_url,
    question="One concise art style phrase only."
)
```

Record:
- Inline label text (if visible, e.g. "LOWBRO", "AKIRA")
- AI-classified style phrase
- File ID and original filename

### 2D. Build Mapping

Cross-reference classified styles against the reference style list.
Match by:
1. Exact inline label match (fast path)
2. Semantic style phrase similarity
3. Visual technique category (e.g., "cel-shading", "watercolor")

Save as JSON: `{style_name: [file_id, style_phrase]}`

## Phase 3: Populate Google Doc

### 3A. Create Document

```python
GOOGLEDOCS_CREATE_DOCUMENT(title="Style Catalog")
```

Make public:
```python
GOOGLEDRIVE_CREATE_PERMISSION(file_id=doc_drive_id, ...)
```

### 3B. Build Markdown

For each mapped style:
```markdown
### N. Style Name
[subject], prompt text...

![Alt](https://drive.google.com/uc?export=download&id=FILE_ID)
```

### 3C. Push to Doc

Full replacement (first batch, ≤20K chars):
```python
GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN(id=doc_id, markdown=md)
```

Append overflow:
```python
GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN(
    document_id=doc_id,
    markdown_text=more_entries
)
```

### 3D. Verify

- Open the doc URL
- Verify images render inline
- Spot-check random entries for style-image match

## Error Handling

| Error | Cause | Fix |
|-------|-------|-----|
| 404 on Drive URL | File no longer accessible | Skip, note as inaccessible |
| Auth_Unauthorized | Sandbox session expired | Create fresh session via COMPOSIO_SEARCH_TOOLS |
| Cloudflare block | Reddit JS challenge | Use old.reddit.com or proxy endpoints |
| Markdown truncation | Content >20K chars | Split into batch + append calls |
| FAL quota exceeded | Too many image generations | Wait for quota reset or use Drive images |

## Performance Notes

- Vision analysis: ~15-30s per batch of 4 images
- Doc markdown insertion: ~5-10s per 25 entries
- Folder enumeration: ~10-30s for 300+ items
- Total time: 2-4 hours for 300 images + 143 styles
