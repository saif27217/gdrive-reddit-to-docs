# 🗂️ GDrive → Reddit → Docs Pipeline

**Extract Reddit post data → Audit Drive images via AI vision → Populate Google Doc catalogs**

End-to-end pipeline for automatically building style catalogs from Reddit gallery posts. Proven on the **Krea 2 Wildcards** project (303 Drive images → 113 curated styles → public Google Doc with inline images).

## 🧠 Problem

Reddit users share image galleries with style definitions in comments and linked external resources. These are valuable as reference catalogs, but extracting and organizing them is manual, tedious, and error-prone. Direct Reddit API access is frequently blocked.

## ✅ Solution

A multi-phase pipeline that:

1. **Extracts** Reddit post data and linked external resources (Pastebin, Google Drive, Google Docs) — even when Reddit is Cloudflare-blocked
2. **Enumerates** Google Drive image folders with full file inventory
3. **Classifies** every image via AI vision analysis to identify style/technique
4. **Maps** each image to its corresponding style definition
5. **Publishes** a polished Google Doc catalog with prompts + inline images

## 📊 Example: Krea 2 Wildcards Catalog

The pipeline was proven on the **Krea 2: styles (wildcards txt)** Reddit post by Dear-Spend-2865:

- **303** PNG files in 4 Google Drive date subfolders
- **143** numbered style definitions from linked Google Doc
- **113** styles mapped to verified representative images
- **1** public Google Doc catalog produced
- **171/173** Drive image passes systematically audited via vision analysis

**Result**: https://docs.google.com/document/d/10Biwe_655FMreozhQaQ97Q0cnViOl48aY--gRlIUfTs/edit

### What the Output Looks Like

Each style entry in the final Google Doc follows this format:

```
### 1. Anime Style
[subject], modern anime style, clean digital line art, vibrant cel-shaded colors,
expressive large eyes, soft gradient shading, sharp outlines, high detail

[inline image from Drive PNG]
```

### Example Doc Entry (Rendered)

Here's how style entries appear in the final Google Doc:

![Style Entry Example](https://drive.google.com/uc?export=download&id=1-YCU_MFm3Y2HFKM0DLMWx2BQPAe8OofQ)

| Component | Description | Source |
|-----------|-------------|--------|
| **Number + Name** | `### N. Style Name` | Parsed from reference Google Doc |
| **Prompt** | Full trigger phrase with `[subject]` placeholder | Extracted from reference doc or generated |
| **Image** | Inline Drive image inserted automatically | Drive file ID in markdown `![alt](url)` |
| **Alt text** | Unused but set to Drive URL for debugging | Same as image URL |

### Sample JSON Mapping

```json
{
  "1": ["Anime Style", "FILE_ID", "modern anime style, clean digital line art..."],
  "2": ["Ghibli Style", "FILE_ID", "Studio Ghibli style, hand-painted backgrounds..."],
  "3": ["70s Anime", "FILE_ID", "retro 1970s anime style, grainy film-cel look..."]
}
```

The mapping JSON is the pipeline's intermediate artifact — it connects the Drive image ID to the style name and prompt, which feeds directly into the Google Doc markdown builder.

## 🔄 Workflow Diagram

```mermaid
flowchart TB
    subgraph Phase1["Phase 1: Reddit Extraction"]
        A[Reddit Post URL] --> B{Extract Links}
        B --> C[Post Metadata + Comments]
        B --> D[Pastebin Raw Styles]
        B --> E[Google Drive Folder ID]
        B --> F[Google Doc Prompts]
    end

    subgraph Phase2["Phase 2: Drive Audit"]
        E --> G[GOOGLEDRIVE_FIND_FILE]
        G --> H[Inventory: 303 PNGs with IDs]
        H --> I[Build uc?export=download URLs]
        I --> J[vision_analyze batches of 4]
        J --> K[Classified Style Labels]
    end

    subgraph Phase3["Phase 3: Style Mapping"]
        D --> L[Parse 143 Styles]
        F --> L
        K --> M{Cross-Reference}
        L --> M
        M --> N[Style-to-ImageID Mapping JSON]
    end

    subgraph Phase4["Phase 4: Doc Publication"]
        N --> O[scripts/doc_markdown.py]
        O --> P[Local output_doc.md]
        N --> Q[GOOGLEDOCS_CREATE_DOCUMENT]
        Q --> R[GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN]
        R --> S[GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN]
        S --> T[Public Google Doc Catalog]
    end

    style Phase1 fill:#e1f5fe,stroke:#0288d1
    style Phase2 fill:#e8f5e9,stroke:#388e3c
    style Phase3 fill:#fff3e0,stroke:#f57c00
    style Phase4 fill:#f3e5f5,stroke:#7b1fa2
```

### Phase Details

**Phase 1 — Extraction**: The pipeline identifies the Reddit post, retrieves post metadata and comments, then follows linked resources to Pastebin (raw style text) and Google Drive (image folder) and Google Docs (full prompts).

**Phase 2 — Drive Audit**: All PNGs in the Drive folder are enumerated with their file IDs. Each file ID is converted to a `uc?export=download` URL that `vision_analyze` can read. Images are processed in batches of 4, returning a concise style classification phrase.

**Phase 3 — Mapping**: The parsed style definitions from the reference doc are cross-referenced against the vision-classified image labels. Each of the 143 numbered styles gets a verified Drive image ID. Unmatched styles (photography techniques, niche drawing styles) are marked as pending FAL generation.

**Phase 4 — Doc Publication**: A new public Google Doc is created. The full style catalog is pushed as markdown (which the Docs API converts to formatted text + inline images). Large catalogs are split across `_UPDATE_DOCUMENT_MARKDOWN` (full replacement) and `_UPDATE_DOCUMENT_SECTION_MARKDOWN` (append mode) to stay within API size limits.

## 📦 Repository Structure

```
gdrive-reddit-to-docs/
├── README.md                     # This file
├── skills/                       # Hermes Agent skills
│   ├── drive-image-analysis.md   # Drive image audit & classification
│   ├── reddit-extraction.md      # Reddit post data extraction
│   ├── copy-images-to-docs.md    # Drive → Google Doc population
│   └── drive-images-to-docs.md   # End-to-end workflow (umbrella)
├── scripts/                      # Reusable utilities
│   ├── drive_inventory.py        # List Drive folder PNGs by name
│   ├── url_builder.py            # Convert file IDs to vision URLs
│   └── doc_markdown.py           # Build Google Doc markdown from mapping
├── workflows/
│   └── full_pipeline.md          # Complete step-by-step guide
└── examples/
    └── krea2_wildcards/
        ├── style_map.json        # Verified 113-style mapping
        ├── inventory.csv         # 303 Drive file IDs
        ├── output_doc.md         # Rendered 91-style markdown
        └── prompt_reference.md   # 143 reference style prompts
```

## 🚀 Quick Start

### Prerequisites

- Hermes Agent with:
  - Composio Google Drive & Google Docs connections
  - Composio Reddit tools (optional, for Reddit extraction)
  - Vision-capable AI model
  - FAL.ai subscription (optional, for image generation)

### Run the Full Pipeline

```bash
# 1. Load the end-to-end workflow skill
hermes skill load drive-images-to-docs

# 2. Extract source data (posts, comments, linked resources)
#    Follow the reddit-extraction skill steps

# 3. List and audit Drive images
#    Follow the drive-image-analysis skill steps
#    Use vision_analyze in batches of 4

# 4. Build style mapping
#    Cross-reference vision results with reference doc prompts

# 5. Populate Google Doc
#    Follow the copy-images-to-docs skill steps
```

### Using the Local Scripts

```bash
# List all PNGs in a Drive folder
python scripts/drive_inventory.py --folder FOLDER_ID --output inventory.csv

# Convert file IDs to accessible URLs
python scripts/url_builder.py --csv inventory.csv

# Build Google Doc markdown from a style mapping
python scripts/doc_markdown.py --mapping examples/krea2_wildcards/style_map.json --output catalog.md
```

## 🧩 Skills

| Skill | Description | Load Command |
|-------|-------------|-------------|
| **drive-image-analysis** | Enumerate Drive folders, build image inventory, classify with AI vision | `skill_view(name='drive-image-analysis')` |
| **reddit-extraction** | Extract Reddit posts, comments, and linked external resources | `skill_view(name='reddit-extraction')` |
| **copy-images-to-docs** | Insert styled entries with images into public Google Docs | `skill_view(name='copy-images-to-docs')` |
| **drive-images-to-docs** | End-to-end: Reddit → Drive audit → Doc catalog | `skill_view(name='drive-images-to-docs')` |

## 🔧 Tool Reference

| Tool | Purpose |
|------|---------|
| `GOOGLEDRIVE_FIND_FILE` | List folder contents with pagination |
| `vision_analyze` | AI-powered image classification |
| `GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN` | Full doc content replacement |
| `GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN` | Append/replace doc sections |
| `REDDIT_RETRIEVE_REDDIT_POST` | Get Reddit post metadata |
| `web_extract` | Fetch Pastebin/Google Docs plain text |
| `image_generate` | FAL.ai image generation (for remaining unmatched styles) |

## 📋 Key Learnings

1. **External resources > Reddit API**: Linked Pastebin/Drive/Docs often contain richer data than Reddit's own API returns
2. **Vision in batches**: 4 images per call is the sweet spot for throughput vs. context window
3. **Markdown truncation**: Full `_UPDATE_DOCUMENT_MARKDOWN` silently truncates at ~20K chars — use `_SECTION_MARKDOWN` append mode for large catalogs
4. **Session rotation**: Composio sandbox sessions expire every 15-30 min; rotate via `COMPOSIO_SEARCH_TOOLS`
5. **404 image URLs**: Some Drive files may be inaccessible via the uc download host despite being listed
6. **Inline labels are style names**: The visible text at the top of each Drive image is the style label — match directly against reference doc names rather than relying on AI classification
7. **Progressive doc building**: First push full replacement for baseline content, then append remaining entries — never overwrite with partial content

## 🤝 Contributing

Contributions welcome! Open an issue or PR for:
- Additional extraction methods (Imgur, Discord, etc.)
- Alternative image sources (S3, Cloudflare R2)
- Bulk doc formatting improvements
- New style catalog examples

## 📄 License

MIT
