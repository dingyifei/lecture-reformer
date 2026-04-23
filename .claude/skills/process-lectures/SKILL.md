---
name: process-lectures
description: "Process raw PDF-to-markdown lecture folders into clean, synthesized study documents. Use when the user wants to process, reformat, or clean up converted lecture markdown, or turn raw slide-based markdown into readable study notes. Handles image filtering, OCR cleanup, equation fixing, and generates a table of contents. Works with any course. Also use when the user mentions 'process lectures', 'clean up lecture notes', 'reformat markdown lectures', or 'generate lecture TOC'."
---

# Process Lectures

Transform raw PDF-to-markdown lecture output into clean, structured study documents using parallel subagents, then generate a master table of contents.

## Required Arguments

The user must provide:
- `<input_dir>` — directory containing raw lecture folders (each with `<name>.md` and `images/`)
- `<output_dir>` — where processed output will be written

## Workflow

Follow these five phases strictly in order. Do not skip phases or combine them.

---

### Phase 1: EXPLORE

Understand the input before doing anything.

1. List all subdirectories in `<input_dir>` — each is a lecture folder
2. Read 1-2 raw markdown files (first ~100 lines) to confirm the expected format:
   - `<!-- Page N -->` delimiters between slides
   - Image blocks at end of file: `**Images from page N:**` with `![pN-M](images/...)` and `<!-- WxH -->` comments
   - Possible `<!-- duplicate of image from page X -->` tags
3. Check if `<input_dir>/course_config.yaml` exists. If present, read it for:
   ```yaml
   course_name: "Course Name"
   module_mapping:
     PREFIX: "Module Name"   # e.g., EP: "Electrophysiology"
   ```
4. If no config, infer the course name from the first lecture's content (title slide) and derive module groupings from folder name suffix patterns (e.g., `_OV1`, `_EP2`, `_CM3`)
5. Check if `<output_dir>` already has processed files — report which folders would be overwritten

Report findings to the user before proceeding.

---

### Phase 2: PLAN TASKS

Build a processing plan and confirm with the user.

1. Create a numbered list of lecture folders to process
2. For each folder, note:
   - Folder name
   - Inferred module code (from suffix)
   - Approximate image count (count files in `images/` dir)
3. Identify module groupings for TOC generation
4. Present the plan: "Will process N lectures across M modules, ~X total images to filter"
5. Create the output directory: `mkdir -p <output_dir>`

Wait for user confirmation before executing.

---

### Phase 3: EXECUTE (parallel subagents)

Process all lectures in parallel using Opus subagents.

1. Read the processing instructions from `references/processing-instructions.md` (relative to this skill)
2. For each lecture folder, spawn an Agent with these parameters:
   - **model**: `opus`
   - **description**: `Process <FOLDER>`
   - **prompt**: Include ALL of the following in the prompt:
     a. The full text of `references/processing-instructions.md`
     b. The specific values:
        - `FOLDER = <folder_name>`
        - `INPUT_DIR = <input_dir>`
        - `OUTPUT_DIR = <output_dir>`
        - `COURSE_NAME = <course_name>` (from config or inferred)
        - `MODULE_NAME = <module_name>` and `MODULE_CODE = <code>` (if known)
     c. Instruction: "Process this single lecture folder following the instructions above. Read the source markdown, filter images, and write the processed output."

3. **Launch all subagents in a single message** to maximize parallelism
4. Wait for all to complete, collecting results

---

### Phase 4: REVIEW

Verify all outputs before generating the TOC.

For each processed lecture folder in `<output_dir>`:

1. **Check file exists**: `<output_dir>/<FOLDER>/<FOLDER>.md`
2. **Validate frontmatter**: Read the first 40 lines, confirm YAML frontmatter with required fields (course, title, lecture_number, topics, keywords, images_kept, images_total)
3. **Check heading hierarchy**: Verify exactly 1 H1, at least 3 H2 sections
4. **Verify images**: Count `![...](...)`references in the markdown, compare to `images_kept` in frontmatter, verify each referenced image file exists in `<output_dir>/<FOLDER>/images/`
5. **Report results**:
   ```
   Lecture Processing Results:
   ✓ Lecture 1 (OV1): 27 images kept / 29 total, 11 topics
   ✓ Lecture 2 (OV2): 42 images kept / 55 total, 13 topics
   ✗ Lecture 3 (EP1): Missing frontmatter field 'keywords'
   ```

If any lecture failed validation, report the issue. The user can decide whether to re-run the failed ones or proceed.

---

### Phase 5: TOC (final subagent)

Generate the master table of contents.

1. Read the TOC instructions from `references/toc-instructions.md` (relative to this skill)
2. Spawn a single Opus subagent with:
   - **model**: `opus`
   - **description**: `Generate TOC`
   - **prompt**: Include the full text of `references/toc-instructions.md`, plus:
     - `OUTPUT_DIR = <output_dir>`
     - `COURSE_NAME = <course_name>`
     - List of all processed lecture folders with their module groupings
     - Instruction: "Read all processed lecture markdown files, extract their frontmatter, and generate toc.md"

3. After completion, verify `<output_dir>/toc.md` exists and report the final summary:
   ```
   Processing complete:
   - Lectures processed: 10
   - Total images kept: 686 / 1005
   - TOC generated: <output_dir>/toc.md
   ```
