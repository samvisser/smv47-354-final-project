# =============================================================
# CS354 · Database Management Systems · Calvin University
# Final Project — Scripture & SQL
#
# queries.py  —  YOUR answer file
#
# Instructions
# ------------
#   • Fill in the SQL query for each function below (Q1–Q15).
#   • Return the query as a triple-quoted string.
#   • Do NOT modify the function names, signatures, or POINTS.
#   • Run `python app.py` and open http://localhost:5000 to
#     check your progress.
#   • For Part 5, fill in the three RESEARCH_* strings at the
#     bottom of this file — they are not auto-graded.
#
# Schema quick-reference
# ----------------------
#   testaments  (id, name)
#   books       (id, title, short_name, book_order, slug, osis_ref, testament_id)
#   chapters    (id, chapter_num, osis_ref, book_id)
#   verses      (id, verse_code, verse_num, verse_text, osis_ref, chapter_id)
#   persons     (id, person_ref, name, title, gender, slug, status)
#   places      (id, place_ref, name, feature_type, latitude, longitude, status)
#
# Junction tables — join on id, not any other column:
#   verse_persons  (verse_id → verses.id,  person_id → persons.id)
#   verse_places   (verse_id → verses.id,  place_id  → places.id)
#   genealogy      (person_id → persons.id, parent_id → persons.id)
#
# Example joins:
#   JOIN verse_persons vp ON vp.verse_id  = v.id
#   JOIN persons       p  ON vp.person_id = p.id
# =============================================================


# ── Part 1: Basic DQL ─────────────────────────────────────────────────────


def q1():
    """
    List all books in canonical order. Include the book's title,
    short_name, book_order, and the name of the testament it belongs to.
    Order by book_order ascending.

    Returns: book_order, title, short_name, testament
    Points: 3
    """
    return """

    """


def q2():
    """
    For each book, show its title and the total number of verses
    it contains across all its chapters.
    Order by total_verses descending (most verses first).

    Returns: title, total_verses
    Points: 3
    """
    return """

    """


def q3():
    """
    Find all chapters that contain more than 40 verses.
    Show the book title, chapter number, and verse count.
    Order by verse_count descending.

    Returns: book, chapter_num, verse_count
    Points: 3
    """
    return """

    """


def q4():
    """
    Retrieve the full text of John 3:16.
    Use the verse_code column with the BBCCCVVV format.
    John is book 43, chapter 3, verse 16 → verse_code '43003016'.

    Returns: verse_text
    Points: 3
    """
    return """

    """


def q5():
    """
    Count how many persons in the database are listed as Male,
    Female, or have no gender recorded. Use COALESCE to label
    NULL gender values as '(not listed)'.
    Order by total descending.

    Returns: gender, total
    Points: 3
    """
    return """

    """


# ── Part 2: Joins & Subqueries ────────────────────────────────────────────


def q6():
    """
    Find the 15 most frequently mentioned persons across all verses.
    Show the person's name, gender, and total mention count.
    Order by mentions descending. Limit to 15 rows.

    Hint:
      FROM verse_persons vp
      JOIN persons p ON vp.person_id = p.id

    Returns: name, gender, mentions
    Points: 5
    """
    return """

    """


def q7():
    """
    Find the 10 most frequently mentioned geographic places.
    Show the place name, feature_type, and total mention count.
    Order by mentions descending. Limit to 10 rows.

    Hint:
      FROM verse_places vpl
      JOIN places pl ON vpl.place_id = pl.id

    Returns: name, feature_type, mentions
    Points: 5
    """
    return """

    """


def q8():
    """
    Find all persons who are mentioned in at least one Old Testament
    verse AND at least one New Testament verse.
    Show their name, the count of Old Testament mentions (ot_mentions),
    and the count of New Testament mentions (nt_mentions).
    Order by nt_mentions descending.

    Hint: join verse_persons → persons → verses → chapters → books → testaments.
    Use conditional aggregation:
      COUNT(CASE WHEN t.name = 'Old Testament' THEN 1 END) AS ot_mentions

    Returns: name, ot_mentions, nt_mentions
    Points: 5
    """
    return """

    """


def q9():
    """
    Find all books that contain zero verse-to-place mentions —
    books where no verse mentions any geographic place at all.
    Show the book title and testament name.
    Order by book_order ascending.

    Hint: use a subquery or LEFT JOIN checking for NULL.
    The path from a place mention back to a book is:
      verse_places → verses → chapters → books

    Returns: title, testament
    Points: 5
    """
    return """

    """


def q10():
    """
    Find all verses that mention at least one person AND at least
    one place. Show the book title, chapter number, verse number,
    and verse text.
    Order by book_order, chapter_num, verse_num ascending.
    Limit to 20 rows.

    Hint: use two subqueries:
      WHERE v.id IN (SELECT verse_id FROM verse_persons)
        AND v.id IN (SELECT verse_id FROM verse_places)

    Returns: book, chapter_num, verse_num, verse_text
    Points: 5
    """
    return """

    """


# ── Part 3: Window Functions ──────────────────────────────────────────────


def q11():
    """
    Rank all 66 books by their total verse count, separately within
    each testament (rank 1 = most verses in that testament).
    Show the book title, testament name, verse count, and rank.
    Order by testament name, then rank_in_testament ascending.

    Hint: use RANK() OVER (PARTITION BY t.name ORDER BY COUNT(v.id) DESC)

    Returns: title, testament, verse_count, rank_in_testament
    Points: 5
    """
    return """

    """


def q12():
    """
    Show each book's title, its verse count, and the cumulative
    running total of verses as you move through the books in
    canonical order. The final row should reach 31,102.
    Order by book_order ascending.

    Hint: use SUM(COUNT(v.id)) OVER (ORDER BY b.book_order)

    Returns: book_order, title, book_verses, running_total
    Points: 5
    """
    return """

    """


def q13():
    """
    For each person mentioned in at least 5 verses, calculate
    their mention count and their percentile rank among all persons
    (use PERCENT_RANK()). Round the percentile to one decimal place
    and express it as a value 0–100.
    Order by mentions descending. Limit to 20 rows.

    Returns: name, mentions, percentile
    Points: 5
    """
    return """

    """


# ── Part 4: Common Table Expressions ─────────────────────────────────────


def q14():
    """
    Use a CTE to first compute the average number of verses per book,
    then list all books whose verse count exceeds that average.
    Show the book title, its verse count, and the rounded average.
    Order by verse_count descending.

    Returns: title, verse_count, avg_across_all_books
    Points: 6
    """
    return """

    """


def q15():
    """
    Using a RECURSIVE CTE, find all recorded descendants of Japheth
    (one of Noah's three sons). Show each descendant's name and their
    generation number (1 = direct child, 2 = grandchild, etc.).
    Order by generation ascending, then name ascending.

    Hint: base case selects Japheth at generation 0.
          Recursive step joins genealogy g:
            ON g.parent_id = d.id
          then joins persons p:
            ON g.person_id = p.id
          Filter WHERE generation > 0 in the final SELECT.

    Returns: generation, name
    Points: 9
    """
    return """

    """


# =============================================================
# Part 5 — Your Research Investigation  (30 pts · instructor graded)
# =============================================================
#
# This section is NOT auto-graded. Your instructor will read
# your question, run your query, and evaluate your findings.
#
# Fill in all three strings below. Each must be non-empty for
# your Part 5 to appear on the dashboard.
#
# RESEARCH_QUESTION : one or two sentences describing what you
#                     are investigating and why it is interesting.
#
# RESEARCH_QUERY    : a valid SQL query that answers your question.
#                     It must use at least one technique from the
#                     course (JOIN, subquery, window function, CTE…).
#
# RESEARCH_FINDINGS : 3–5 sentences interpreting what you found.
#                     What surprised you? What does the data reveal?
# =============================================================

RESEARCH_QUESTION = """

"""

RESEARCH_QUERY = """

"""

RESEARCH_FINDINGS = """

"""
