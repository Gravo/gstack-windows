# GStack Windows — AI Engineering Workflow

> Inspired by [Garry Tan's GStack](https://github.com/gstackio/gstack) (YC)  
> Adapted for Codex CLI on Windows 11

## Overview

GStack transforms your AI coding workflow into a virtual software engineering team.

### 7-Phase Sprint Workflow
```
Think → Plan → Build → Review → Test → Ship → Reflect
```

### 7 AI Roles
- 👔 **CEO / Product** — YC-style product direction
- 📊 **Engineering Manager** — Architecture & planning
- 🎨 **Senior Designer** — UX/UI review
- ⚡ **Senior Engineer** — Code quality review
- 🛡️ **QA Engineer** — Testing & bug detection
- ⚙️ **DevOps** — Deployment & release
- 💡 **Retro Facilitator** — Sprint retrospective

## Quick Start

```bash
pip install customtkinter
python gstack.py
# or double-click run.bat
```

## Features

1. **Sprint Dashboard** — Track your 7-phase sprint with progress visualization
2. **AI Roles** — Pre-built prompts for each role, copy directly to Codex CLI
3. **Task Manager** — Create, prioritize, and track tasks across sprint phases
4. **Codex Integration** — Detects Codex CLI, provides command templates per role
5. **Knowledge Base** — Store lessons learned, search sprint history, export reports

## Requirements

- Python 3.10+
- customtkinter (`pip install customtkinter`)
- Windows 11 (optimized for 1280x800+)
- Optional: Codex CLI for AI-assisted development

## Data

All data stored locally in `./data/`:
- `sprints.json` — Sprint history and state
- `tasks.json` — Task backlog
- `lessons.json` — Lessons learned
- `settings.json` — App configuration

## License

MIT
