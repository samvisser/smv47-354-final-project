# =============================================================
# CS354 · Database Management Systems · Calvin University
# Final Project — Scripture & SQL
#
# grade.py  —  grading engine (do NOT edit)
#
# Connects to Supabase, runs each query function from queries.py,
# hashes the result, and compares against hashes.json.
# The RESEARCH_* strings are loaded but never auto-graded.
# =============================================================

import hashlib
import json
import os
import importlib

import psycopg2
from dotenv import load_dotenv

load_dotenv()

POINTS = {
    'q1':  3,
    'q2':  3,
    'q3':  3,
    'q4':  3,
    'q5':  3,
    'q6':  5,
    'q7':  5,
    'q8':  5,
    'q9':  5,
    'q10': 5,
    'q11': 5,
    'q12': 5,
    'q13': 5,
    'q14': 6,
    'q15': 9,
}

PART_LABELS = {
    'q1':  'Part 1 · Basic DQL',
    'q2':  'Part 1 · Basic DQL',
    'q3':  'Part 1 · Basic DQL',
    'q4':  'Part 1 · Basic DQL',
    'q5':  'Part 1 · Basic DQL',
    'q6':  'Part 2 · Joins & Subqueries',
    'q7':  'Part 2 · Joins & Subqueries',
    'q8':  'Part 2 · Joins & Subqueries',
    'q9':  'Part 2 · Joins & Subqueries',
    'q10': 'Part 2 · Joins & Subqueries',
    'q11': 'Part 3 · Window Functions',
    'q12': 'Part 3 · Window Functions',
    'q13': 'Part 3 · Window Functions',
    'q14': 'Part 4 · CTEs',
    'q15': 'Part 4 · Recursive CTE',
}

QUESTION_TITLES = {
    'q1':  'Books in Canonical Order',
    'q2':  'Verse Counts per Book',
    'q3':  'Chapters with More than 40 Verses',
    'q4':  'Find a Verse by Reference',
    'q5':  'Gender Distribution of Persons',
    'q6':  'Most Mentioned Persons',
    'q7':  'Most Mentioned Places',
    'q8':  'Cross-Testament Persons',
    'q9':  'Books with No Place Mentions',
    'q10': 'Verses Mentioning a Person and a Place',
    'q11': 'Verse Count Rank by Book',
    'q12': 'Running Total of Verses',
    'q13': 'Person Mention Percentile',
    'q14': 'Books Above Average (CTE)',
    'q15': 'Descendants of a Biblical Figure (Recursive CTE)',
}


def get_connection():
    """
    Supports two .env formats:

    Format A — single URL:
        DATABASE_URL=postgresql://user:pass@host:port/db

    Format B — individual variables (Supabase pooler style):
        SUPABASE_HOST=...
        SUPABASE_PORT=6543
        SUPABASE_DB=postgres
        SUPABASE_USER=...
        SUPABASE_PASSWORD=...
    """
    url = os.environ.get('DATABASE_URL')
    if url:
        return psycopg2.connect(url, options='-c search_path=bible')

    host     = os.environ.get('SUPABASE_HOST')
    port     = os.environ.get('SUPABASE_PORT', '6543')
    dbname   = os.environ.get('SUPABASE_DB', 'postgres')
    user     = os.environ.get('SUPABASE_USER')
    password = os.environ.get('SUPABASE_PASSWORD')

    if not host or not user or not password:
        raise RuntimeError(
            "No database credentials found.\n"
            "Add either DATABASE_URL or the SUPABASE_* variables to your .env file."
        )

    return psycopg2.connect(
        host=host, port=int(port), dbname=dbname,
        user=user, password=password, sslmode='require',
        options='-c search_path=bible',
    )


def compute_hash(rows, col_names):
    """
    SHA-256 hash of column names + every row in order.
    Wrong data AND wrong ordering both produce a different hash.
    """
    lines = [','.join(col_names)]
    for row in rows:
        lines.append(','.join(
            'NULL' if v is None else str(v)
            for v in row
        ))
    return hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()


def run_one(fn):
    """Execute one query function and return a raw result dict."""
    try:
        sql = fn()
    except Exception as exc:
        return {'status': 'error', 'error': f'Error calling {fn.__name__}(): {exc}'}

    if not sql or not sql.strip():
        return {'status': 'empty', 'error': None}

    try:
        conn = get_connection()
    except Exception as exc:
        return {'status': 'error', 'error': f'Database connection failed: {exc}'}

    try:
        with conn.cursor() as cur:
            cur.execute("SET search_path = bible")   # works even through PgBouncer
            cur.execute(sql)
            rows = cur.fetchall()
            col_names = [desc[0] for desc in cur.description]
        return {
            'status': 'ran',
            'hash': compute_hash(rows, col_names),
            'row_count': len(rows),
            'col_names': col_names,
            'sample_rows': [list(r) for r in rows[:10]],
        }
    except Exception as exc:
        return {'status': 'error', 'error': str(exc)}
    finally:
        conn.close()


def load_expected_hashes():
    path = os.path.join(os.path.dirname(__file__), 'hashes.json')
    if not os.path.exists(path):
        raise FileNotFoundError(
            "hashes.json not found. Contact your instructor."
        )
    with open(path) as f:
        return json.load(f)


def grade_all():
    """
    Run all 15 structured query functions and return a graded results dict.
    The RESEARCH_* strings are intentionally excluded from this function.
    """
    import queries as q_module
    importlib.reload(q_module)

    expected = load_expected_hashes()
    results = {}

    for name, pts in POINTS.items():
        fn = getattr(q_module, name, None)
        if fn is None:
            results[name] = {
                'status': 'error',
                'error': f'Function {name}() not found in queries.py',
                'points_possible': pts, 'earned': 0,
            }
            continue

        r = run_one(fn)

        if r['status'] == 'empty':
            results[name] = {'status': 'empty', 'error': None,
                             'points_possible': pts, 'earned': 0}
        elif r['status'] == 'error':
            results[name] = {'status': 'error', 'error': r['error'],
                             'points_possible': pts, 'earned': 0}
        elif r['status'] == 'ran':
            correct = (r['hash'] == expected.get(name))
            results[name] = {
                'status': 'correct' if correct else 'wrong',
                'error': None,
                'row_count': r['row_count'],
                'col_names': r['col_names'],
                'sample_rows': r['sample_rows'],
                'points_possible': pts,
                'earned': pts if correct else 0,
            }

    return results


def get_research():
    """
    Load the Part 5 research strings from queries.py.
    Returns a dict with question, query, findings, and a status.
    This function never assigns a grade — instructor grades manually.
    """
    import queries as q_module
    importlib.reload(q_module)

    question = getattr(q_module, 'RESEARCH_QUESTION', '').strip()
    query    = getattr(q_module, 'RESEARCH_QUERY',    '').strip()
    findings = getattr(q_module, 'RESEARCH_FINDINGS', '').strip()

    if not question or not query or not findings:
        return {
            'status': 'incomplete',
            'question': question,
            'query': query,
            'findings': findings,
            'rows': [], 'col_names': [], 'row_count': 0,
            'error': None,
        }

    # Run the research query and show results (no grading)
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            col_names = [desc[0] for desc in cur.description]
        conn.close()
        return {
            'status': 'complete',
            'question': question,
            'query': query,
            'findings': findings,
            'rows': [list(r) for r in rows[:20]],
            'col_names': col_names,
            'row_count': len(rows),
            'error': None,
        }
    except Exception as exc:
        return {
            'status': 'query_error',
            'question': question,
            'query': query,
            'findings': findings,
            'rows': [], 'col_names': [], 'row_count': 0,
            'error': str(exc),
        }
