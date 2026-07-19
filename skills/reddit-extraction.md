---
name: reddit-extraction
description: >-
  Extract Reddit gallery posts, comments, and linked external resources
  (Pastebin, Google Drive) without direct Reddit API access. Handles
  Cloudflare-blocked posts via alternative proxied endpoints and linked
  source analysis.
---

# Reddit Extraction Skill

## Problem

Reddit gallery posts (like "Krea 2: styles (wildcards txt)") contain images,
comments with style definitions, and links to external resources, but
direct Reddit access is often blocked by Cloudflare JavaScript challenges.
Standard JSON endpoints return incomplete metadata.

## Solution

A multi-pronged extraction strategy: try direct API first, fall back to
proxied endpoints and linked external resources (Pastebin, Google Drive)
that contain the actual data.

## Prerequisites

- Composio Reddit tools available (`REDDIT_*` tool slugs)
- Web extraction tools (`web_extract`, `web_search`)
- Browser tools as fallback
- Target Reddit post ID (e.g., `1uzdj7o`)

## Step-by-Step

### Step 1: Identify the Correct Post

Search for the target post using keywords and subreddit filters. Confirm
the correct post ID before investing in extraction.

```python
web_search('site:reddit.com "Krea 2" styles wildcards')
```

Verify the post URL format: `https://www.reddit.com/r/SUBREDDIT/comments/POST_ID/`

**Pitfall**: There may be multiple similar posts — use submitter username
and date range to confirm the correct one.

### Step 2: Try Official Reddit API

Use `REDDIT_RETRIEVE_REDDIT_POST` and `REDDIT_RETRIEVE_POST_COMMENTS` via
Composio:

```python
COMPOSIO_MULTI_EXECUTE_TOOL(tools=[
    {"tool_slug": "REDDIT_RETRIEVE_REDDIT_POST", ...},
    {"tool_slug": "REDDIT_RETRIEVE_POST_COMMENTS", ...}
])
```

**Known limit**: These tools return post metadata and comment text, but
do NOT return gallery image URLs or per-image captions directly.

### Step 3: Fallback Extraction Methods

When the official API is insufficient, try in order:

1. **Old Reddit** (`old.reddit.com`) — simpler HTML, fewer JS challenges
2. **Proxied endpoints** — `r.jina.ai` proxy for post content
3. **Browser automation** — `browser_navigate` + `browser_console` for DOM extraction
4. **Web search** for cross-posted content

### Step 4: Extract Linked External Resources

Reddit posts often link to the actual data externally. For the Krea 2 case:

- **Pastebin** (`pastebin.com`) — contains the full style list as raw text.
  Extract using `web_extract(url)` with `/raw/` URL suffix.
- **Google Drive folders** — the actual image files. List using
  `GOOGLEDRIVE_FIND_FILE` with the folder ID.
- **Google Docs** — style definitions with prompts. Extract using
  `web_extract` on the export URL or use `GOOGLEDOCS_GET_DOCUMENT_BY_ID`.

**Priority**: External resources > Reddit comments > Reddit post body.

### Step 5: Parse Structured Data

The style definitions from Pastebin/Google Docs typically follow a pattern:
```
### N. Style Name
[subject], style prompt text, ...
```

Extract with regex:
```
^###\s+(\d+)\.\s+(.+)$
```

Strip backslash escape artifacts that occur when HTML-encoding the content.

### Step 6: Compile Gallery Metadata Map

For gallery posts specifically, cross-reference:
- Number of gallery images (from post metadata or manual count)
- Inline text labels on gallery images (visible text)
- Style names from external linked docs

## Tools Reference

| Tool | Purpose |
|------|---------|
| `REDDIT_RETRIEVE_REDDIT_POST` | Get post metadata and body |
| `REDDIT_RETRIEVE_POST_COMMENTS` | Get full comment tree |
| `web_extract` | Get Pastebin raw content, Google Docs text |
| `browser_navigate` / `browser_vision` | View gallery images when API fails |
| `GOOGLEDRIVE_FIND_FILE` | List linked Drive image folders |
| `GOOGLEDOCS_GET_DOCUMENT_BY_ID` | Get reference doc structure |

## Known Pitfalls

1. **Cloudflare blocks**: Reddit uses Cloudflare JS challenges. The
   `old.reddit.com` domain sometimes works when `www.reddit.com` doesn't.
2. **Missing gallery image URLs**: The Composio Reddit tools do not
   currently expose gallery media URLs. Cross-reference with Drive.
3. **Rate limiting**: Reddit's API limits requests. Space out calls.
4. **Pastebin expiration**: Raw Pastebin URLs (`/raw/HASH`) may expire.
   Save content locally after extraction.
5. **Comment truncation**: Very long comment trees (>1000 comments) may
   be truncated. Check for continuation tokens or pagination.

## Verification

After extraction, verify:
- Style count matches between sources (comments vs. Pastebin vs. Drive)
- At least one complete style definition has been extracted
- Drive folder access is confirmed (public share still active)
- Post ID is the correct target post
