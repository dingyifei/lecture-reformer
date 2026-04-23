# Lecture Reformer

Convert PDF lecture slides into clean, structured markdown study documents.

## Pipeline

1. **`convert_pdfs.py`** — Convert PDFs to raw markdown with image extraction and deduplication
2. **`process-lectures` skill** — Claude Code skill that processes raw markdown into synthesized study documents using parallel subagents

## Setup

### Dependencies

```bash
pip install -r requirements.txt
```

### pdfmd

This project requires [dingyifei/pdfmd](https://github.com/dingyifei/pdfmd), a modified version of pdfmd with enhanced image export and page break support.

```bash
# Clone and install
git clone https://github.com/dingyifei/pdfmd.git
cd pdfmd
pip install -e .
```

Verify installation:
```bash
pdfmd --version
```

## Usage

### Step 1: Convert PDFs to raw markdown

```bash
python convert_pdfs.py /path/to/pdfs /path/to/output/md
```

This will:
- Convert each PDF to markdown using `pdfmd`
- Remove PowerPoint speaker icons (411x411 images)
- Annotate remaining images with resolution comments
- Deduplicate perceptually identical images using phash

### Step 2: Process markdown into study documents

In Claude Code, use the `process-lectures` skill:

```
Process the lectures in /path/to/output/md into /path/to/processed
```

The skill follows a structured workflow:
1. **Explore** — scan input, detect course structure
2. **Plan** — build task list, confirm with user
3. **Execute** — parallel subagents process each lecture
4. **Review** — validate outputs (frontmatter, images, headings)
5. **TOC** — generate master table of contents with cross-reference index

### Optional: Course config

Place a `course_config.yaml` in your markdown input directory to provide course metadata:

```yaml
course_name: "BENG 230C - Quantitative Cardiovascular Physiology"
module_mapping:
  OV: "Overview"
  EP: "Electrophysiology"
  CM: "Cardiac Mechanics"
```

If omitted, the skill will infer course name and module groupings from folder names and content.
