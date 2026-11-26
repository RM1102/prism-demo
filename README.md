# Prism, view-only demo

**Live demo: https://rm1102.github.io/prism-demo/**

Prism is a private memory I built for my AI agents. It reads my AI chats (Claude Code, Cursor, Cowork), notes (OneNote, Obsidian, Noteful) and documents on my Mac, sorts them into areas and topics, and distils each work session into facts and decisions. Agents reach it through an MCP server, so a new Claude Code session checks what I already decided before it starts. Everything runs on the Mac: SQLite, local embeddings, a FastAPI engine and a React + three.js interface.

This repository is a window onto that interface. The memory stays on my Mac.

![The memory as rings, one ring per area](img/1-rings.jpg)

## What you are looking at

Each dot is one real piece of my memory, placed and coloured by Prism. Lines between dots are links Prism found: one note supports another, a later decision replaces an earlier one, two ideas keep turning up together.

What was taken out before anything was copied here:

- Every title, note, summary and project name. Each one now reads "Hidden in this demo". The words are not blurred or hidden on the page; they were never in the files.
- Private sources (chats, mail, journal, keys). They were dropped entirely, dots included.
- The time of day. Sessions keep only their date.

What is left: the dots, their colours and links, the date of each session, and the broad area labels ("Thesis research", "Apps I build", "Courses & campus") so the map has some names on it.

Ask, search and the library need the engine on my Mac, so in this demo they say so and do nothing.

| Sphere | Hemisphere |
|---|---|
| ![Sphere view](img/2-sphere.jpg) | ![Hemisphere view](img/3-hemisphere.jpg) |

| The notice before the map | Today, with every title replaced |
|---|---|
| ![Notice screen](img/0-notice.jpg) | ![Today page](img/5-today.jpg) |

## How the demo is made

1. Prism's engine runs on my Mac and serves the map at `http://127.0.0.1:8765/api/field`.
2. [`tools/sanitize.py`](tools/sanitize.py) reads that map and writes `docs/snapshot.json`: dots, links, dates and area labels only, with private sources removed.
3. `docs/` is Prism's own production web build, opened in its read-only snapshot mode (the same mode the iPhone app uses when the Mac is not around), plus the notice screen in `docs/index.html`.

```bash
python3 tools/sanitize.py docs/snapshot.json
```

Prism's own code lives in a private repository.
