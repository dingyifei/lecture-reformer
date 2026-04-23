# Table of Contents Generation Instructions

You are generating a master table of contents (`toc.md`) for a set of processed lecture markdown files. You have been given an **output directory** containing all processed lecture folders and a **course name**.

---

## 1. Input

Read all processed markdown files in `<OUTPUT_DIR>/*/`.md`. Each file has YAML frontmatter with fields: `course`, `title`, `lecture_number`, `module`, `module_code`, `topics`, `keywords`, `images_kept`, `images_total`.

## 2. Steps

### Step 1: Extract frontmatter from every processed lecture
Read each `<OUTPUT_DIR>/<FOLDER>/<FOLDER>.md` and parse the YAML frontmatter between `---` delimiters.

### Step 2: Group lectures by module
Sort lectures by `lecture_number`. Group them by `module` field. If no module field exists, present lectures in order without module grouping.

### Step 3: Generate summaries
For each lecture, read the first 2-3 H2 sections (not just the frontmatter) to write a 2-3 sentence summary. The summary should describe what the lecture covers at a high level — not just list topics, but explain the narrative arc and key concepts.

### Step 4: Build cross-reference index
Scan all `topics` and `keywords` arrays across all lectures. For any topic or keyword that appears in 2 or more lectures, add it to the cross-reference index.

## 3. Output Format

Write the TOC to `<OUTPUT_DIR>/toc.md` using this exact structure:

```markdown
# <COURSE_NAME>

<1 paragraph course description synthesized from the lecture content. Describe the overall arc: how many modules, what they cover, how they build on each other.>

---

## Module N: <Module Name> (Lectures X--Y)

### [Lecture X: <Title>](<FOLDER>/<FOLDER>.md)

<2-3 sentence summary of the lecture content.>

**Topics:**
- <topic 1>
- <topic 2>
...

**Keywords:** <keyword1>, <keyword2>, ...

---

<repeat for each lecture in this module>

## Module N+1: ...

<repeat for each module>

---

## Cross-Reference Index

Topics and concepts that appear across multiple lectures, listed alphabetically for quick lookup.

| Topic | Lectures |
|:------|:---------|
| <Topic name> | Lecture X (CODE), Lecture Y (CODE) |
...
```

## 4. Quality checklist

Before finishing:
1. Every processed lecture is listed in the TOC
2. Lecture links use relative paths: `<FOLDER>/<FOLDER>.md`
3. Module groupings match the frontmatter `module` fields
4. Cross-reference index only includes items appearing in 2+ lectures
5. Cross-reference entries are sorted alphabetically
6. Summaries are substantive (not just restating the topic list)
