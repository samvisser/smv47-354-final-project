[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/cueVlhoj)
# Scripture & SQL — Final Project

**CS354 · Database Management Systems · Calvin University · Spring 2026**

---

> *For thousands of years, scholars read the Bible one verse at a time.  
> You are about to query all 31,102 verses at once.*

---

## The Dataset

This project gives you access to a relational database built from a knowledge graph of the King James Bible — every verse, every named person, every recorded genealogy, every mapped geographic place.

| Table | Rows | What it holds |
|---|---|---|
| `testaments` | 2 | Old Testament · New Testament |
| `books` | 66 | All canonical books in order |
| `chapters` | 1,189 | Every chapter |
| `verses` | 31,102 | Every verse (KJV text) |
| `persons` | 3,069 | Named biblical persons |
| `places` | 1,274 | Geographic places with coordinates |
| `verse_persons` | ~28,000 | Person mentions per verse |
| `verse_places` | ~6,000 | Place mentions per verse |
| `genealogy` | 1,785 | Parent–child relationships |

### Schema

```mermaid
erDiagram
    testaments {
        int id PK
        text name
    }
    books {
        int id PK
        text title
        text short_name
        int book_order
        int testament_id FK
    }
    chapters {
        int id PK
        int chapter_num
        int book_id FK
    }
    verses {
        int id PK
        text verse_code "BBCCCVVV"
        int verse_num
        text verse_text
        int chapter_id FK
    }
    persons {
        int id PK
        text name
        text gender
        text title
    }
    places {
        int id PK
        text name
        text feature_type
        numeric latitude
        numeric longitude
    }
    verse_persons {
        int verse_id FK
        int person_id FK
    }
    verse_places {
        int verse_id FK
        int place_id FK
    }
    genealogy {
        int person_id FK
        int parent_id FK
    }

    testaments ||--o{ books : "contains"
    books ||--o{ chapters : "contains"
    chapters ||--o{ verses : "contains"
    verses ||--o{ verse_persons : "mentions"
    persons ||--o{ verse_persons : "appears in"
    verses ||--o{ verse_places : "mentions"
    places ||--o{ verse_places : "appears in"
    persons ||--o{ genealogy : "is parent"
    persons ||--o{ genealogy : "is child"
```

**Quick column reference**

```
testaments  (id, name)
books       (id, title, short_name, book_order, slug, osis_ref, testament_id)
chapters    (id, chapter_num, osis_ref, book_id)
verses      (id, verse_code, verse_num, verse_text, osis_ref, chapter_id)
persons     (id, person_ref, name, title, gender, slug, status)
places      (id, place_ref, name, feature_type, latitude, longitude, status)

verse_persons  (verse_id → verses.id,   person_id → persons.id)
verse_places   (verse_id → verses.id,   place_id  → places.id)
genealogy      (person_id → persons.id, parent_id → persons.id)
```

### The `verse_code` format

Each verse has a `verse_code` in `BBCCCVVV` format:  
`01001001` = Genesis 1:1 · `43003016` = John 3:16

### Joining junction tables

```sql
-- Always join on id:
JOIN verse_persons vp ON vp.verse_id  = v.id
JOIN persons       p  ON vp.person_id = p.id
```

---

## Setup

```bash
git clone <your-repo-url>
cd final-project

python -m venv .venv
source .venv/bin/activate      # Mac/Linux
.venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

Copy the template and fill in the credentials posted on Moodle:

```bash
cp .env.example .env
# Open .env and paste the credentials from Moodle

python app.py
# Open http://localhost:5000
```

---

## Checking Your Score

You have two ways to see your current score:

**Option A — Web app** (recommended for detailed feedback)

```bash
python app.py
# Open http://localhost:5000
```

Shows a live dashboard with per-query results, sample rows, and error messages.

**Option B — Command line** (quick check)

```bash
python autograder.py
```

Prints a compact summary without starting a server:

```
============================================================
  CS354 · Scripture & SQL · Autograder
============================================================

  Part 1 · Basic DQL
  ----------------------------------------
  ✓  q1    Books in Canonical Order              3/3 pts
  ✓  q2    Verse Counts per Book                 3/3 pts
  ✗  q3    Chapters with More than 40 Verses     0/3 pts
  ·  q4    Find a Verse by Reference             0/3 pts
  ...

============================================================
  Questions correct : 12 / 15
  Auto-graded score : 56 / 70 pts
  (Part 5 · Open Investigation is graded separately)
============================================================
```

Symbols: `✓` correct · `✗` wrong answer · `·` not attempted · `!` query error

---

## Your Work

Edit **only `queries.py`**. Fill in the SQL for each function, save, and refresh the browser to see your score update in real time.

When all 15 queries are green, complete your Part 5 research strings, then record and submit your video:

1. Fill in `RESEARCH_QUESTION`, `RESEARCH_QUERY`, and `RESEARCH_FINDINGS` at the bottom of `queries.py`.
2. Record a 2-minute video (both partners speaking) explaining your question, SQL, and findings.
3. Upload to YouTube (unlisted) or Vimeo.
4. Push `queries.py` to GitHub Classroom and submit the video URL on Moodle.

| File | Edit it? |
|---|---|
| `queries.py` | ✅ Yes — the only file you touch |
| `app.py` | 🚫 No |
| `grade.py` | 🚫 No |
| `.env` | 🚫 Never commit |

---

## Exploring the Database with SQLTools (VS Code)

Before writing queries in `queries.py`, use **SQLTools** to browse the tables and experiment with SQL directly inside VS Code.

### Install the extensions

In the Extensions panel (`Cmd+Shift+X` / `Ctrl+Shift+X`), install:

1. **SQLTools** — `mtxr.sqltools`
2. **SQLTools PostgreSQL/CockroachDB Driver** — `mtxr.sqltools-driver-pg`

### Create a connection

1. Click the **SQLTools icon** in the Activity Bar (cylinder icon on the left).
2. Click **Add New Connection** → choose **PostgreSQL**.
3. Fill in the form using your `.env` credentials:

| Field | Value |
|---|---|
| Connection name | `Scripture & SQL` |
| Server / Host | `SUPABASE_HOST` from `.env` |
| Port | `5432` |
| Database | `postgres` |
| Username | `SUPABASE_USER` from `.env` |
| Password | `SUPABASE_PASSWORD` from `.env` |
| SSL | Enabled |
| Default schema | `bible` |

> **Note:** Use port **5432** (direct connection) for SQLTools, not 6543. The Flask app uses the pooler port; SQLTools works better with the direct port.

> **Note:** The database contains tables from another course assignment under the `public` schema — you may see those when browsing. Ignore them. All the bible tables (`verses`, `books`, `persons`, etc.) are under the `bible` schema. Setting the default schema to `bible` above ensures your queries find the right tables automatically.

4. Click **Test Connection**, then **Save**.

### Browse and query

- Expand the connection in the sidebar → **Tables** → click any table to see its columns.
- Right-click a table → **Select Top 10** to preview data.
- Write SQL in any `.sql` file and press `Ctrl+E` `Ctrl+E` to run the selection.

Good queries to start with:

```sql
-- Preview the first verses in canonical order
SELECT b.title, c.chapter_num, v.verse_num, v.verse_text
FROM verses v
JOIN chapters c ON v.chapter_id = c.id
JOIN books    b ON c.book_id    = b.id
ORDER BY b.book_order, c.chapter_num, v.verse_num
LIMIT 20;

-- Who is in the persons table?
SELECT name, gender, title FROM persons ORDER BY name LIMIT 30;

-- What kinds of places exist?
SELECT feature_type, COUNT(*) AS total
FROM places
GROUP BY feature_type
ORDER BY total DESC;
```

Use SQLTools to draft your Part 5 research query before copying it into `queries.py`.

---

## Query Tasks

### Part 1 — Basic DQL · 15 pts

| # | Query | pts |
|---|---|---|
| Q1 | Books in Canonical Order | 3 |
| Q2 | Verse Counts per Book | 3 |
| Q3 | Chapters with More than 40 Verses | 3 |
| Q4 | Find John 3:16 by `verse_code` | 3 |
| Q5 | Gender Distribution of Persons | 3 |

### Part 2 — Joins & Subqueries · 25 pts

| # | Query | pts |
|---|---|---|
| Q6  | Most Mentioned Persons (top 15) | 5 |
| Q7  | Most Mentioned Places (top 10) | 5 |
| Q8  | Persons Mentioned in Both Testaments | 5 |
| Q9  | Books with No Place Mentions | 5 |
| Q10 | Verses Mentioning a Person and a Place | 5 |

### Part 3 — Window Functions · 15 pts

| # | Query | pts |
|---|---|---|
| Q11 | Verse Count Rank by Book (`RANK OVER`) | 5 |
| Q12 | Running Total of Verses (`SUM OVER`) | 5 |
| Q13 | Person Mention Percentile (`PERCENT_RANK`) | 5 |

### Part 4 — Common Table Expressions · 15 pts

| # | Query | pts |
|---|---|---|
| Q14 | Books Above Average Verse Count (non-recursive CTE) | 6 |
| Q15 | Descendants of a Biblical Figure (recursive CTE) | 9 |

### Part 5 — Open Investigation · 30 pts *(instructor graded)*

This part has two deliverables.

**Part 5a — Code** (`queries.py`)

Fill in three strings at the bottom of `queries.py`:

```python
RESEARCH_QUESTION = """
  What are you investigating, and why is it interesting?
"""

RESEARCH_QUERY = """
  SELECT ...
"""

RESEARCH_FINDINGS = """
  3–5 sentences interpreting what you found.
"""
```

The dashboard runs your query live and displays results alongside your question and findings, but assigns no points automatically.

**Part 5b — 2-Minute Video** (submitted on Moodle)

Record a short video (max 2 minutes) where both partners explain:

1. **Your question** — what you investigated and why you chose it.
2. **Your query** — walk through your SQL, highlighting the key technique used.
3. **Your findings** — what the data revealed and what surprised you.

A screen recording with voice is perfectly fine. Both partners must speak. Upload to YouTube (unlisted) or Vimeo and submit the URL on Moodle.

Some ideas to spark your thinking:
- Which book has the highest ratio of place mentions to verse count?
- Are female persons mentioned more in the Old or New Testament?
- Which chapter contains the most unique persons?
- What is the average verse length (in characters) per book?
- How many generations can you trace from a single ancestor?

---

## Grading

| Section | Points | Method |
|---|---|---|
| Part 1 | 15 | Auto (hash) |
| Part 2 | 25 | Auto (hash) |
| Part 3 | 15 | Auto (hash) |
| Part 4 | 15 | Auto (hash) |
| Part 5 | 30 | Instructor (code + video) |
| **Total** | **100** | |

Auto-graded queries are all-or-nothing: your result set must match exactly — correct data **and** correct ordering.

---

## Submission

This project has **two separate submissions**, both due by the deadline on Moodle.

**1. Code — GitHub Classroom**

```bash
git add queries.py
git commit -m "Complete final project"
git push
```

Do not commit your `.env` file.

**2. Video — Moodle**

Submit your 2-minute video URL through the Moodle assignment link. Make sure the link is accessible to your instructor before submitting.

---

## Academic Integrity

Every query must be your own team's work. Discussing SQL concepts with other teams is fine; sharing queries is not. AI-generated queries are not permitted — the goal is to demonstrate your own understanding.
