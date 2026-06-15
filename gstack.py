"""
GStack Windows — AI Engineering Workflow Desktop Application
Inspired by Garry Tan's GStack (YC) for Claude Code / Codex CLI
"""

import customtkinter as ctk
import json
import os
import sys
import subprocess
import time
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

# ─── Paths ───────────────────────────────────────────────────────────────────
APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
SPRINTS_FILE = DATA_DIR / "sprints.json"
TASKS_FILE = DATA_DIR / "tasks.json"
LESSONS_FILE = DATA_DIR / "lessons.json"
SETTINGS_FILE = DATA_DIR / "settings.json"

# ─── Theme Colors ────────────────────────────────────────────────────────────
BG_DARK = "#0d1117"
BG_SURFACE = "#161b22"
BG_ELEVATED = "#1c2333"
BORDER_COLOR = "#30363d"
ACCENT = "#58a6ff"
ACCENT_HOVER = "#79b8ff"
GREEN = "#3fb950"
ORANGE = "#d29922"
RED = "#f85149"
PURPLE = "#bc8cff"
TEXT_PRIMARY = "#e6edf3"
TEXT_SECONDARY = "#8b949e"
TEXT_MUTED = "#484f58"

# ─── Sprint Phases ────────────────────────────────────────────────────────────
PHASES = [
    {"id": "think", "name": "Think", "icon": "🧠",
     "desc": "Define the problem, constraints, and success criteria.",
     "questions": [
         "What problem are we solving?",
         "Who is the user and what do they need?",
         "What are the constraints (time, tech, resources)?",
         "What does success look like?",
         "What are we NOT doing (scope boundaries)?",
     ]},
    {"id": "plan", "name": "Plan", "icon": "📋",
     "desc": "Design architecture, break down tasks, assign roles.",
     "questions": [
         "What's the technical approach?",
         "Can we break this into smaller tasks?",
         "What roles are needed for this sprint?",
         "What are the dependencies between tasks?",
         "What could go wrong? (risks & mitigations)",
     ]},
    {"id": "build", "name": "Build", "icon": "🔨",
     "desc": "Execute the plan — write code, implement features.",
     "questions": [
         "What task am I working on right now?",
         "Is the code following the plan?",
         "Am I creating tech debt I need to address?",
         "What's blocked or needs clarification?",
         "Have I documented key decisions?",
     ]},
    {"id": "review", "name": "Review", "icon": "🔍",
     "desc": "Code review, architecture check, quality assessment.",
     "questions": [
         "Does the code meet quality standards?",
         "Are there security concerns?",
         "Is the architecture sound?",
         "What would a senior engineer flag?",
         "Are there any bugs or edge cases?",
     ]},
    {"id": "test", "name": "Test", "icon": "🧪",
     "desc": "Verify everything works — unit tests, integration, manual.",
     "questions": [
         "Are all critical paths tested?",
         "What edge cases need coverage?",
         "Did we catch any bugs during review?",
         "Is the build green?",
         "What's the test coverage like?",
     ]},
    {"id": "ship", "name": "Ship", "icon": "🚀",
     "desc": "Deploy, release, and deliver to users.",
     "questions": [
         "Is everything ready for release?",
         "What's the deployment plan?",
         "Are there rollback procedures?",
         "Have we updated documentation?",
         "What's the release communication?",
     ]},
    {"id": "reflect", "name": "Reflect", "icon": "🔄",
     "desc": "Sprint retrospective — what went well, what to improve.",
     "questions": [
         "What went well this sprint?",
         "What could be improved?",
         "What lessons should we capture?",
         "What should we do differently next sprint?",
         "Are there processes worth automating?",
     ]},
]

# ─── AI Roles ───────────────────────────────────────────────────────────────
ROLES = [
    {"id": "ceo", "name": "CEO / Product", "icon": "👔", "color": PURPLE,
     "codex_cmd": "office-hours",
     "desc": "YC-style product direction questioning. Challenge assumptions, find product-market fit, pressure-test your vision.",
     "prompts": [
         "Walk me through your product vision. What's the one thing that matters most?",
         "Who exactly is your user? Not 'developers' — be specific.",
         "What would make someone switch from their current solution to yours?",
         "If you could only ship ONE feature this sprint, what would it be?",
         "What's your moat? Why can't someone copy this in a weekend?",
     ]},
    {"id": "em", "name": "Engineering Manager", "icon": "📊", "color": GREEN,
     "codex_cmd": "plan-eng-review",
     "desc": "Architecture and technical planning. Break down complexity, manage tradeoffs, ensure feasibility.",
     "prompts": [
         "Let's review the architecture. What are the main components and how do they interact?",
         "What are the technical risks? What could make this fail?",
         "Is this the right tech stack for the job? Justify each choice.",
         "What's the MVP timeline? Can we ship faster by cutting scope?",
         "Walk me through the data flow from user input to output.",
     ]},
    {"id": "designer", "name": "Senior Designer", "icon": "🎨", "color": "#f78166",
     "codex_cmd": "plan-design-review",
     "desc": "UX/UI review with scoring. Evaluate usability, accessibility, visual hierarchy.",
     "prompts": [
         "Walk me through the user journey. Where are the friction points?",
         "Is the information hierarchy clear? What draws attention first?",
         "Are there accessibility issues? Can someone use this with a screen reader?",
         "What's the mobile experience like? Responsive design considerations?",
         "Score this UI on a 1-10 scale for: usability, aesthetics, consistency.",
     ]},
    {"id": "senior", "name": "Senior Engineer", "icon": "⚡", "color": ACCENT,
     "codex_cmd": "review",
     "desc": "Code quality review. Catch bugs, suggest improvements, ensure best practices.",
     "prompts": [
         "Review this code for correctness, performance, and maintainability.",
         "Are there any security vulnerabilities here?",
         "What patterns or anti-patterns do you see?",
         "How would you refactor this for better testability?",
         "Rate code quality 1-10 and explain your scoring.",
     ]},
    {"id": "qa", "name": "QA Engineer", "icon": "🛡️", "color": ORANGE,
     "codex_cmd": "qa",
     "desc": "Testing and bug detection. Find what breaks, verify edge cases, ensure reliability.",
     "prompts": [
         "What test cases would you write for this feature?",
         "What edge cases could break this?",
         "Let's do a bug bash. What would you try to break?",
         "Is error handling comprehensive? What happens when X fails?",
         "What's your confidence level that this is production-ready?",
     ]},
    {"id": "devops", "name": "DevOps", "icon": "⚙️", "color": "#79c0ff",
     "codex_cmd": "ship",
     "desc": "Deployment and release management. Ensure smooth, safe, reversible deployments.",
     "prompts": [
         "Walk me through the deployment pipeline.",
         "What's the rollback plan if something goes wrong?",
         "Are there infrastructure bottlenecks or single points of failure?",
         "What monitoring and alerting do we need?",
         "Is this deployment safe to do during business hours?",
     ]},
    {"id": "retro", "name": "Retro Facilitator", "icon": "💡", "color": "#d2a8ff",
     "codex_cmd": "retro",
     "desc": "Sprint retrospective. What went well, what didn't, and what to change.",
     "prompts": [
         "What were the wins this sprint? Celebrate them.",
         "What were the biggest pain points or blockers?",
         "What's one process improvement we should make?",
         "Did we underestimate or overestimate anything?",
         "What should we carry forward and what should we drop?",
     ]},
]

# ─── Data helpers ─────────────────────────────────────────────────────────────
def load_json(path, default):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return default

def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

# ─── Main Application ──────────────────────────────────────────────────────
class GStackApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("GStack — AI Engineering Workflow")
        self.geometry("1280x800")
        self.minsize(1000, 650)
        self.configure(fg_color=BG_DARK)

        # CTk appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # State
        self.sprints = load_json(SPRINTS_FILE, {"active": None, "list": []})
        self.tasks = load_json(TASKS_FILE, [])
        self.lessons = load_json(LESSONS_FILE, [])
        self.settings = load_json(SETTINGS_FILE, {"codex_path": "codex"})

        # Build UI
        self._build_ui()

        # If no active sprint, show welcome
        if not self.sprints.get("active"):
            self._show_frame("welcome")

    # ── UI Construction ──────────────────────────────────────────────────
    def _build_ui(self):
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=BG_SURFACE)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar, height=60, corner_radius=0, fg_color=BG_SURFACE)
        logo_frame.pack(fill="x", pady=(0, 10))
        logo_frame.pack_propagate(False)
        ctk.CTkLabel(logo_frame, text="⚡ GStack", font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=ACCENT).pack(side="left", padx=16)

        # Nav buttons
        self.nav_buttons = {}
        nav_items = [
            ("sprint", "🏁 Sprint Dashboard"),
            ("roles", "👥 AI Roles"),
            ("tasks", "📋 Tasks"),
            ("knowledge", "📚 Knowledge Base"),
            ("settings", "⚙️ Settings"),
        ]
        for key, label in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w", height=42,
                fg_color="transparent", hover_color=BG_ELEVATED,
                text_color=TEXT_SECONDARY, font=ctk.CTkFont(size=14),
                command=lambda k=key: self._show_frame(k),
            )
            btn.pack(fill="x", padx=8, pady=1)
            self.nav_buttons[key] = btn

        # Version label
        ctk.CTkLabel(self.sidebar, text="v1.0.0 — GStack Windows",
                     font=ctk.CTkFont(size=10), text_color=TEXT_MUTED).pack(side="bottom", pady=10)

        # Content area
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_DARK)
        self.content.pack(side="right", fill="both", expand=True)

        # Frames dictionary
        self.frames = {}
        self._build_welcome()
        self._build_sprint()
        self._build_roles()
        self._build_tasks()
        self._build_knowledge()
        self._build_settings()

    def _show_frame(self, name):
        for key, frame in self.frames.items():
            frame.pack_forget()
        self.frames[name].pack(fill="both", expand=True)
        # Update nav highlight
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(fg_color=BG_ELEVATED, text_color=TEXT_PRIMARY)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)

    def _make_scroll_frame(self, parent):
        """Create a scrollable frame."""
        frame = ctk.CTkScrollableFrame(parent, fg_color=BG_DARK, corner_radius=0)
        frame.pack(fill="both", expand=True)
        return frame

    # ── Welcome Frame ────────────────────────────────────────────────────
    def _build_welcome(self):
        frame = ctk.CTkFrame(self.content, fg_color=BG_DARK)
        self.frames["welcome"] = frame

        inner = ctk.CTkFrame(frame, fg_color=BG_DARK)
        inner.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(inner, text="⚡", font=ctk.CTkFont(size=64), text_color=ACCENT).pack(pady=(0, 10))
        ctk.CTkLabel(inner, text="GStack", font=ctk.CTkFont(size=36, weight="bold"),
                     text_color=TEXT_PRIMARY).pack()
        ctk.CTkLabel(inner, text="AI Engineering Workflow for Windows",
                     font=ctk.CTkFont(size=16), text_color=TEXT_SECONDARY).pack(pady=(5, 20))
        ctk.CTkLabel(inner, text="Inspired by Garry Tan's GStack (YC)\nAdapted for Codex CLI on Windows 11",
                     font=ctk.CTkFont(size=13), text_color=TEXT_MUTED).pack(pady=(0, 30))

        btn = ctk.CTkButton(inner, text="🚀 Start New Sprint", width=250, height=48,
                             font=ctk.CTkFont(size=16, weight="bold"),
                             fg_color=ACCENT, hover_color=ACCENT_HOVER,
                             command=self._new_sprint)
        btn.pack(pady=5)

        # Show recent sprints
        recent = [s for s in self.sprints.get("list", []) if s.get("status") != "active"]
        if recent:
            ctk.CTkLabel(inner, text="Recent Sprints:", font=ctk.CTkFont(size=13),
                         text_color=TEXT_SECONDARY).pack(pady=(30, 5))
            for s in recent[-3:]:
                f = ctk.CTkFrame(inner, fg_color=BG_SURFACE, height=36, corner_radius=6)
                f.pack(fill="x", pady=2, padx=40)
                ctk.CTkLabel(f, text=f"  {s.get('name', 'Unnamed')}",
                             font=ctk.CTkFont(size=13), text_color=TEXT_PRIMARY,
                             anchor="w").pack(side="left", padx=8, pady=6)

    # ── Sprint Dashboard ──────────────────────────────────────────────────
    def _build_sprint(self):
        frame = ctk.CTkFrame(self.content, fg_color=BG_DARK)
        self.frames["sprint"] = frame

        # Header
        header = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=80, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        self.sprint_title_label = ctk.CTkLabel(header, text="Sprint Dashboard",
                                                font=ctk.CTkFont(size=22, weight="bold"),
                                                text_color=TEXT_PRIMARY)
        self.sprint_title_label.pack(side="left", padx=20, pady=10)

        btn_frame = ctk.CTkFrame(header, fg_color=BG_SURFACE)
        btn_frame.pack(side="right", padx=20)
        ctk.CTkButton(btn_frame, text="＋ New Sprint", width=120, height=34,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=self._new_sprint).pack(side="left", padx=4)
        ctk.CTkButton(btn_frame, text="📁 Load Sprint", width=120, height=34,
                      fg_color=BG_ELEVATED, hover_color=BORDER_COLOR,
                      command=self._load_sprint_dialog).pack(side="left", padx=4)

        # Phase progress bar
        self.phase_bar_frame = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=60, corner_radius=0)
        self.phase_bar_frame.pack(fill="x", pady=(1, 0))
        self.phase_bar_frame.pack_propagate(False)

        self.phase_labels = {}
        phase_container = ctk.CTkFrame(self.phase_bar_frame, fg_color=BG_SURFACE)
        phase_container.pack(fill="x", padx=20, pady=10)

        for i, p in enumerate(PHASES):
            box = ctk.CTkFrame(phase_container, fg_color=BG_ELEVATED, corner_radius=8, width=120, height=40)
            box.pack(side="left", padx=4, expand=True, fill="x")
            box.pack_propagate(False)
            lbl = ctk.CTkLabel(box, text=f"{p['icon']} {p['name']}",
                                font=ctk.CTkFont(size=11, weight="bold"),
                                text_color=TEXT_MUTED)
            lbl.pack(pady=8)
            self.phase_labels[p["id"]] = (box, lbl)
            if i < len(PHASES) - 1:
                ctk.CTkLabel(phase_container, text="→", text_color=TEXT_MUTED,
                             font=ctk.CTkFont(size=12)).pack(side="left")

        # Content area (scrollable)
        self.sprint_content = ctk.CTkScrollableFrame(frame, fg_color=BG_DARK, corner_radius=0)
        self.sprint_content.pack(fill="both", expand=True)

        # Placeholder
        self.sprint_placeholder = ctk.CTkLabel(self.sprint_content,
                                                text="No active sprint. Create a new sprint to begin.",
                                                font=ctk.CTkFont(size=16), text_color=TEXT_MUTED)
        self.sprint_placeholder.pack(pady=40)

    def _new_sprint(self):
        # Create new sprint
        sprint_id = datetime.now().strftime("%Y%m%d-%H%M%S")
        sprint_name = f"Sprint {sprint_id}"
        sprint = {
            "id": sprint_id,
            "name": sprint_name,
            "created": datetime.now().isoformat(),
            "status": "active",
            "current_phase": 0,
            "phase_notes": {},
            "role_outputs": {},
        }
        for p in PHASES:
            sprint["phase_notes"][p["id"]] = ""
        self.sprints["active"] = sprint
        self.sprints["list"].append(sprint)
        save_json(SPRINTS_FILE, self.sprints)
        self._refresh_sprint()
        self._show_frame("sprint")

    def _load_sprint_dialog(self):
        if not self.sprints.get("list"):
            messagebox.showinfo("GStack", "No sprints found.")
            return
        names = [s.get("name", s["id"]) for s in self.sprints["list"]]
        # Simple selection via entry
        win = ctk.CTkToplevel(self)
        win.title("Load Sprint")
        win.geometry("400x500")
        win.configure(fg_color=BG_SURFACE)
        scroll = ctk.CTkScrollableFrame(win, fg_color=BG_SURFACE)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        for s in self.sprints["list"]:
            status_color = GREEN if s.get("status") == "active" else TEXT_SECONDARY
            f = ctk.CTkFrame(scroll, fg_color=BG_ELEVATED, corner_radius=8, height=44)
            f.pack(fill="x", pady=3)
            f.pack_propagate(False)
            ctk.CTkLabel(f, text=f"  {s.get('name', s['id'])}  ({s.get('status', 'unknown')})",
                         font=ctk.CTkFont(size=13), text_color=status_color,
                         anchor="w").pack(side="left", padx=8, pady=8)
            btn = ctk.CTkButton(f, text="Load", width=60, height=28,
                                fg_color=ACCENT, hover_color=ACCENT_HOVER,
                                command=lambda sp=s: [self._set_active_sprint(sp), win.destroy()])
            btn.pack(side="right", padx=8)

    def _set_active_sprint(self, sprint):
        self.sprints["active"] = sprint
        save_json(SPRINTS_FILE, self.sprints)
        self._refresh_sprint()

    def _refresh_sprint(self):
        sprint = self.sprints.get("active")
        if not sprint:
            return

        self.sprint_title_label.configure(text=f"🏁 {sprint.get('name', 'Sprint')}")

        # Update phase bar
        current = sprint.get("current_phase", 0)
        for i, p in enumerate(PHASES):
            box, lbl = self.phase_labels[p["id"]]
            if i < current:
                box.configure(fg_color="#1a3a2a")
                lbl.configure(text_color=GREEN)
            elif i == current:
                box.configure(fg_color="#1a2a4a")
                lbl.configure(text_color=ACCENT)
            else:
                box.configure(fg_color=BG_ELEVATED)
                lbl.configure(text_color=TEXT_MUTED)

        # Update content
        self.sprint_placeholder.pack_forget()
        for w in self.sprint_content.winfo_children():
            w.destroy()

        # Sprint name edit
        name_frame = ctk.CTkFrame(self.sprint_content, fg_color=BG_SURFACE, corner_radius=8)
        name_frame.pack(fill="x", padx=20, pady=(15, 5))
        self.sprint_name_entry = ctk.CTkEntry(name_frame, placeholder_text="Sprint Name",
                                               font=ctk.CTkFont(size=16, weight="bold"),
                                               fg_color=BG_ELEVATED, border_color=BORDER_COLOR,
                                               text_color=TEXT_PRIMARY, height=40)
        self.sprint_name_entry.insert(0, sprint.get("name", ""))
        self.sprint_name_entry.pack(fill="x", padx=10, pady=10)
        self.sprint_name_entry.bind("<Return>", lambda e: self._update_sprint_name())

        # Phase detail
        phase = PHASES[current]
        phase_frame = ctk.CTkFrame(self.sprint_content, fg_color=BG_SURFACE, corner_radius=10)
        phase_frame.pack(fill="x", padx=20, pady=10)

        # Phase header
        ph_header = ctk.CTkFrame(phase_frame, fg_color=BG_SURFACE, corner_radius=10)
        ph_header.pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(ph_header, text=f"{phase['icon']}  Phase {current+1}: {phase['name']}",
                     font=ctk.CTkFont(size=20, weight="bold"), text_color=ACCENT,
                     anchor="w").pack(side="left")

        # Phase description
        ctk.CTkLabel(phase_frame, text=phase["desc"], font=ctk.CTkFont(size=14),
                     text_color=TEXT_SECONDARY, anchor="w", wraplength=800,
                     justify="left").pack(fill="x", padx=15, pady=5)

        # Key questions
        ctk.CTkLabel(phase_frame, text="Key Questions:", font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=15, pady=(10, 3))
        for q in phase["questions"]:
            ctk.CTkLabel(phase_frame, text=f"  ❓ {q}", font=ctk.CTkFont(size=13),
                         text_color=TEXT_SECONDARY, anchor="w", wraplength=800,
                         justify="left").pack(fill="x", padx=15, pady=1)

        # Notes area
        ctk.CTkLabel(phase_frame, text="Your Notes:", font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=15, pady=(15, 5))

        self.phase_textbox = ctk.CTkTextbox(phase_frame, height=150, font=ctk.CTkFont(size=13),
                                              fg_color=BG_ELEVATED, border_color=BORDER_COLOR,
                                              text_color=TEXT_PRIMARY, corner_radius=8,
                                              wrap="word")
        self.phase_textbox.pack(fill="x", padx=15, pady=(0, 5))
        existing_notes = sprint.get("phase_notes", {}).get(phase["id"], "")
        if existing_notes:
            self.phase_textbox.insert("1.0", existing_notes)

        # Action buttons
        btn_frame = ctk.CTkFrame(phase_frame, fg_color=BG_SURFACE)
        btn_frame.pack(fill="x", padx=15, pady=(5, 15))

        if current > 0:
            ctk.CTkButton(btn_frame, text="← Previous Phase", width=150, height=38,
                          fg_color=BG_ELEVATED, hover_color=BORDER_COLOR,
                          command=lambda: self._goto_phase(current - 1)).pack(side="left")

        ctk.CTkButton(btn_frame, text="💾 Save Notes", width=130, height=38,
                      fg_color=BG_ELEVATED, hover_color=BORDER_COLOR,
                      command=self._save_phase_notes).pack(side="right")

        if current < len(PHASES) - 1:
            ctk.CTkButton(btn_frame, text=f"Next Phase → ({PHASES[current+1]['icon']} {PHASES[current+1]['name']})",
                          width=200, height=38, fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          command=lambda: self._goto_phase(current + 1)).pack(side="right", padx=10)
        else:
            ctk.CTkButton(btn_frame, text="✅ Complete Sprint", width=160, height=38,
                          fg_color=GREEN, hover_color="#2ea043",
                          command=self._complete_sprint).pack(side="right", padx=10)

        # Generate Codex prompt button
        prompt_frame = ctk.CTkFrame(phase_frame, fg_color=BG_ELEVATED, corner_radius=8)
        prompt_frame.pack(fill="x", padx=15, pady=(0, 15))
        ctk.CTkLabel(prompt_frame, text="💡 Codex CLI Prompt for this phase:",
                     font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY).pack(side="left", padx=10, pady=8)
        ctk.CTkButton(prompt_frame, text="📋 Copy", width=70, height=28,
                      fg_color=BG_SURFACE, hover_color=BORDER_COLOR,
                      command=lambda: self._copy_phase_prompt(current)).pack(side="right", padx=10)

    def _goto_phase(self, index):
        self._save_phase_notes()
        sprint = self.sprints.get("active")
        if sprint:
            sprint["current_phase"] = index
            save_json(SPRINTS_FILE, self.sprints)
        self._refresh_sprint()

    def _save_phase_notes(self):
        sprint = self.sprints.get("active")
        if not sprint or not hasattr(self, 'phase_textbox'):
            return
        try:
            notes = self.phase_textbox.get("1.0", "end").strip()
            phase = PHASES[sprint["current_phase"]]
            sprint.setdefault("phase_notes", {})[phase["id"]] = notes
            save_json(SPRINTS_FILE, self.sprints)
        except Exception:
            pass

    def _update_sprint_name(self):
        sprint = self.sprints.get("active")
        if not sprint or not hasattr(self, 'sprint_name_entry'):
            return
        new_name = self.sprint_name_entry.get().strip()
        if new_name:
            sprint["name"] = new_name
            save_json(SPRINTS_FILE, self.sprints)

    def _complete_sprint(self):
        self._save_phase_notes()
        sprint = self.sprints.get("active")
        if sprint:
            sprint["status"] = "completed"
            sprint["completed"] = datetime.now().isoformat()
            # Also update in list
            for i, s in enumerate(self.sprints["list"]):
                if s["id"] == sprint["id"]:
                    self.sprints["list"][i] = sprint
            self.sprints["active"] = None
            save_json(SPRINTS_FILE, self.sprints)
        messagebox.showinfo("GStack", "🎉 Sprint completed! Check Knowledge Base for the summary.")
        self._show_frame("welcome")

    def _copy_phase_prompt(self, phase_idx):
        phase = PHASES[phase_idx]
        sprint = self.sprints.get("active")
        name = sprint.get("name", "Sprint") if sprint else "Sprint"
        prompt = f"""# GStack Sprint: {name} — Phase {phase_idx+1}: {phase['name']}

## Description
{phase['desc']}

## Key Questions to Address
{chr(10).join(f"- {q}" for q in phase['questions'])}

## Context
Sprint Phase: {phase_idx+1}/7
Current tasks: Review the sprint plan for details.

Please help me work through this phase systematically."""
        self.clipboard_clear()
        self.clipboard_append(prompt)
        messagebox.showinfo("GStack", "📋 Prompt copied to clipboard!")

    # ── AI Roles Panel ────────────────────────────────────────────────────
    def _build_roles(self):
        frame = ctk.CTkFrame(self.content, fg_color=BG_DARK)
        self.frames["roles"] = frame

        # Header
        header = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="👥 AI Roles — GStack Virtual Team",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=TEXT_PRIMARY).pack(side="left", padx=20, pady=12)

        # Codex status
        self.codex_status_label = ctk.CTkLabel(header, text="Checking Codex CLI...",
                                                 font=ctk.CTkFont(size=12),
                                                 text_color=TEXT_MUTED)
        self.codex_status_label.pack(side="right", padx=20)

        # Roles grid
        self.roles_scroll = ctk.CTkScrollableFrame(frame, fg_color=BG_DARK, corner_radius=0)
        self.roles_scroll.pack(fill="both", expand=True)

        self.role_widgets = {}
        for role in ROLES:
            self._create_role_card(role)

        # Check codex after UI built
        self.after(500, self._check_codex)

    def _create_role_card(self, role):
        card = ctk.CTkFrame(self.roles_scroll, fg_color=BG_SURFACE, corner_radius=12,
                            border_width=1, border_color=BORDER_COLOR)
        card.pack(fill="x", padx=20, pady=8)

        # Header row
        header = ctk.CTkFrame(card, fg_color=BG_SURFACE)
        header.pack(fill="x", padx=15, pady=(12, 5))
        ctk.CTkLabel(header, text=f"{role['icon']}  {role['name']}",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=role.get("color", ACCENT)).pack(side="left")
        ctk.CTkLabel(header, text=f"Codex: /{role['codex_cmd']}",
                     font=ctk.CTkFont(size=11), text_color=TEXT_MUTED).pack(side="right")

        # Description
        ctk.CTkLabel(card, text=role["desc"], font=ctk.CTkFont(size=13),
                     text_color=TEXT_SECONDARY, anchor="w", wraplength=900,
                     justify="left").pack(fill="x", padx=15, pady=3)

        # Prompts (expandable)
        prompts_btn = ctk.CTkButton(card, text="💬 Show Sample Prompts", width=180, height=30,
                                    fg_color=BG_ELEVATED, hover_color=BORDER_COLOR,
                                    font=ctk.CTkFont(size=12),
                                    command=lambda r=role: self._toggle_role_prompts(r))
        prompts_btn.pack(anchor="w", padx=15, pady=(5, 3))

        prompts_container = ctk.CTkFrame(card, fg_color=BG_ELEVATED, corner_radius=8)
        # Initially hidden
        self.role_widgets[role["id"]] = {"prompts_frame": prompts_container, "shown": False}

        # Action buttons
        btn_row = ctk.CTkFrame(card, fg_color=BG_SURFACE)
        btn_row.pack(fill="x", padx=15, pady=(5, 12))

        ctk.CTkButton(btn_row, text="📋 Copy Codex Command", width=160, height=32,
                      fg_color=role.get("color", ACCENT), hover_color=ACCENT_HOVER,
                      font=ctk.CTkFont(size=12),
                      command=lambda r=role: self._copy_codex_cmd(r)).pack(side="left")

        ctk.CTkButton(btn_row, text="📝 Custom Prompt", width=140, height=32,
                      fg_color=BG_ELEVATED, hover_color=BORDER_COLOR,
                      font=ctk.CTkFont(size=12),
                      command=lambda r=role: self._custom_prompt_dialog(r)).pack(side="left", padx=8)

    def _toggle_role_prompts(self, role):
        wid = self.role_widgets[role["id"]]
        if wid["shown"]:
            wid["prompts_frame"].pack_forget()
            wid["shown"] = False
        else:
            # Clear and rebuild
            for w in wid["prompts_frame"].winfo_children():
                w.destroy()
            for p in role["prompts"]:
                row = ctk.CTkFrame(wid["prompts_frame"], fg_color=BG_ELEVATED)
                row.pack(fill="x", padx=8, pady=2)
                ctk.CTkLabel(row, text=f'  "{p}"', font=ctk.CTkFont(size=12),
                             text_color=TEXT_SECONDARY, anchor="w", wraplength=800,
                             justify="left").pack(side="left", padx=5, pady=4)
                ctk.CTkButton(row, text="📋", width=30, height=24,
                              fg_color=BG_SURFACE, hover_color=BORDER_COLOR,
                              command=lambda pr=p: self._copy_text(pr)).pack(side="right", padx=8)
            wid["prompts_frame"].pack(fill="x", padx=15, pady=(0, 5))
            wid["shown"] = True

    def _copy_codex_cmd(self, role):
        cmd = f"/{role['codex_cmd']}"
        self.clipboard_clear()
        self.clipboard_append(cmd)
        messagebox.showinfo("GStack", f"📋 Copied: {cmd}")

    def _copy_text(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)

    def _custom_prompt_dialog(self, role):
        win = ctk.CTkToplevel(self)
        win.title(f"Custom Prompt — {role['name']}")
        win.geometry("600x450")
        win.configure(fg_color=BG_SURFACE)

        ctk.CTkLabel(win, text=f"{role['icon']} {role['name']} — Custom Prompt",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=role.get("color", ACCENT)).pack(padx=20, pady=(15, 5))
        ctk.CTkLabel(win, text="Write a custom prompt for this role, then copy it to use in Codex CLI.",
                     font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY).pack(padx=20, pady=(0, 10))

        textbox = ctk.CTkTextbox(win, font=ctk.CTkFont(size=13), fg_color=BG_ELEVATED,
                                  border_color=BORDER_COLOR, text_color=TEXT_PRIMARY,
                                  corner_radius=8, wrap="word")
        textbox.pack(fill="both", expand=True, padx=20, pady=5)

        # Pre-fill with role context
        template = f"""Role: {role['name']}
Expertise: {role['desc']}

Please act as a {role['name'].lower()} and provide your analysis.

[Describe your specific context here]"""
        textbox.insert("1.0", template)

        ctk.CTkButton(win, text="📋 Copy to Clipboard", width=200, height=38,
                      fg_color=role.get("color", ACCENT), hover_color=ACCENT_HOVER,
                      command=lambda: [self.clipboard_clear(), self.clipboard_append(textbox.get("1.0", "end")),
                                       win.destroy()]).pack(pady=10)

    def _check_codex(self):
        try:
            result = subprocess.run(["codex", "--version"], capture_output=True, text=True,
                                     timeout=5, shell=True)
            if result.returncode == 0:
                ver = result.stdout.strip() or result.stderr.strip()
                self.codex_status_label.configure(text=f"Codex CLI: ✅ {ver}", text_color=GREEN)
            else:
                self.codex_status_label.configure(text="Codex CLI: ❌ Not found", text_color=RED)
        except Exception:
            self.codex_status_label.configure(text="Codex CLI: ❌ Not detected", text_color=RED)

    # ── Tasks Panel ──────────────────────────────────────────────────────
    def _build_tasks(self):
        frame = ctk.CTkFrame(self.content, fg_color=BG_DARK)
        self.frames["tasks"] = frame

        # Header
        header = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="📋 Task Manager",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=TEXT_PRIMARY).pack(side="left", padx=20, pady=12)

        ctk.CTkButton(header, text="＋ New Task", width=120, height=34,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=self._new_task_dialog).pack(side="right", padx=20, pady=12)

        # Task list
        self.tasks_scroll = ctk.CTkScrollableFrame(frame, fg_color=BG_DARK, corner_radius=0)
        self.tasks_scroll.pack(fill="both", expand=True)

        self.tasks_widgets = []

    def _refresh_tasks(self):
        for w in self.tasks_scroll.winfo_children():
            w.destroy()
        self.tasks_widgets = []

        # Filter/sort
        active = [t for t in self.tasks if t.get("status") != "deleted"]
        active.sort(key=lambda t: {"high": 0, "medium": 1, "low": 2}.get(t.get("priority", "medium"), 1))

        if not active:
            ctk.CTkLabel(self.tasks_scroll, text="No tasks yet. Click '+ New Task' to add one.",
                         font=ctk.CTkFont(size=14), text_color=TEXT_MUTED).pack(pady=40)

        for task in active:
            self._create_task_row(task)

    def _create_task_row(self, task):
        priority_colors = {"high": RED, "medium": ORANGE, "low": TEXT_MUTED}
        status_colors = {"todo": TEXT_MUTED, "in-progress": ACCENT, "done": GREEN}
        status_labels = {"todo": "⬜", "in-progress": "🔄", "done": "✅"}

        row = ctk.CTkFrame(self.tasks_scroll, fg_color=BG_SURFACE, corner_radius=8,
                           border_width=1, border_color=BORDER_COLOR)
        row.pack(fill="x", padx=20, pady=3)

        # Status toggle
        status_btn = ctk.CTkButton(row, text=status_labels.get(task.get("status", "todo"), "⬜"),
                                   width=36, height=36, fg_color=BG_ELEVATED, hover_color=BORDER_COLOR,
                                   font=ctk.CTkFont(size=14),
                                   command=lambda t=task: self._cycle_task_status(t))
        status_btn.pack(side="left", padx=(10, 5), pady=8)

        # Task info
        info = ctk.CTkFrame(row, fg_color=BG_SURFACE)
        info.pack(side="left", fill="x", expand=True, padx=5, pady=8)

        ctk.CTkLabel(info, text=task.get("title", "Untitled"),
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT_PRIMARY if task.get("status") != "done" else TEXT_MUTED,
                     anchor="w").pack(side="left")

        # Priority badge
        pri_color = priority_colors.get(task.get("priority", "medium"), TEXT_MUTED)
        pri_frame = ctk.CTkFrame(row, fg_color=BG_ELEVATED, corner_radius=4, width=70)
        pri_frame.pack(side="left", padx=5, pady=8)
        pri_frame.pack_propagate(False)
        ctk.CTkLabel(pri_frame, text=task.get("priority", "medium").upper(),
                     font=ctk.CTkFont(size=10, weight="bold"), text_color=pri_color).pack(pady=6)

        # Phase badge
        if task.get("phase"):
            ph_frame = ctk.CTkFrame(row, fg_color=BG_ELEVATED, corner_radius=4, width=80)
            ph_frame.pack(side="left", padx=5, pady=8)
            ph_frame.pack_propagate(False)
            ctk.CTkLabel(ph_frame, text=task.get("phase", ""),
                         font=ctk.CTkFont(size=10), text_color=TEXT_SECONDARY).pack(pady=6)

        # Delete
        ctk.CTkButton(row, text="🗑️", width=36, height=36, fg_color=BG_ELEVATED,
                      hover_color=RED, font=ctk.CTkFont(size=12),
                      command=lambda t=task: self._delete_task(t)).pack(side="right", padx=(5, 10), pady=8)

        self.tasks_widgets.append(row)

    def _cycle_task_status(self, task):
        cycle = {"todo": "in-progress", "in-progress": "done", "done": "todo"}
        task["status"] = cycle.get(task.get("status", "todo"), "todo")
        save_json(TASKS_FILE, self.tasks)
        self._refresh_tasks()

    def _delete_task(self, task):
        task["status"] = "deleted"
        save_json(TASKS_FILE, self.tasks)
        self._refresh_tasks()

    def _new_task_dialog(self):
        win = ctk.CTkToplevel(self)
        win.title("New Task")
        win.geometry("500x400")
        win.configure(fg_color=BG_SURFACE)
        win.grab_set()

        ctk.CTkLabel(win, text="📋 New Task", font=ctk.CTkFont(size=18, weight="bold"),
                     text_color=TEXT_PRIMARY).pack(padx=20, pady=(20, 15))

        ctk.CTkLabel(win, text="Title:", font=ctk.CTkFont(size=13), text_color=TEXT_SECONDARY,
                     anchor="w").pack(fill="x", padx=30)
        title_entry = ctk.CTkEntry(win, placeholder_text="What needs to be done?",
                                    font=ctk.CTkFont(size=14), fg_color=BG_ELEVATED,
                                    border_color=BORDER_COLOR, text_color=TEXT_PRIMARY, height=38)
        title_entry.pack(fill="x", padx=30, pady=(0, 10))

        ctk.CTkLabel(win, text="Priority:", font=ctk.CTkFont(size=13), text_color=TEXT_SECONDARY,
                     anchor="w").pack(fill="x", padx=30)
        pri_frame = ctk.CTkFrame(win, fg_color=BG_SURFACE)
        pri_frame.pack(fill="x", padx=30, pady=(0, 10))
        priority_var = ctk.StringVar(value="medium")
        for val, color, label in [("high", RED, "🔴 High"), ("medium", ORANGE, "🟡 Medium"), ("low", TEXT_MUTED, "🟢 Low")]:
            ctk.CTkRadioButton(pri_frame, text=label, variable=priority_var, value=val,
                              font=ctk.CTkFont(size=13), text_color=color,
                              fg_color=color, hover_color=color).pack(side="left", padx=10)

        ctk.CTkLabel(win, text="Sprint Phase:", font=ctk.CTkFont(size=13), text_color=TEXT_SECONDARY,
                     anchor="w").pack(fill="x", padx=30)
        phase_menu = ctk.CTkOptionMenu(win,
                                         values=[""] + [p["name"] for p in PHASES],
                                         fg_color=BG_ELEVATED, button_color=BG_ELEVATED,
                                         button_hover_color=BORDER_COLOR,
                                         text_color=TEXT_PRIMARY, font=ctk.CTkFont(size=13))
        phase_menu.pack(fill="x", padx=30, pady=(0, 15))

        def add():
            title = title_entry.get().strip()
            if not title:
                messagebox.showwarning("GStack", "Please enter a task title.")
                return
            new_task = {
                "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
                "title": title,
                "priority": priority_var.get(),
                "phase": phase_menu.get(),
                "status": "todo",
                "created": datetime.now().isoformat(),
            }
            self.tasks.append(new_task)
            save_json(TASKS_FILE, self.tasks)
            self._refresh_tasks()
            win.destroy()

        ctk.CTkButton(win, text="✅ Add Task", width=150, height=40,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=add).pack(pady=10)

    # ── Knowledge Base ────────────────────────────────────────────────────
    def _build_knowledge(self):
        frame = ctk.CTkFrame(self.content, fg_color=BG_DARK)
        self.frames["knowledge"] = frame

        # Header
        header = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="📚 Knowledge Base",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=TEXT_PRIMARY).pack(side="left", padx=20, pady=12)

        ctk.CTkButton(header, text="📝 New Lesson", width=130, height=34,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=self._new_lesson_dialog).pack(side="right", padx=20, pady=12)
        ctk.CTkButton(header, text="📊 Export Report", width=130, height=34,
                      fg_color=BG_ELEVATED, hover_color=BORDER_COLOR,
                      command=self._export_report).pack(side="right", padx=5, pady=12)

        # Search
        search_frame = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=50, corner_radius=0)
        search_frame.pack(fill="x")
        search_frame.pack_propagate(False)
        self.kb_search = ctk.CTkEntry(search_frame, placeholder_text="🔍 Search lessons and sprint history...",
                                       font=ctk.CTkFont(size=13), fg_color=BG_ELEVATED,
                                       border_color=BORDER_COLOR, text_color=TEXT_PRIMARY, height=34)
        self.kb_search.pack(fill="x", padx=20, pady=8)
        self.kb_search.bind("<KeyRelease>", lambda e: self._filter_knowledge())

        # Tabs
        tab_frame = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=44, corner_radius=0)
        tab_frame.pack(fill="x")
        self.kb_tab_var = ctk.StringVar(value="lessons")
        for val, label in [("lessons", "📝 Lessons Learned"), ("history", "📅 Sprint History")]:
            ctk.CTkRadioButton(tab_frame, text=label, variable=self.kb_tab_var, value=val,
                               font=ctk.CTkFont(size=13), text_color=TEXT_SECONDARY,
                               fg_color=ACCENT, hover_color=ACCENT).pack(side="left", padx=20, pady=8)
        self.kb_tab_var.trace_add("write", lambda *a: self._filter_knowledge())

        # Content
        self.kb_scroll = ctk.CTkScrollableFrame(frame, fg_color=BG_DARK, corner_radius=0)
        self.kb_scroll.pack(fill="both", expand=True)

    def _filter_knowledge(self):
        for w in self.kb_scroll.winfo_children():
            w.destroy()
        query = self.kb_search.get().lower() if hasattr(self, 'kb_search') else ""
        tab = self.kb_tab_var.get()

        if tab == "lessons":
            items = [l for l in self.lessons if l.get("deleted") != True]
            if query:
                items = [l for l in items if query in l.get("text", "").lower() or query in l.get("tags", "").lower()]
            if not items:
                ctk.CTkLabel(self.kb_scroll, text="No lessons yet. Capture learnings from your sprints!",
                             font=ctk.CTkFont(size=14), text_color=TEXT_MUTED).pack(pady=40)
                return
            for lesson in items:
                card = ctk.CTkFrame(self.kb_scroll, fg_color=BG_SURFACE, corner_radius=8,
                                    border_width=1, border_color=BORDER_COLOR)
                card.pack(fill="x", padx=20, pady=4)
                ctk.CTkLabel(card, text=f"💡 {lesson.get('text', 'No text')}",
                             font=ctk.CTkFont(size=13), text_color=TEXT_PRIMARY,
                             anchor="w", wraplength=800, justify="left").pack(fill="x", padx=12, pady=(10, 2))
                if lesson.get("tags"):
                    ctk.CTkLabel(card, text=f"  Tags: {lesson.get('tags', '')}",
                                 font=ctk.CTkFont(size=11), text_color=TEXT_MUTED,
                                 anchor="w").pack(fill="x", padx=12)
                date_str = lesson.get("date", "")
                if date_str:
                    ctk.CTkLabel(card, text=f"  {date_str}",
                                 font=ctk.CTkFont(size=10), text_color=TEXT_MUTED,
                                 anchor="w").pack(fill="x", padx=12, pady=(0, 8))
        else:
            # Sprint history
            items = [s for s in self.sprints.get("list", []) if s.get("status") != "active"]
            if not items:
                ctk.CTkLabel(self.kb_scroll, text="No completed sprints yet.",
                             font=ctk.CTkFont(size=14), text_color=TEXT_MUTED).pack(pady=40)
                return
            for sprint in items[-20:]:
                card = ctk.CTkFrame(self.kb_scroll, fg_color=BG_SURFACE, corner_radius=8,
                                    border_width=1, border_color=BORDER_COLOR)
                card.pack(fill="x", padx=20, pady=4)
                status_icon = "✅" if sprint.get("status") == "completed" else "⏸️"
                ctk.CTkLabel(card, text=f"{status_icon} {sprint.get('name', sprint['id'])}",
                             font=ctk.CTkFont(size=14, weight="bold"),
                             text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=12, pady=(10, 2))
                created = sprint.get("created", "")[:19]
                completed = sprint.get("completed", "")[:19]
                ctk.CTkLabel(card, text=f"  Created: {created}  |  Completed: {completed}",
                             font=ctk.CTkFont(size=11), text_color=TEXT_MUTED,
                             anchor="w").pack(fill="x", padx=12, pady=(0, 8))

    def _new_lesson_dialog(self):
        win = ctk.CTkToplevel(self)
        win.title("Capture Lesson")
        win.geometry("500x400")
        win.configure(fg_color=BG_SURFACE)
        win.grab_set()

        ctk.CTkLabel(win, text="💡 Capture a Lesson Learned",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color=TEXT_PRIMARY).pack(padx=20, pady=(20, 15))

        ctk.CTkEntry(win, placeholder_text="What did you learn?",
                     font=ctk.CTkFont(size=14), fg_color=BG_ELEVATED,
                     border_color=BORDER_COLOR, text_color=TEXT_PRIMARY, height=38).pack(fill="x", padx=30, pady=(0, 10))

        ctk.CTkEntry(win, placeholder_text="Tags (comma-separated, e.g. architecture, testing)",
                     font=ctk.CTkFont(size=13), fg_color=BG_ELEVATED,
                     border_color=BORDER_COLOR, text_color=TEXT_PRIMARY, height=34).pack(fill="x", padx=30, pady=(0, 10))

        ctk.CTkTextbox(win, font=ctk.CTkFont(size=13), fg_color=BG_ELEVATED,
                       border_color=BORDER_COLOR, text_color=TEXT_PRIMARY, height=120).pack(fill="both", expand=True, padx=30, pady=(0, 10))

        # Save shortcut (Ctrl+S)
        def save():
            text = win.winfo_children()[1].get().strip()
            if not text:
                messagebox.showwarning("GStack", "Please enter a lesson.")
                return
            tags = win.winfo_children()[2].get().strip()
            self.lessons.append({
                "text": text,
                "tags": tags,
                "date": datetime.now().isoformat(),
            })
            save_json(LESSONS_FILE, self.lessons)
            self._filter_knowledge()
            win.destroy()

        ctk.CTkButton(win, text="💾 Save Lesson", width=150, height=40,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, command=save).pack(pady=10)

    def _export_report(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("Text", "*.txt")],
            title="Export Report",
            initialfile=f"gstack-report-{datetime.now().strftime('%Y%m%d')}.md",
        )
        if not filepath:
            return
        lines = ["# GStack Sprint Report\n",
                 f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"]
        # Sprints
        lines.append("## Sprint History\n")
        for s in self.sprints.get("list", []):
            lines.append(f"### {s.get('name', s['id'])} ({s.get('status', 'unknown')})\n")
            lines.append(f"- Created: {s.get('created', 'N/A')}")
            lines.append(f"- Completed: {s.get('completed', 'N/A')}")
            lines.append(f"- Phases completed: {s.get('current_phase', 0)}/{len(PHASES)}\n")
        # Tasks
        lines.append("## Tasks\n")
        for t in self.tasks:
            if t.get("status") != "deleted":
                lines.append(f"- [{'x' if t.get('status')=='done' else ' '}] {t.get('title','')} "
                             f"(priority: {t.get('priority','medium')}, phase: {t.get('phase','N/A')})")
        # Lessons
        lines.append("\n## Lessons Learned\n")
        for l in self.lessons:
            if l.get("deleted") != True:
                lines.append(f"- 💡 {l.get('text', '')} (tags: {l.get('tags', '')})")

        Path(filepath).write_text("\n".join(lines), encoding="utf-8")
        messagebox.showinfo("GStack", f"Report exported to:\n{filepath}")

    # ── Settings ─────────────────────────────────────────────────────────
    def _build_settings(self):
        frame = ctk.CTkFrame(self.content, fg_color=BG_DARK)
        self.frames["settings"] = frame

        header = ctk.CTkFrame(frame, fg_color=BG_SURFACE, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="⚙️ Settings",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=TEXT_PRIMARY).pack(side="left", padx=20, pady=12)

        scroll = self._make_scroll_frame(frame)

        # Codex CLI path
        ctk.CTkLabel(scroll, text="Codex CLI Path", font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=20, pady=(20, 5))
        ctk.CTkLabel(scroll, text="Path to your Codex CLI executable (e.g. codex, C:\\path\\to\\codex.exe)",
                     font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=20)
        codex_entry = ctk.CTkEntry(scroll, placeholder_text="codex",
                                    font=ctk.CTkFont(size=13), fg_color=BG_ELEVATED,
                                    border_color=BORDER_COLOR, text_color=TEXT_PRIMARY, height=38)
        codex_entry.pack(fill="x", padx=20, pady=10)
        codex_entry.insert(0, self.settings.get("codex_path", "codex"))

        def save_codex():
            self.settings["codex_path"] = codex_entry.get().strip()
            save_json(SETTINGS_FILE, self.settings)
            self._check_codex()
            messagebox.showinfo("GStack", "Settings saved!")

        ctk.CTkButton(scroll, text="💾 Save Settings", width=160, height=38,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, command=save_codex).pack(padx=20, pady=10,
                                                                                          anchor="w")

        # Data management
        ctk.CTkLabel(scroll, text="Data Management", font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=20, pady=(30, 5))

        data_info = ctk.CTkFrame(scroll, fg_color=BG_SURFACE, corner_radius=8)
        data_info.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(data_info, text=f"  📁 Data directory: {DATA_DIR}",
                     font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY,
                     anchor="w").pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(data_info, text=f"  📄 Sprints: {len(self.sprints.get('list', []))}  |  "
                                     f"Tasks: {len(self.tasks)}  |  Lessons: {len(self.lessons)}",
                     font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY,
                     anchor="w").pack(fill="x", padx=10, pady=(0, 10))

        # About
        ctk.CTkLabel(scroll, text="About", font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=20, pady=(30, 5))
        about = ctk.CTkFrame(scroll, fg_color=BG_SURFACE, corner_radius=8)
        about.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(about, text="  ⚡ GStack Windows v1.0.0\n"
                                 "  Inspired by Garry Tan's GStack (YC)\n"
                                 "  AI Engineering Workflow for Codex CLI on Windows 11\n\n"
                                 "  7-Phase Sprint: Think → Plan → Build → Review → Test → Ship → Reflect\n"
                                 "  7 AI Roles: CEO, Eng Manager, Designer, Engineer, QA, DevOps, Retro",
                     font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY,
                     anchor="w", justify="left").pack(fill="x", padx=10, pady=10)

    # ── Frame show override (refresh content on show) ───────────────────
    def _show_frame(self, name):
        super_method = getattr(self, '_show_frame_original', None)
        # Refresh tasks/knowledge when showing
        if name == "tasks":
            self._refresh_tasks()
        elif name == "knowledge":
            self._filter_knowledge()
        elif name == "sprint":
            if self.sprints.get("active"):
                self._refresh_sprint()
            else:
                self._show_frame.__wrapped__(name)
                return
        # Call original
        for key, frame in self.frames.items():
            frame.pack_forget()
        self.frames[name].pack(fill="both", expand=True)
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(fg_color=BG_ELEVATED, text_color=TEXT_PRIMARY)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)


# ─── Entry Point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = GStackApp()
    app.mainloop()
