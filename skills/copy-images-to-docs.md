---
name: copy-images-to-docs
description: >-
  Take a mapping of style names to Drive image IDs and populate a public
  Google Doc with formatted entries: numbered style name, full AI prompt,
  and verified representative image. Handles bulk image insertion via
  markdown and incremental section updates.
---

# Copy Images to Google Docs Skill

## Problem

You have a verified mapping of art styles to Google Drive image IDs and
want to produce a polished, publicly shareable Google Doc catalog with
formatted entries including prompts and inline images.

## Solution

A two-phase approach:
1. **Phase 1**: Create the document and populate with markdown text +
   inline image references (Google Docs API renders markdown image links
   as native `insertInlineImage` operations).
2. **Phase 2**: Append additional style entries using section markdown
   updates when the full content exceeds API parameter limits.

## Prerequisites

- Composio Google Docs connection active (sof.272.fos@gmail.com or target)
- Mapping dict with `{style_name: [drive_file_id, style_phrase]}` pairs
- Reference doc or source for exact prompts per style
- Drive image IDs verified accessible via `uc?export=download`

## Step-by-Step

### Step 1: Create or Identify the Target Document

Create a new public Google Doc:

```python
COMPOSIO_MULTI_EXECUTE_TOOL(tools=[{
    "tool_slug": "GOOGLEDOCS_CREATE_DOCUMENT",
    "arguments": {"title": "Style Catalog With Representative Images"}
}])
```

Make it publicly accessible via `GOOGLEDRIVE_CREATE_PERMISSION` with
`type=anyone` and `role=reader`.

**Pitfall**: You need the Drive file ID (not Docs doc ID) for permission
changes. Extract from the creation response.

### Step 2: Build Markdown Content

For each style, produce a formatted block:
```markdown
### N. Style Name
[subject], style prompt text, details...

![Alt text](https://drive.google.com/uc?export=download&id=FILE_ID)
```

**Image URL format**: Always use `https://drive.google.com/uc?export=download&id=FILE_ID`
— this is the format that `GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN` renders
into native Docs images.

### Step 3: Push Content (First Batch)

Use `GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN` to replace the entire document
content with your markdown. This is a full replacement — everything in the
doc before the call is replaced.

```python
COMPOSIO_MULTI_EXECUTE_TOOL(tools=[{
    "tool_slug": "GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN",
    "arguments": {"id": "DOC_ID", "markdown": FULL_MARKDOWN}
}])
```

**Pitfall**: The `markdown` parameter has a practical size limit (~15-20K
chars). If your content exceeds this, split into batches.

### Step 4: Append Remaining Content

For additional entries after the initial push, use
`GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN` in append mode (omit
`start_index`):

```python
COMPOSIO_MULTI_EXECUTE_TOOL(tools=[{
    "tool_slug": "GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN",
    "arguments": {
        "document_id": "DOC_ID",
        "markdown_text": "\n\n### N. Style Name\n..."
    }
}])
```

**Auto-chunking**: This tool automatically splits large content into
smaller batches to avoid API limits.

### Step 5: Handle Image Insertion

Each markdown image `![alt](url)` triggers an `insertInlineImage`
operation in the Google Docs API. The response includes `objectId`
values for each inserted image (e.g., `kix.snvb3j1ulk8a`) — confirm
the count matches expected.

**On failure**: If some images fail to render (broken link icon in doc),
verify:
- The Drive file is publicly accessible
- The URL format is correct
- The file hasn't been deleted or moved

## Tools Reference

| Tool | Purpose |
|------|---------|
| `GOOGLEDOCS_CREATE_DOCUMENT` | Create new Google Doc |
| `GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN` | Full content replacement |
| `GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN` | Append/replace section |
| `GOOGLEDOCS_GET_DOCUMENT_BY_ID` | Verify doc structure and image count |
| `GOOGLEDRIVE_CREATE_PERMISSION` | Make doc publicly accessible |
| `GOOGLEDOCS_GET_DOCUMENT_PLAINTEXT` | Quick content verification |

## Known Pitfalls

1. **Markdown truncation**: The `GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN`
   `markdown` parameter truncates silently above ~20K chars. Always chunk.
2. **Incremental vs. full update**: `_UPDATE_DOCUMENT_MARKDOWN` replaces
   ALL content; `_UPDATE_DOCUMENT_SECTION_MARKDOWN` appends (when no
   `start_index`). Mixing them loses previous content.
3. **Auth session expiry**: The same session key may expire during long
   multi-batch insertions. Refresh via `COMPOSIO_SEARCH_TOOLS` periodically.
4. **Image rendering lag**: Newly inserted images may take a few seconds
   to render in the Docs UI. They appear inline immediately in the API
   response.
5. **Formatting loss**: If the doc already has custom formatting (fonts,
   colors), markdown replacement strips it. Plan accordingly.

## Verification

After insertion, verify:
1. Open the doc URL in a browser
2. Scroll through: all expected styles present
3. Images render as inline pictures (no broken link icons)
4. Style count matches input mapping
5. Prompts are correctly formatted and readable
