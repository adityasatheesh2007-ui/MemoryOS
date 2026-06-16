"""
MemoryOS Core Engine
====================
Models human memory architecture using neuroscience frameworks.
Integrates episodic, semantic, salience, consolidation, and predictive layers.
"""

import json
import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional
import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

DB_PATH = os.path.join(os.path.dirname(__file__), "../../data/memoryos.db")


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS episodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            raw_entry TEXT NOT NULL,
            episodic_summary TEXT,
            semantic_concepts TEXT,
            salience_score REAL,
            emotional_weight TEXT,
            predictive_tags TEXT,
            enneagram_filter TEXT,
            review_count INTEGER DEFAULT 0,
            next_review TEXT,
            consolidation_strength REAL DEFAULT 0.0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS semantic_network (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concept TEXT UNIQUE NOT NULL,
            related_concepts TEXT,
            frequency INTEGER DEFAULT 1,
            last_seen TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS user_profile (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    conn.commit()
    conn.close()


def analyze_memory(entry: str, enneagram_type: Optional[int] = None) -> dict:
    """
    Send a journal entry to Claude and get full memory system analysis.
    Returns structured breakdown across all memory systems.
    """

    enneagram_context = ""
    if enneagram_type:
        enneagram_context = f"\nUser's Enneagram type is {enneagram_type}. Factor in how this type typically encodes, filters, and prioritizes memories."

    prompt = f"""You are a cognitive neuroscience AI that analyzes human memory entries.

Analyze the following journal entry through these memory system lenses:
{enneagram_context}

Entry: "{entry}"

Respond ONLY in valid JSON with this exact structure:
{{
  "episodic_summary": "one sentence capturing the core autobiographical memory being formed",
  "semantic_concepts": ["list", "of", "factual", "concepts", "extracted"],
  "salience_score": <float 0.0-1.0 based on emotional intensity, novelty, survival relevance>,
  "emotional_weight": "positive | negative | neutral | mixed",
  "emotional_tags": ["specific", "emotions", "detected"],
  "predictive_tags": ["topics", "your brain", "will likely", "connect to next"],
  "consolidation_priority": "high | medium | low",
  "consolidation_reason": "why this memory will or won't consolidate strongly",
  "enneagram_filter": "how the user's personality type is shaping this memory encoding",
  "memory_palace_anchor": "a vivid sensory image to anchor this memory",
  "forgetting_risk": <float 0.0-1.0, higher = more likely to forget without review>
}}"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    # strip markdown fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


def log_entry(entry: str, enneagram_type: Optional[int] = None) -> dict:
    """
    Full pipeline: analyze entry → store in DB → update semantic network → schedule review
    """
    init_db()
    analysis = analyze_memory(entry, enneagram_type)

    # compute next review using Ebbinghaus forgetting curve
    forgetting_risk = analysis.get("forgetting_risk", 0.5)
    if forgetting_risk > 0.7:
        days_until_review = 1
    elif forgetting_risk > 0.4:
        days_until_review = 3
    else:
        days_until_review = 7

    next_review = (datetime.now() + timedelta(days=days_until_review)).isoformat()

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        INSERT INTO episodes (
            timestamp, raw_entry, episodic_summary, semantic_concepts,
            salience_score, emotional_weight, predictive_tags,
            enneagram_filter, next_review, consolidation_strength
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(),
        entry,
        analysis.get("episodic_summary", ""),
        json.dumps(analysis.get("semantic_concepts", [])),
        analysis.get("salience_score", 0.5),
        analysis.get("emotional_weight", "neutral"),
        json.dumps(analysis.get("predictive_tags", [])),
        analysis.get("enneagram_filter", ""),
        next_review,
        1.0 - forgetting_risk
    ))

    # update semantic network
    for concept in analysis.get("semantic_concepts", []):
        c.execute("""
            INSERT INTO semantic_network (concept, frequency, last_seen, related_concepts)
            VALUES (?, 1, ?, ?)
            ON CONFLICT(concept) DO UPDATE SET
                frequency = frequency + 1,
                last_seen = excluded.last_seen
        """, (concept, datetime.now().isoformat(), json.dumps(analysis.get("predictive_tags", []))))

    conn.commit()
    conn.close()

    return {
        "analysis": analysis,
        "next_review": next_review,
        "days_until_review": days_until_review
    }


def get_due_reviews() -> list:
    """Return all memories due for consolidation review today."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().isoformat()
    c.execute("""
        SELECT id, episodic_summary, raw_entry, salience_score, review_count, memory_palace_anchor
        FROM episodes
        WHERE next_review <= ?
        ORDER BY salience_score DESC
    """.replace("memory_palace_anchor", "enneagram_filter"), (now,))
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "summary": r[1], "entry": r[2], "salience": r[3], "reviews": r[4]} for r in rows]


def mark_reviewed(episode_id: int):
    """Mark a memory as reviewed, strengthen consolidation, reschedule."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT review_count, consolidation_strength FROM episodes WHERE id=?", (episode_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return

    review_count = row[0] + 1
    consolidation_strength = min(1.0, row[1] + 0.15)

    # spaced repetition intervals: 1, 3, 7, 14, 30 days
    intervals = [1, 3, 7, 14, 30]
    days = intervals[min(review_count, len(intervals) - 1)]
    next_review = (datetime.now() + timedelta(days=days)).isoformat()

    c.execute("""
        UPDATE episodes SET
            review_count = ?,
            consolidation_strength = ?,
            next_review = ?
        WHERE id = ?
    """, (review_count, consolidation_strength, next_review, episode_id))

    conn.commit()
    conn.close()


def get_semantic_map() -> list:
    """Return top concepts from semantic network — your personal knowledge graph."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT concept, frequency, related_concepts, last_seen
        FROM semantic_network
        ORDER BY frequency DESC
        LIMIT 30
    """)
    rows = c.fetchall()
    conn.close()
    return [{"concept": r[0], "frequency": r[1], "related": json.loads(r[2] or "[]"), "last_seen": r[3]} for r in rows]


def get_stats() -> dict:
    """Return overall memory stats and patterns."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM episodes")
    total = c.fetchone()[0]

    c.execute("SELECT AVG(salience_score) FROM episodes")
    avg_salience = round(c.fetchone()[0] or 0, 2)

    c.execute("SELECT AVG(consolidation_strength) FROM episodes")
    avg_consolidation = round(c.fetchone()[0] or 0, 2)

    c.execute("SELECT emotional_weight, COUNT(*) FROM episodes GROUP BY emotional_weight")
    emotion_dist = dict(c.fetchall())

    c.execute("SELECT COUNT(*) FROM episodes WHERE next_review <= ?", (datetime.now().isoformat(),))
    due_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM semantic_network")
    concept_count = c.fetchone()[0]

    conn.close()
    return {
        "total_memories": total,
        "avg_salience": avg_salience,
        "avg_consolidation": avg_consolidation,
        "emotion_distribution": emotion_dist,
        "due_for_review": due_count,
        "unique_concepts": concept_count
    }
