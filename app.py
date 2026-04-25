# =============================================================
# CS354 · Database Management Systems · Calvin University
# Final Project — Scripture & SQL
#
# app.py  —  Flask dashboard (do NOT edit)
#
# Usage:
#   python app.py              # starts on port 5000
#   python app.py --port 5001  # use a different port
# =============================================================

import argparse
from flask import Flask, render_template_string
from grade import grade_all, get_research, POINTS, PART_LABELS, QUESTION_TITLES

app = Flask(__name__)

PARTS = [
    ('Part 1', 'Basic DQL',            ['q1',  'q2',  'q3',  'q4',  'q5'],  '#b8860b'),
    ('Part 2', 'Joins & Subqueries',   ['q6',  'q7',  'q8',  'q9',  'q10'], '#1a6b3c'),
    ('Part 3', 'Window Functions',     ['q11', 'q12', 'q13'],                '#1a4a6b'),
    ('Part 4', 'Common Table Expressions', ['q14', 'q15'],                   '#6b1a4a'),
]

DASHBOARD = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Scripture &amp; SQL · CS354 Final Project</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --gold:      #c9a227;
      --gold-dim:  #7a6010;
      --gold-faint:#2a2005;
      --bg:        #080a0f;
      --bg2:       #0f1218;
      --bg3:       #161b24;
      --border:    #252d3a;
      --text:      #ddd6c8;
      --text-dim:  #7a8090;
      --green:     #4caf7d;
      --green-bg:  #0c2018;
      --red:       #e05252;
      --red-bg:    #200c0c;
      --amber:     #e0a030;
      --amber-bg:  #201500;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
    }

    /* ── Hero header ── */
    .hero {
      background: linear-gradient(160deg, #0f1318 0%, #080a0f 60%);
      border-bottom: 1px solid var(--gold-dim);
      padding: 2.5rem 2rem 2rem;
      position: relative;
      overflow: hidden;
    }
    .hero::before {
      content: '✦';
      position: absolute;
      font-size: 18rem;
      color: rgba(201,162,39,0.025);
      top: -4rem;
      right: -2rem;
      line-height: 1;
      pointer-events: none;
    }
    .hero-inner {
      max-width: 1100px;
      margin: 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 1.5rem;
    }
    .hero-left h1 {
      font-size: 2rem;
      font-weight: 800;
      color: var(--gold);
      letter-spacing: -0.02em;
      line-height: 1.1;
    }
    .hero-left h1 span { color: #fff; }
    .hero-left .subtitle {
      font-size: 0.82rem;
      color: var(--text-dim);
      margin-top: 0.35rem;
    }
    .hero-quote {
      margin-top: 1rem;
      font-size: 0.78rem;
      color: var(--gold-dim);
      font-style: italic;
      max-width: 480px;
      line-height: 1.5;
      border-left: 2px solid var(--gold-dim);
      padding-left: 0.75rem;
    }
    .hero-stats {
      display: flex;
      gap: 1.2rem;
      flex-wrap: wrap;
      margin-top: 0.5rem;
    }
    .stat-pill {
      background: var(--bg3);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 0.3rem 0.7rem;
      font-size: 0.72rem;
      color: var(--text-dim);
    }
    .stat-pill strong { color: var(--gold); }

    /* ── Score ── */
    .score-block { text-align: right; }
    .score-block .big {
      font-size: 2.6rem;
      font-weight: 900;
      line-height: 1;
      color: {{ score_color }};
    }
    .score-block .big .denom {
      font-size: 1.2rem;
      color: var(--text-dim);
      font-weight: 400;
    }
    .score-block .label {
      font-size: 0.7rem;
      color: var(--text-dim);
      margin-top: 0.2rem;
    }
    .progress-track {
      width: 180px;
      height: 5px;
      background: var(--border);
      border-radius: 9999px;
      margin-top: 0.6rem;
      margin-left: auto;
      overflow: hidden;
    }
    .progress-fill {
      height: 100%;
      background: {{ score_color }};
      width: {{ pct }}%;
      border-radius: 9999px;
    }

    /* ── Main ── */
    main {
      max-width: 1100px;
      margin: 2rem auto;
      padding: 0 1.5rem;
    }

    .top-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 1.5rem;
    }
    .top-bar p { font-size: 0.8rem; color: var(--text-dim); }
    .refresh-btn {
      font-size: 0.78rem;
      background: var(--bg3);
      color: var(--text-dim);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 0.35rem 0.9rem;
      cursor: pointer;
      text-decoration: none;
      transition: all 0.15s;
    }
    .refresh-btn:hover { background: var(--bg2); color: var(--text); }

    /* ── Part section ── */
    .part-section { margin-bottom: 2.5rem; }
    .part-header {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 1rem;
      padding-bottom: 0.5rem;
      border-bottom: 1px solid var(--border);
    }
    .part-tag {
      font-size: 0.68rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      padding: 0.2rem 0.6rem;
      border-radius: 4px;
      background: {{ 'var(--bg3)' }};
      border: 1px solid;
    }
    .part-title {
      font-size: 0.95rem;
      font-weight: 700;
      color: #fff;
    }
    .part-pts {
      font-size: 0.72rem;
      color: var(--text-dim);
      margin-left: auto;
    }

    /* ── Card grid ── */
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: 0.85rem;
    }

    /* ── Query card ── */
    .card {
      background: var(--bg2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1rem 1.1rem;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
      transition: border-color 0.15s;
    }
    .card.correct { border-color: var(--green); background: var(--green-bg); }
    .card.wrong   { border-color: var(--red);   background: var(--red-bg);   }
    .card.error   { border-color: var(--amber);  background: var(--amber-bg); }

    .card-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
    }
    .q-label {
      font-size: 0.66rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      color: var(--text-dim);
    }
    .status-icon { font-size: 1.2rem; line-height: 1; }

    .card-title {
      font-size: 0.88rem;
      font-weight: 600;
      color: #e8e0d0;
      line-height: 1.35;
    }

    .card-bottom {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 0.1rem;
    }
    .pts-badge {
      font-size: 0.7rem;
      font-weight: 700;
      padding: 0.15rem 0.5rem;
      border-radius: 4px;
      background: var(--bg3);
      color: var(--text-dim);
    }
    .card.correct .pts-badge { background: #1a3d28; color: #7ecf9f; }
    .status-text { font-size: 0.7rem; color: var(--text-dim); }
    .card.correct .status-text { color: var(--green); }
    .card.wrong   .status-text { color: var(--red);   }
    .card.error   .status-text { color: var(--amber);  }

    .error-msg {
      font-size: 0.68rem;
      color: #e8b560;
      background: #1a1000;
      border-radius: 5px;
      padding: 0.4rem 0.6rem;
      font-family: monospace;
      word-break: break-word;
      max-height: 5rem;
      overflow-y: auto;
    }

    /* ── Result table ── */
    .result-wrap {
      overflow-x: auto;
      max-height: 150px;
      overflow-y: auto;
      border-radius: 5px;
      border: 1px solid #2a3545;
      margin-top: 0.2rem;
    }
    .result-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.63rem;
      font-family: monospace;
    }
    .result-table th {
      background: #141e2c;
      color: #80b8e0;
      padding: 0.25rem 0.5rem;
      text-align: left;
      white-space: nowrap;
      position: sticky;
      top: 0;
      border-bottom: 1px solid #2a3545;
    }
    .result-table td {
      padding: 0.2rem 0.5rem;
      color: #b8c8d8;
      border-bottom: 1px solid #1e2838;
      white-space: nowrap;
      max-width: 160px;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .result-table tr:last-child td { border-bottom: none; }
    .result-table tr:hover td { background: #151e2c; }
    .more-rows {
      font-size: 0.6rem;
      color: var(--text-dim);
      text-align: right;
      padding: 0.15rem 0.5rem;
    }

    /* ── Research section ── */
    .research-section {
      margin-top: 2rem;
      margin-bottom: 2.5rem;
    }
    .research-header {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 1rem;
      padding-bottom: 0.5rem;
      border-bottom: 1px solid #3a2050;
    }
    .research-tag {
      font-size: 0.68rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      padding: 0.2rem 0.6rem;
      border-radius: 4px;
      background: #1a0a28;
      border: 1px solid #5a2a80;
      color: #c080f0;
    }
    .research-card {
      background: #0e0918;
      border: 1px solid #3a2050;
      border-radius: 12px;
      overflow: hidden;
    }
    .research-card-header {
      background: #130a20;
      border-bottom: 1px solid #3a2050;
      padding: 1rem 1.4rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .research-card-header h3 {
      font-size: 0.9rem;
      font-weight: 700;
      color: #d0a0f8;
    }
    .instructor-badge {
      font-size: 0.68rem;
      padding: 0.2rem 0.6rem;
      border-radius: 4px;
      background: #2a1040;
      border: 1px solid #5a2a80;
      color: #a060d0;
    }
    .research-body { padding: 1.2rem 1.4rem; display: flex; flex-direction: column; gap: 1.1rem; }

    .research-block-label {
      font-size: 0.65rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #8060a8;
      margin-bottom: 0.3rem;
    }
    .research-question-text {
      font-size: 0.88rem;
      color: #e0d0f8;
      line-height: 1.5;
      font-style: italic;
    }
    .research-sql {
      background: #08050f;
      border: 1px solid #2a1840;
      border-radius: 6px;
      padding: 0.75rem 1rem;
      font-family: monospace;
      font-size: 0.72rem;
      color: #a0c8f0;
      white-space: pre;
      overflow-x: auto;
      line-height: 1.6;
    }
    .research-findings-text {
      font-size: 0.85rem;
      color: #c8b8e0;
      line-height: 1.65;
    }
    .research-incomplete {
      text-align: center;
      padding: 2.5rem;
      color: var(--text-dim);
      font-size: 0.85rem;
    }
    .research-incomplete .hint {
      font-size: 0.75rem;
      color: #5a3a70;
      margin-top: 0.5rem;
      font-family: monospace;
    }
    .research-error {
      font-size: 0.72rem;
      color: #e8a060;
      background: #1a0a00;
      border-radius: 5px;
      padding: 0.5rem 0.75rem;
      font-family: monospace;
    }

    /* ── Schema panel ── */
    .schema-panel {
      margin-top: 1.5rem;
      border: 1px solid var(--border);
      border-radius: 10px;
      overflow: hidden;
    }
    .schema-panel summary {
      background: var(--bg2);
      padding: 0.75rem 1.1rem;
      cursor: pointer;
      font-size: 0.83rem;
      font-weight: 600;
      color: var(--text-dim);
      list-style: none;
      display: flex;
      align-items: center;
      gap: 0.5rem;
      user-select: none;
    }
    .schema-panel summary::-webkit-details-marker { display: none; }
    .schema-panel summary::before {
      content: '▶';
      font-size: 0.6rem;
      transition: transform 0.2s;
    }
    .schema-panel[open] summary::before { transform: rotate(90deg); }
    .schema-panel summary:hover { color: var(--text); }
    .schema-body {
      background: #0a0d14;
      padding: 1.2rem 1.5rem 1.4rem;
      display: flex;
      flex-wrap: wrap;
      gap: 1.5rem;
    }
    .schema-block h4 {
      font-size: 0.76rem;
      font-weight: 700;
      color: #63b3ed;
      margin-bottom: 0.4rem;
      font-family: monospace;
      letter-spacing: 0.03em;
    }
    .schema-col {
      font-size: 0.68rem;
      font-family: monospace;
      color: var(--text-dim);
      line-height: 1.9;
    }
    .schema-col .cn { color: #e0d8cc; }
    .schema-col .ct { color: #505868; }
    .schema-col .pk { color: #4caf7d; font-size: 0.58rem; }
    .schema-col .fk { color: #e0a030; font-size: 0.58rem; }

    /* ── Join hint banner ── */
    .join-hint {
      background: #0a1018;
      border: 1px solid #1e3048;
      border-radius: 8px;
      padding: 0.75rem 1rem;
      margin-bottom: 1.5rem;
      font-size: 0.72rem;
      color: #6090c0;
    }
    .join-hint strong { color: #80b8e0; }
    .join-hint code {
      font-family: monospace;
      font-size: 0.68rem;
      background: #050c18;
      padding: 0.1rem 0.3rem;
      border-radius: 3px;
      color: #a0c8f0;
    }

    footer {
      text-align: center;
      padding: 2rem;
      font-size: 0.72rem;
      color: #2a3040;
      border-top: 1px solid #141820;
    }
  </style>
</head>
<body>

<!-- ── Hero ── -->
<div class="hero">
  <div class="hero-inner">
    <div class="hero-left">
      <h1>Scripture <span>&amp;</span> SQL</h1>
      <div class="subtitle">CS354 · Database Management Systems · Calvin University · Final Project</div>
      <div class="hero-quote">
        "For thousands of years, scholars read these texts one verse at a time.<br>
        You are about to query all 31,102 at once."
      </div>
      <div class="hero-stats" style="margin-top:1rem;">
        <span class="stat-pill"><strong>31,102</strong> verses</span>
        <span class="stat-pill"><strong>66</strong> books</span>
        <span class="stat-pill"><strong>3,069</strong> persons</span>
        <span class="stat-pill"><strong>1,274</strong> places</span>
        <span class="stat-pill"><strong>1,785</strong> genealogical links</span>
      </div>
    </div>
    <div class="score-block">
      <div class="big">{{ score }}<span class="denom"> / {{ total }}</span></div>
      <div class="label">auto-graded points (Parts 1–4)</div>
      <div class="progress-track">
        <div class="progress-fill"></div>
      </div>
    </div>
  </div>
</div>

<!-- ── Main ── -->
<main>

  <div class="top-bar">
    <p>{{ correct_count }} / 15 queries correct &nbsp;·&nbsp; Part 5 is instructor-graded &nbsp;·&nbsp; refresh after saving queries.py</p>
    <a href="/" class="refresh-btn">↻ Refresh</a>
  </div>

  <!-- Join hint -->
  <div class="join-hint">
    <strong>⚠ Junction table join pattern:</strong>
    &nbsp;The tables <code>verse_persons</code>, <code>verse_places</code>, and <code>genealogy</code>
    join on the <code>id</code> column of each entity table.
    &nbsp;Example: <code>JOIN verse_persons vp ON vp.verse_id = v.id</code>
    &nbsp;&nbsp;<code>JOIN persons p ON vp.person_id = p.id</code>
  </div>

  <!-- Parts 1–4 -->
  {% for part_id, part_name, qs, color in parts %}
  {% set part_pts = results | selectattr_sum(qs) %}
  <div class="part-section">
    <div class="part-header">
      <span class="part-tag" style="border-color:{{ color }}40; color:{{ color }}; background:{{ color }}18;">{{ part_id }}</span>
      <span class="part-title">{{ part_name }}</span>
      <span class="part-pts">
        {{ results | part_earned(qs) }} / {{ results | part_possible(qs) }} pts
      </span>
    </div>
    <div class="grid">
      {% for name in qs %}
      {% set r = results[name] %}
      <div class="card {{ r.status }}">
        <div class="card-top">
          <span class="q-label">{{ name.upper() }}</span>
          <span class="status-icon">
            {% if r.status == 'correct' %}✅
            {% elif r.status == 'wrong' %}❌
            {% elif r.status == 'error' %}⚠️
            {% else %}⬜{% endif %}
          </span>
        </div>
        <div class="card-title">{{ titles[name] }}</div>

        {% if r.status == 'error' and r.error %}
        <div class="error-msg">{{ r.error }}</div>
        {% endif %}

        {% if r.status == 'wrong' and r.sample_rows %}
        <div class="result-wrap">
          <table class="result-table">
            <thead><tr>{% for col in r.col_names %}<th>{{ col }}</th>{% endfor %}</tr></thead>
            <tbody>
              {% for row in r.sample_rows %}
              <tr>{% for val in row %}<td>{{ val if val is not none else 'NULL' }}</td>{% endfor %}</tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
        {% if r.row_count > 10 %}
        <div class="more-rows">showing 10 of {{ r.row_count }} rows</div>
        {% endif %}
        {% endif %}

        <div class="card-bottom">
          <span class="pts-badge">{{ r.points_possible }} pts</span>
          <span class="status-text">
            {% if r.status == 'correct' %}Correct · {{ r.row_count }} row{{ 's' if r.row_count != 1 else '' }}
            {% elif r.status == 'wrong' %}Wrong result · {{ r.row_count }} row{{ 's' if r.row_count != 1 else '' }} returned
            {% elif r.status == 'error' %}Query error
            {% else %}No query yet{% endif %}
          </span>
        </div>
      </div>
      {% endfor %}
    </div>
  </div>
  {% endfor %}

  <!-- Part 5: Research -->
  <div class="research-section">
    <div class="research-header">
      <span class="research-tag">Part 5</span>
      <span class="part-title">Your Research Investigation</span>
      <span class="part-pts" style="color:#8060a8;">30 pts · Instructor graded</span>
    </div>

    <div class="research-card">
      <div class="research-card-header">
        <h3>📜 &nbsp;Open Investigation</h3>
        <span class="instructor-badge">Not auto-graded</span>
      </div>

      {% if research.status == 'incomplete' %}
      <div class="research-incomplete">
        <div>Fill in <strong>RESEARCH_QUESTION</strong>, <strong>RESEARCH_QUERY</strong>,
        and <strong>RESEARCH_FINDINGS</strong> at the bottom of <code>queries.py</code>.</div>
        <div class="hint">All three strings must be non-empty for this section to appear.</div>
      </div>

      {% else %}
      <div class="research-body">

        <div>
          <div class="research-block-label">Research Question</div>
          <div class="research-question-text">{{ research.question }}</div>
        </div>

        <div>
          <div class="research-block-label">SQL Query</div>
          <div class="research-sql">{{ research.query }}</div>
        </div>

        {% if research.status == 'query_error' %}
        <div class="research-error">⚠ Query error: {{ research.error }}</div>
        {% elif research.rows %}
        <div>
          <div class="research-block-label">Query Results (first 20 rows · {{ research.row_count }} total)</div>
          <div class="result-wrap" style="max-height:220px;">
            <table class="result-table">
              <thead><tr>{% for col in research.col_names %}<th>{{ col }}</th>{% endfor %}</tr></thead>
              <tbody>
                {% for row in research.rows %}
                <tr>{% for val in row %}<td>{{ val if val is not none else 'NULL' }}</td>{% endfor %}</tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
          {% if research.row_count > 20 %}
          <div class="more-rows">showing 20 of {{ research.row_count }} rows</div>
          {% endif %}
        </div>
        {% endif %}

        <div>
          <div class="research-block-label">Your Findings</div>
          <div class="research-findings-text">{{ research.findings }}</div>
        </div>

      </div>
      {% endif %}
    </div>
  </div>

  <!-- Schema reference -->
  <details class="schema-panel">
    <summary>🗄️ &nbsp;Database Schema Reference</summary>
    <div class="schema-body">

      <div class="schema-block">
        <h4>testaments</h4>
        <div class="schema-col">
          <span class="cn">id</span> <span class="ct">integer</span> <span class="pk">PK</span><br>
          <span class="cn">name</span> <span class="ct">text</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>books</h4>
        <div class="schema-col">
          <span class="cn">id</span> <span class="ct">integer</span> <span class="pk">PK</span><br>
          <span class="cn">title</span> <span class="ct">text</span><br>
          <span class="cn">short_name</span> <span class="ct">text</span><br>
          <span class="cn">book_order</span> <span class="ct">integer</span><br>
          <span class="cn">slug</span> <span class="ct">text</span><br>
          <span class="cn">osis_ref</span> <span class="ct">text</span><br>
          <span class="cn">testament_id</span> <span class="ct">integer</span> <span class="fk">FK→testaments.id</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>chapters</h4>
        <div class="schema-col">
          <span class="cn">id</span> <span class="ct">integer</span> <span class="pk">PK</span><br>
          <span class="cn">chapter_num</span> <span class="ct">integer</span><br>
          <span class="cn">osis_ref</span> <span class="ct">text</span><br>
          <span class="cn">book_id</span> <span class="ct">integer</span> <span class="fk">FK→books.id</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>verses</h4>
        <div class="schema-col">
          <span class="cn">id</span> <span class="ct">integer</span> <span class="pk">PK</span><br>
          <span class="cn">verse_code</span> <span class="ct">text</span> <span class="pk">BBCCCVVV</span><br>
          <span class="cn">verse_num</span> <span class="ct">integer</span><br>
          <span class="cn">verse_text</span> <span class="ct">text</span><br>
          <span class="cn">osis_ref</span> <span class="ct">text</span><br>
          <span class="cn">chapter_id</span> <span class="ct">integer</span> <span class="fk">FK→chapters.id</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>persons</h4>
        <div class="schema-col">
          <span class="cn">id</span> <span class="ct">integer</span> <span class="pk">PK</span><br>
          <span class="cn">person_ref</span> <span class="ct">integer</span><br>
          <span class="cn">name</span> <span class="ct">text</span><br>
          <span class="cn">title</span> <span class="ct">text</span><br>
          <span class="cn">gender</span> <span class="ct">text</span><br>
          <span class="cn">slug</span> <span class="ct">text</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>places</h4>
        <div class="schema-col">
          <span class="cn">id</span> <span class="ct">integer</span> <span class="pk">PK</span><br>
          <span class="cn">place_ref</span> <span class="ct">integer</span><br>
          <span class="cn">name</span> <span class="ct">text</span><br>
          <span class="cn">feature_type</span> <span class="ct">text</span><br>
          <span class="cn">latitude</span> <span class="ct">numeric</span><br>
          <span class="cn">longitude</span> <span class="ct">numeric</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>verse_persons</h4>
        <div class="schema-col">
          <span class="cn">verse_id</span> <span class="fk">→verses.id</span><br>
          <span class="cn">person_id</span> <span class="fk">→persons.id</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>verse_places</h4>
        <div class="schema-col">
          <span class="cn">verse_id</span> <span class="fk">→verses.id</span><br>
          <span class="cn">place_id</span> <span class="fk">→places.id</span>
        </div>
      </div>

      <div class="schema-block">
        <h4>genealogy</h4>
        <div class="schema-col">
          <span class="cn">person_id</span> <span class="fk">→persons.id</span><br>
          <span class="cn">parent_id</span> <span class="fk">→persons.id</span>
        </div>
      </div>

    </div>
  </details>

</main>

<footer>CS354 · Final Project · Edit queries.py, then refresh &nbsp;·&nbsp; Part 5 is graded by your instructor</footer>

</body>
</html>
"""


def part_earned(results, qs):
    return sum(results[q]['earned'] for q in qs if q in results)

def part_possible(results, qs):
    return sum(results[q]['points_possible'] for q in qs if q in results)

def selectattr_sum(results, qs):
    return sum(results[q]['points_possible'] for q in qs if q in results)


@app.route('/')
def dashboard():
    results  = grade_all()
    research = get_research()

    score         = sum(r['earned'] for r in results.values())
    total         = sum(r['points_possible'] for r in results.values())
    correct_count = sum(1 for r in results.values() if r['status'] == 'correct')
    pct           = round((score / total) * 100) if total else 0

    if pct >= 80:   score_color = '#4caf7d'
    elif pct >= 50: score_color = '#e0a030'
    else:           score_color = '#606878'

    # Register custom Jinja filters
    app.jinja_env.filters['part_earned']   = part_earned
    app.jinja_env.filters['part_possible'] = part_possible
    app.jinja_env.filters['selectattr_sum']= selectattr_sum

    return render_template_string(
        DASHBOARD,
        results=results,
        titles=QUESTION_TITLES,
        parts=PARTS,
        research=research,
        score=score,
        total=total,
        correct_count=correct_count,
        pct=pct,
        score_color=score_color,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=5000)
    args = parser.parse_args()
    print(f'\n  📜  Scripture & SQL → http://localhost:{args.port}\n')
    app.run(debug=False, port=args.port)
