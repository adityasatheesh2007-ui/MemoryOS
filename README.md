# 🧠 MemoryOS — A Cognitive Memory Engine for Humans

> *Most apps store your notes. MemoryOS models your brain.*

MemoryOS is a Python-based cognitive engine that mirrors how your brain actually encodes, prioritizes, and consolidates memory — using real neuroscience frameworks powered by Claude AI.

It's not a journal app. It's not a note-taker. It's a second brain that thinks like *your* brain.

---

## 🔬 The Science Behind It

Human memory is not a hard drive. It's a dynamic, layered biological system. MemoryOS models six of those layers:

| System | What It Does | How MemoryOS Uses It |
|---|---|---|
| **Episodic Memory** | Stores autobiographical events | Extracts and summarizes what actually happened |
| **Semantic Memory** | Builds factual knowledge networks | Constructs a personal concept graph from your entries |
| **Salience Detection** | Brain flags emotionally/novelty-relevant events | Scores each memory 0–1 based on intensity and novelty |
| **Memory Consolidation** | Sleep + repetition strengthens neural pathways | Schedules spaced reviews using Ebbinghaus forgetting curve |
| **Predictive Processing** | Brain anticipates connections to future experiences | Tags what your mind will likely connect this memory to next |
| **Enneagram Filter** | Personality shapes how memories are encoded | Adjusts analysis based on your Enneagram type |

---

## ⚡ What It Does

```
You write a journal entry
        ↓
Claude analyzes it through 6 memory systems simultaneously
        ↓
MemoryOS stores the analysis in a local SQLite database
        ↓
Builds your personal semantic knowledge graph
        ↓
Schedules consolidation reviews using spaced repetition
        ↓
Tracks emotional patterns, salience trends, and concept frequency
        ↓
Over time → a map of how YOUR brain actually works
```

---

## 🚀 Quickstart

### 1. Clone

```bash
git clone https://github.com/yourusername/MemoryOS.git
cd MemoryOS
```

### 2. Install

```bash
pip install -r requirements.txt
```

### 3. Set your API key

```bash
export ANTHROPIC_API_KEY=your_key_here
```

Get a free API key at [console.anthropic.com](https://console.anthropic.com)

### 4. Run

```bash
python main.py
```

---

## 🖥️ Interface

```
╔══════════════════════════════════════════════════════╗
║                    M E M O R Y O S                   ║
║         Cognitive Memory Engine for Humans           ║
║   episodic · semantic · salience · consolidation     ║
╚══════════════════════════════════════════════════════╝

  [1] Log a Memory
  [2] Consolidation Review (due today)
  [3] View Semantic Network
  [4] Memory Stats
  [5] Reset Enneagram Profile
  [q] Quit
```

### Sample Output After Logging a Memory

```
📌 Episodic Summary:     Felt clarity after morning run, noticed connection between physical movement and creative thinking
⚡ Salience Score:       0.82/1.0
💭 Emotional Weight:     positive
🏷️  Emotions Detected:   clarity, motivation, wonder
🔗 Semantic Concepts:    exercise, dopamine, neuroplasticity, creativity, morning routine
🔮 Predictive Tags:      flow states, habit formation, embodied cognition
🏛️  Memory Palace Anchor: sunlight hitting the road while breathing hard, a single clear thought arriving
🔄 Consolidation:        HIGH — strong emotional valence + novel insight increases hippocampal encoding
⏰ Next Review:          1 day(s)
🎭 Enneagram Filter:     Type 5 tendency to intellectualize physical experience into abstract insight
```

---

## 🕸️ Semantic Network

Every concept extracted from your memories gets tracked in a personal knowledge graph:

```
CONCEPT                   FREQ   CONNECTED TO
──────────────────────────────────────────────────────
creativity                  12   flow states, dopamine, morning
focus                        9   distraction, deep work, caffeine
identity                     8   enneagram, values, self-concept
neuroplasticity              6   habit, sleep, learning
```

Over weeks, this becomes a fingerprint of how your mind thinks.

---

## 🔄 Consolidation Engine

Based on Ebbinghaus's forgetting curve, MemoryOS schedules reviews automatically:

- **High forgetting risk** → review in 1 day
- **Medium risk** → review in 3 days  
- **Low risk** → review in 7 days
- After each review → interval doubles (1 → 3 → 7 → 14 → 30 days)
- Consolidation strength tracked per memory (0.0 → 1.0)

---

## 📊 Stats Dashboard

```
Total Memories Logged:    47
Unique Concepts Learned:  134
Avg Salience Score:       0.71
Avg Consolidation:        0.58
Due for Review Today:     3

Emotional Distribution:
  positive   ████████████ (24)
  negative   ████ (8)
  mixed      ██████ (11)
  neutral    ████ (4)
```

---

## 🏗️ Architecture

```
MemoryOS/
├── main.py                    # CLI entry point
├── memoryos/
│   └── core/
│       └── engine.py          # Core memory analysis + DB engine
├── data/
│   └── memoryos.db            # Local SQLite (your data stays local)
├── requirements.txt
└── README.md
```

---

## 🧬 Why This Is Different

Most "second brain" tools (Notion, Obsidian, Roam) are glorified filing cabinets. You put stuff in. You search for it. That's it.

MemoryOS treats your memories the way your brain does:

- Not all memories are equal — **salience scoring** separates the significant from the mundane
- Memories don't exist in isolation — **semantic networks** show how concepts link
- Unused memories fade — **consolidation tracking** fights forgetting actively  
- Your personality shapes what you encode — **enneagram filtering** makes analysis personal
- Your brain predicts — **predictive tagging** surfaces what your mind will connect next

---

## 🔭 Roadmap

- [ ] Vector embeddings for semantic similarity search
- [ ] Dream log analysis (hypnagogic memory processing)
- [ ] Export semantic network as interactive graph (NetworkX + Pyvis)
- [ ] Weekly cognitive pattern report
- [ ] Voice input support
- [ ] Multi-modal memory (image + text entries)

---

## 📄 License

MIT License — use it, build on it, give credit.

---

## 🙏 Built With

- [Anthropic Claude](https://anthropic.com) — memory analysis engine
- Python 3.9+
- SQLite — local-first, no cloud, your data stays yours

---

*"Memory is not what happened. It's what your brain decided was worth keeping."*
