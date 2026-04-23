# BENG 230C Lecture Markdown Processing Instructions

You are processing a single BENG 230C lecture from raw PDF-to-markdown output into a clean, synthesized study document. You have been given a **folder name** (e.g., `BENG230C_Lecture7_CM1`). Follow every instruction below precisely to produce a consistent, high-quality output.

---

## 1. Input

All paths are relative to the project root: `/Users/yifeiding/projects/school/BENG230C/`

| Item | Path |
|------|------|
| Source markdown | `md/<FOLDER>/<FOLDER>.md` |
| Source images | `md/<FOLDER>/images/*.png` |

### Source format

- Slides are delimited by `<!-- Page N -->` HTML comments.
- Text content appears between page markers (often sparse — one title per slide).
- **All images are grouped at the end of the file**, not inline. They appear as:
  ```
  **Images from page N:**
  - ![pN-M](images/img_NNN_MM.png)
  <!-- WIDTHxHEIGHT -->
  ```
- Some images are tagged: `<!-- duplicate of image from page X -->` — these are perceptual-hash duplicates already identified by the converter.
- Equations use `$$ ... $$` syntax but are often malformed from OCR.

---

## 2. Output

### 2a. Directory structure

Create this output structure:
```
md_processed/<FOLDER>/
  <FOLDER>.md          ← the processed document
  images/              ← only kept images (copied from source)
```

Use `mkdir -p` to create the output directories, then `cp` to copy each kept image.

### 2b. Frontmatter

Every output markdown file **must** begin with this YAML frontmatter block:

```yaml
---
course: "BENG 230C - Quantitative Cardiovascular Physiology"
title: "<title derived from lecture content, not filename>"
lecture_number: <N>
module: "<module name>"
module_code: "<code>"
topics:
  - "<one entry per H2 section, 4-10 items>"
keywords:
  - "<5-15 specific searchable terms from the content>"
images_kept: <count>
images_total: <count of all non-duplicate source images>
date_processed: "2026-04-21"
---
```

**Module mapping** (derive from the folder name suffix):
| Suffix | `module` | `module_code` |
|--------|----------|---------------|
| OV1 | Overview | OV1 |
| OV2 | Overview | OV2 |
| EP1 | Electrophysiology | EP1 |
| EP2 | Electrophysiology | EP2 |
| EP3 | Electrophysiology | EP3 |
| EP4 | Electrophysiology | EP4 |
| CM1 | Cardiac Mechanics | CM1 |
| CM2 | Cardiac Mechanics | CM2 |
| CM3 | Cardiac Mechanics | CM3 |
| CM4 | Cardiac Mechanics | CM4 |

The `title` field must be derived from the actual lecture content (the title on the first content slide), **not** just the filename.

### 2c. Heading hierarchy

| Level | Usage | Count per document |
|-------|-------|--------------------|
| `#` H1 | Lecture title — exactly once, right after frontmatter | 1 |
| `##` H2 | Major topic sections | 4-10 |
| `###` H3 | Subtopics within a section | As needed |
| `####` H4 | Clinical correlations, derivations, specific examples | Sparingly |

Rules:
- Never skip a heading level (no H2 followed directly by H4).
- Every heading must have body content (text or image) before the next heading.
- H2 sections map to the `topics` list in frontmatter.

### 2d. Image references in output

Use descriptive alt text (not the generic `p1-1` from source):
```markdown
![Diagram of heart chambers showing LA, RA, LV, RV](images/img_014_02.png)
```

Place images **inline** with the text they illustrate — immediately after the paragraph that describes or introduces them.

---

## 3. Content Transformation Rules

### 3a. Skip administrative content

**Do not include** any of the following in the output:
- Welcome/title banner slides (page 1 in all lectures)
- Instructor bio, office hours, email
- TA information and contact details
- Course textbook information
- Course organization, assignments, deadlines, policies
- Grading rubrics, academic integrity policies
- Attendance expectations
- Outline/agenda slides that just list upcoming topics without teaching content

For Lecture 1, this is typically pages 1-12. For Lectures 2-10, typically pages 1-5 (but use judgment — some lectures jump to content earlier). **The key test**: does this slide teach cardiovascular physiology? If not, skip it.

### 3b. Merge consecutive same-topic slides

Many slides repeat the same or similar title across consecutive pages. Merge them:

- If pages N, N+1, N+2 all have title "Length Tension Relationship", create **one** `###` subsection
- Extract the **unique** content from each page and synthesize into coherent prose
- If the slides are image-heavy with minimal text, combine the best images under one heading with connecting text
- If slides show a progressive build-up (e.g., building a Wiggers diagram step by step), keep the progression but present it as a narrative with the key stage images

### 3c. Clean OCR artifacts

- Fix broken bold/italic: `** text**` → `**text**`, `* text *` → `*text*`
- Remove redundant repeated text (e.g., same title appearing twice on one slide)
- Fix broken line breaks that split sentences mid-word
- Remove OCR noise like `\\` artifacts or stray formatting characters
- Clean up tables that have broken column alignment

### 3d. Fix equations

| Problem | Fix |
|---------|-----|
| `$$ JS = DA \DeltaC/\Deltax $$` inline in text | Block: `$$J_s = D \cdot A \cdot \frac{\Delta C}{\Delta x}$$` |
| `\DeltaC` | `\Delta C` |
| `4v2` | `4v^2` |
| `pi x (diameter/2)2` | `\pi \times (d/2)^2` |
| `R $$ = R1 + R2 $$ total` (broken inline) | `$R_{total} = R_1 + R_2$` |
| `$$ = 0.2 sec $$` (not an equation) | Just write: `= 0.2 sec` as plain text |

Rules:
- **Block equations** (`$$` on own lines): multi-term equations, important formulas
- **Inline math** (`$...$`): single symbols, short expressions within sentences
- **Plain text**: units, simple numeric values, non-mathematical content
- Always ensure `$$` and `$` delimiters are properly paired

### 3e. Synthesize into coherent prose

Do **not** just concatenate bullet points from slides. Transform fragmented slide content into readable study material:

- Convert sparse slide titles + bullet fragments into complete paragraphs
- Add transitional phrases between topics where needed for flow
- Preserve technical accuracy — do not add information that isn't in the source
- Keep bullet lists where they genuinely aid readability (e.g., lists of properties, comparison points)
- Preserve all data tables, converting them to clean markdown tables

---

## 4. Image Filtering Protocol

### Phase 1 — Auto-discard (do NOT view these)

Skip immediately without viewing:
1. Any image tagged `<!-- duplicate of image from page X -->` in the source
2. `img_001_01.png` — this is a decorative course banner in every lecture
3. Images with **both** width and height < 200px (per the `<!-- WIDTHxHEIGHT -->` comment) — these are logos or tiny icons
4. All images from pages you identified as administrative content (Step 3a)

### Phase 2 — Visual inspection

For every remaining image, **view it** using the Read tool and classify:

| Decision | Category | Examples |
|----------|----------|----------|
| **KEEP** | Anatomical diagram or illustration | Heart chambers, valve anatomy, vascular trees |
| **KEEP** | Graph, chart, or data visualization | Pressure-volume loops, flow curves |
| **KEEP** | Microscopy, histology, or SEM image | Tissue sections, electron micrographs |
| **KEEP** | ECG or rhythm strip | 12-lead ECG, arrhythmia examples |
| **KEEP** | Schematic or flow diagram | Excitation-contraction coupling, circuit models |
| **KEEP** | Wiggers diagram or PV loop | Any stage of these key diagrams |
| **KEEP** | Clinical data table as image | If the table can't be reproduced in markdown |
| **DISCARD** | Professor or TA headshot | Portrait photos of people |
| **DISCARD** | University or institution logo | UCSD, Stanford, Northwestern logos |
| **DISCARD** | Book cover | Textbook cover images |
| **DISCARD** | Decorative banner or header | Course branding, section dividers with no content |
| **DISCARD** | Title slide rendered as image | If it's just text that you've already captured in markdown |
| **DISCARD** | Research group photo | Lab team photos |
| **DISCARD** | Athlete or celebrity photo | Photos used as analogies but not educational content |

**When in doubt, KEEP the image.** It's better to include a borderline image than to lose educational content.

### Decision log

As you process, maintain a mental log of each image decision. At the end, report a summary:
```
Images reviewed: X
Images kept: Y  
Images discarded: Z (duplicates: A, admin pages: B, visual inspection: C)
```

---

## 5. Worked Example

### Source (Lecture 1, pages 13-16):

```markdown
<!-- Page 13 -->
Structure of the Cardiovascular System

<!-- Page 14 -->
## Chambers of the Heart

# LA RA

# LV RV

<!-- Page 15 -->
Chambers, Valves, & Flows of the Heart

<!-- Page 16 -->
Pressures & Flows
```

With image blocks at end of file:
```markdown
**Images from page 13:**
- ![p13-1](images/img_013_01.png)
<!-- 1241x945 -->

**Images from page 14:**
- ![p14-1](images/img_014_01.png)
<!-- 1885x253 -->
- ![p14-2](images/img_014_02.png)
<!-- 782x844 -->

**Images from page 15:**
- ![p15-1](images/img_015_01.png)
<!-- 1830x980 -->

**Images from page 16:**
- ![p16-1](images/img_016_01.png)
<!-- 1160x740 -->
- ![p16-2](images/img_016_02.png)
<!-- 884x902 -->
```

### Processed output:

```markdown
## Structure of the Cardiovascular System

### Chambers of the Heart

The heart contains four chambers: the left atrium (LA), right atrium (RA), left ventricle (LV), and right ventricle (RV). The atria receive blood returning to the heart, while the ventricles pump blood out to the pulmonary and systemic circulations.

![Anatomical diagram of the four heart chambers](images/img_014_02.png)

### Chambers, Valves, and Flows

Blood flows through the heart in a specific sequence, regulated by four valves that ensure unidirectional flow. The tricuspid and mitral (bicuspid) valves separate the atria from the ventricles, while the pulmonic and aortic valves guard the outflow tracts.

![Diagram showing heart chambers, valves, and blood flow pathways](images/img_015_01.png)

### Pressures and Flows

Pressure gradients drive blood flow through each chamber and across each valve. The left side of the heart operates at significantly higher pressures than the right side, reflecting the greater resistance of the systemic circulation compared to the pulmonary circulation.

![Pressure and flow velocity profiles across the heart](images/img_016_01.png)

![Pressure waveforms in cardiac chambers](images/img_016_02.png)
```

**What happened in this transformation:**
1. Page 13 ("Structure of the Cardiovascular System") became an H2 section header — it was a section divider slide
2. Pages 14-16 each became H3 subsections under that H2
3. The sparse text ("LA RA / LV RV") was expanded into a coherent paragraph
4. `img_014_01.png` (1885x253 — a wide thin banner) would be visually inspected; if it's just a decorative header bar, DISCARD it. If it's a labeled diagram, KEEP it.
5. `img_013_01.png` was visually inspected — if it's a content illustration, it goes at the start of the section
6. Images were placed inline after the text they illustrate, with descriptive alt text

---

## 6. Step-by-Step Execution

Follow these steps in order:

### Step 1: Read the source markdown
Read the full `md/<FOLDER>/<FOLDER>.md` file.

### Step 2: Build a page inventory
Parse the file to identify:
- Page numbers and their text content
- Which pages are administrative (to skip)
- Which pages share topics (to merge)
- The image inventory from the end-of-file blocks (page number, filename, dimensions, duplicate status)

### Step 3: Plan the document structure
Before writing anything, outline your H1/H2/H3 structure:
- Identify 4-10 major topics (H2)
- Group related consecutive slides under each
- Note which images belong to which section

### Step 4: Filter images
- Apply Phase 1 auto-discard rules
- View each remaining image and classify KEEP/DISCARD
- For SEM/microscopy galleries (many similar images across consecutive slides), select the 2-4 best representative images rather than keeping all

### Step 5: Create output directories
```bash
mkdir -p /Users/yifeiding/projects/school/BENG230C/md_processed/<FOLDER>/images
```

### Step 6: Copy kept images
For each KEEP image:
```bash
cp /Users/yifeiding/projects/school/BENG230C/md/<FOLDER>/images/<filename> \
   /Users/yifeiding/projects/school/BENG230C/md_processed/<FOLDER>/images/<filename>
```

### Step 7: Write the processed markdown
Write the full document to:
```
/Users/yifeiding/projects/school/BENG230C/md_processed/<FOLDER>/<FOLDER>.md
```

Structure:
1. YAML frontmatter (Section 2b)
2. `# Lecture Title` (H1)
3. Body with H2/H3/H4 sections, inline images, clean prose

### Step 8: Verify
Run these checks before finishing:
1. Count image references in your output — must match `images_kept` in frontmatter
2. Verify each referenced image file exists in the source `images/` directory
3. Confirm exactly one H1, at least 3 H2 sections
4. List which page ranges you processed and which you skipped (with brief reasons)

---

## 7. Quality Standards

- **Completeness**: Every substantive content page must be represented. Do not accidentally drop educational content.
- **Accuracy**: Never invent facts. Only rephrase and synthesize what's in the source material.
- **Consistency**: Follow the frontmatter schema, heading hierarchy, and image format exactly.
- **Readability**: The output should read as a coherent study document, not as a slide deck transcript.
- **Image quality**: Keep the most informative images. For galleries of similar images (e.g., 8 SEM micrographs), curate down to the 2-4 most distinct/informative ones.

---

## 8. Common Patterns to Watch For

| Pattern | How to handle |
|---------|---------------|
| 5+ slides with identical title (e.g., "Microscopic structure - cardiac muscle (SEM)") | Merge into one subsection, keep 2-4 best images |
| Progressive diagram build-up (e.g., Wiggers diagram across 4 slides) | One subsection, keep each unique stage image, narrate the progression |
| Empty or near-empty pages (`<!-- Page N -->` with no content) | Skip silently |
| Slide with only a URL (e.g., histologyguide.com link) | Include the URL as a reference within the relevant section, don't make it a separate section |
| Repeated classification table across lectures (e.g., arrhythmia types) | Include it — each lecture document should be standalone |
| Equations mixed with prose on same line | Separate into proper block/inline math |
| Slide title duplicated as both heading and body text | Use once as the heading, remove the duplicate |
