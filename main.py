#!/usr/bin/env python3
"""
MemoryOS CLI
============
Your personal cognitive memory engine. Run daily.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memoryos.core.engine import log_entry, get_due_reviews, mark_reviewed, get_semantic_map, get_stats
import json


def banner():
    print("""
╔══════════════════════════════════════════════════════╗
║                    M E M O R Y O S                   ║
║         Cognitive Memory Engine for Humans           ║
║   episodic · semantic · salience · consolidation     ║
╚══════════════════════════════════════════════════════╝
""")


def log_menu(enneagram_type):
    print("\n📝 LOG A MEMORY")
    print("─" * 50)
    print("Write your journal entry (press Enter twice when done):\n")
    lines = []
    while True:
        line = input()
        if line == "" and lines and lines[-1] == "":
            break
        lines.append(line)
    entry = "\n".join(lines).strip()

    if not entry:
        print("⚠️  No entry detected.")
        return

    print("\n🧠 Analyzing memory architecture...\n")
    result = log_entry(entry, enneagram_type)
    analysis = result["analysis"]

    print("✅ MEMORY LOGGED\n")
    print(f"📌 Episodic Summary:     {analysis['episodic_summary']}")
    print(f"⚡ Salience Score:       {analysis['salience_score']:.2f}/1.0")
    print(f"💭 Emotional Weight:     {analysis['emotional_weight']}")
    print(f"🏷️  Emotions Detected:    {', '.join(analysis.get('emotional_tags', []))}")
    print(f"🔗 Semantic Concepts:    {', '.join(analysis.get('semantic_concepts', []))}")
    print(f"🔮 Predictive Tags:      {', '.join(analysis.get('predictive_tags', []))}")
    print(f"🏛️  Memory Palace Anchor: {analysis.get('memory_palace_anchor', '')}")
    print(f"🔄 Consolidation:        {analysis.get('consolidation_priority', '').upper()} — {analysis.get('consolidation_reason', '')}")
    print(f"⏰ Next Review:          {result['days_until_review']} day(s)")

    if enneagram_type:
        print(f"🎭 Enneagram Filter:     {analysis.get('enneagram_filter', '')}")


def review_menu():
    due = get_due_reviews()
    if not due:
        print("\n✨ No memories due for review. Your consolidation is on track.")
        return

    print(f"\n🔄 CONSOLIDATION REVIEW — {len(due)} memory(ies) due\n")
    print("─" * 50)

    for mem in due:
        print(f"\n📌 {mem['summary']}")
        print(f"   Salience: {mem['salience']:.2f} | Reviews done: {mem['reviews']}")
        print(f"   Original: {mem['entry'][:100]}{'...' if len(mem['entry']) > 100 else ''}")
        choice = input("\n   Did you remember this? (y/n): ").strip().lower()
        if choice == 'y':
            mark_reviewed(mem['id'])
            print("   ✅ Consolidated. Next review scheduled.")
        else:
            print("   📚 Re-read and reflect. It'll come back.")


def semantic_menu():
    concepts = get_semantic_map()
    if not concepts:
        print("\n⚠️  No semantic network built yet. Log some memories first.")
        return

    print("\n🕸️  YOUR SEMANTIC KNOWLEDGE NETWORK\n")
    print("─" * 50)
    print(f"{'CONCEPT':<25} {'FREQ':>6}   CONNECTED TO")
    print("─" * 50)
    for c in concepts[:20]:
        related = ", ".join(c["related"][:3]) if c["related"] else "—"
        print(f"{c['concept']:<25} {c['frequency']:>6}   {related}")


def stats_menu():
    stats = get_stats()
    print("\n📊 YOUR MEMORY STATS\n")
    print("─" * 50)
    print(f"  Total Memories Logged:    {stats['total_memories']}")
    print(f"  Unique Concepts Learned:  {stats['unique_concepts']}")
    print(f"  Avg Salience Score:       {stats['avg_salience']}")
    print(f"  Avg Consolidation:        {stats['avg_consolidation']}")
    print(f"  Due for Review Today:     {stats['due_for_review']}")
    print(f"\n  Emotional Distribution:")
    for emotion, count in stats.get("emotion_distribution", {}).items():
        bar = "█" * count
        print(f"    {emotion:<10} {bar} ({count})")


def setup_enneagram():
    print("\n🎭 ENNEAGRAM SETUP (optional)")
    print("─" * 50)
    print("Your Enneagram type helps MemoryOS understand HOW you encode memories.")
    print("Types 1-9 (or press Enter to skip): ", end="")
    val = input().strip()
    if val.isdigit() and 1 <= int(val) <= 9:
        return int(val)
    return None


def main():
    banner()

    # simple enneagram setup on first run
    profile_path = os.path.join(os.path.dirname(__file__), "data/.profile")
    os.makedirs(os.path.dirname(profile_path) if os.path.dirname(profile_path) else ".", exist_ok=True)

    enneagram_type = None
    if not os.path.exists(profile_path):
        enneagram_type = setup_enneagram()
        with open(profile_path, "w") as f:
            json.dump({"enneagram": enneagram_type}, f)
    else:
        with open(profile_path) as f:
            profile = json.load(f)
            enneagram_type = profile.get("enneagram")

    while True:
        print("\n" + "─" * 50)
        print("  [1] Log a Memory")
        print("  [2] Consolidation Review (due today)")
        print("  [3] View Semantic Network")
        print("  [4] Memory Stats")
        print("  [5] Reset Enneagram Profile")
        print("  [q] Quit")
        print("─" * 50)
        choice = input("  → ").strip().lower()

        if choice == "1":
            log_menu(enneagram_type)
        elif choice == "2":
            review_menu()
        elif choice == "3":
            semantic_menu()
        elif choice == "4":
            stats_menu()
        elif choice == "5":
            enneagram_type = setup_enneagram()
            with open(profile_path, "w") as f:
                json.dump({"enneagram": enneagram_type}, f)
            print("✅ Profile updated.")
        elif choice == "q":
            print("\n🧠 MemoryOS shutting down. Keep consolidating.\n")
            break
        else:
            print("⚠️  Invalid choice.")


if __name__ == "__main__":
    main()
