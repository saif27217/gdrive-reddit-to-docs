# 🗂️ GDrive → Reddit → Docs Pipeline

**Extract Reddit post data → Audit Drive images via AI vision → Populate Google Doc catalogs**

End-to-end pipeline for automatically building style catalogs from Reddit gallery posts. Proven on the **Krea 2 Wildcards** project (303 Drive images → 91 curated styles → public Google Doc with inline images).

## 🧠 Problem

Reddit users share image galleries with style definitions in comments and linked external resources. These are valuable as reference catalogs, but extracting and organizing them is manual, tedious, and error-prone. Direct Reddit API access is frequently blocked.

## ✅ Solution

A multi-phase pipeline that:

1. **Extracts** Reddit post data and linked external resources (Pastebin, Google Drive, Google Docs) — even when Reddit is Cloudflare-blocked
2. **Enumerates** Google Drive image folders with full file inventory
3. **Classifies** every image via AI vision analysis to identify style/technique
4. **Maps** each image to its corresponding style definition
5. **Publishes** a polished Google Doc catalog with prompts + inline images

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
        ├── style_map.json        # Verified 91-style mapping
        ├── inventory.csv         # 303 Drive file IDs
        ├── output_doc.md         # Rendered markdown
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

## 🧩 Skills

| Skill | Description | Load Command |
|-------|-------------|-------------|
| **drive-image-analysis** | Enumerate Drive folders, build image inventory, classify with AI vision | `skill_view(name='drive-image-analysis')` |
| **reddit-extraction** | Extract Reddit posts, comments, and linked external resources | `skill_view(name='reddit-extraction')` |
| **copy-images-to-docs** | Insert styled entries with images into public Google Docs | `skill_view(name='copy-images-to-docs')` |
| **drive-images-to-docs** | End-to-end: Reddit → Drive audit → Doc catalog | `skill_view(name='drive-images-to-docs')` |

## 📊 Use Case: Krea 2 Wildcards Catalog

The pipeline was proven on the **Krea 2: styles (wildcards txt)** Reddit post by Dear-Spend-2865:

- **303** PNG files in 4 Google Drive date subfolders
- **143** numbered style definitions from linked Google Doc
- **91** styles mapped to verified representative images
- **1** public Google Doc catalog produced
- **~70** Drive images audited via vision analysis

**Result**: https://docs.google.com/document/d/10Biwe_655FMreozhQaQ97Q0cnViOl48aY--gRlIUfTs/edit

## 🔧 Tool Reference

| Tool | Purpose |
|------|---------|
| `GOOGLEDRIVE_FIND_FILE` | List folder contents with pagination |
| `vision_analyze` | AI-powered image classification |
| `GOOGLEDOCS_UPDATE_DOCUMENT_MARKDOWN` | Full doc content replacement |
| `GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN` | Append/replace doc sections |
| `REDDIT_RETRIEVE_REDDIT_POST` | Get Reddit post metadata |
| `web_extract` | Fetch Pastebin/Google Docs plain text |

## 📋 Key Learnings

1. **External resources > Reddit API**: Linked Pastebin/Drive/Docs often contain richer data than Reddit's own API returns
2. **Vision in batches**: 4 images per call is the sweet spot for throughput vs. context window
3. **Markdown truncation**: Full `_UPDATE_DOCUMENT_MARKDOWN` silently truncates at ~20K chars — use `_SECTION_MARKDOWN` append mode for large catalogs
4. **Session rotation**: Composio sandbox sessions expire every 15-30 min; rotate via `COMPOSIO_SEARCH_TOOLS`
5. **404 image URLs**: Some Drive files may be inaccessible via the uc download host despite being listed

## 🤝 Contributing

Contributions welcome! Open an issue or PR for:
- Additional extraction methods (Imgur, Discord, etc.)
- Alternative image sources (S3, Cloudflare R2)
- Bulk doc formatting improvements
- New style catalog examples

## 📄 License

MIT
