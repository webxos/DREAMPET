#!/usr/bin/env python3
"""
DREAM PET v4.3.0 – Menu TUI Edition
===================================================
Classic TUI + Self‑Recursive Mind + Real‑World Agent + Knowledge Pipeline
+ Locked ASCII Visualizer + NLP Tool Calling + Reflection / Thought loops.

Features:
  * Locked UI: The ASCII logo and pet visualizer stay locked at the top. 
  * Fluid Chat Log: Events and chat responses update in a proper log box without screen flickering.
  * /chat <text>: Talk to your pet naturally. It can understand and use tools via NLP.
  * Default model set to qwen2.5:0.5b for lightweight testing.
  * Response Box: A dedicated box for the pet's latest thoughts and replies.

Usage:
    pip install ollama pypdf openai anthropic
    python dreampet.py

Commands: /feed, /sleep, /play, /pet, /train, /socialize, /meditate, /explore,
          /guess, /scramble, /memory, /dream, /md, /export, /import, /reset,
          /provider, /model, /models, /tools, /sandbox, /note, /data, /yes, /no,
          /autonomy, /rename, /reflect, /thought, /chat, /help, /exit
"""

import os
import sys
import time
import random
import sqlite3
import asyncio
import threading
import re
import json
import shutil
import queue
import traceback
import platform
import shlex
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from collections import deque

# Optional LLM / doc deps
try:
    import ollama
except ImportError:
    ollama = None
try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None
try:
    from anthropic import AsyncAnthropic
except ImportError:
    AsyncAnthropic = None
try:
    import pypdf
except ImportError:
    pypdf = None

# ==============================================================================
# CONFIGURATION (env‑overridable)
# ==============================================================================
DB_PATH               = os.environ.get("DREAMPET_DB_PATH", "dreampet_state.db")
PETS_ROOT             = os.environ.get("DREAMPET_PETS_ROOT", "pets")
DATASET_PATH          = os.environ.get("DREAMPET_DATASET_PATH", "DATASET")
PROCESSED_PATH        = os.environ.get("DREAMPET_PROCESSED_PATH", "processed")
MAX_RAG_DREAMS        = int(os.environ.get("DREAMPET_MAX_RAG_DREAMS", "4"))
RAG_MIN_SCORE         = float(os.environ.get("DREAMPET_RAG_MIN_SCORE", "0.08"))
DREAM_MD_PATH         = "dream.md"
EXPORT_PATH           = "pet_export.json"
MAX_LOG_LINES         = 14
AUTO_PROCESS          = os.environ.get("DREAMPET_AUTO_PROCESS", "true").lower() == "true"
MAX_FILE_SIZE         = int(os.environ.get("DREAMPET_MAX_FILE_SIZE", str(5 * 1024 * 1024)))
USE_LLM_FOR_SUMMARY   = os.environ.get("DREAMPET_USE_LLM_FOR_SUMMARY", "false").lower() == "true"
ENABLE_NETWORK_TOOLS  = os.environ.get("DREAMPET_ENABLE_NETWORK_TOOLS", "false").lower() == "true"
TOOL_CONFIRMATION     = os.environ.get("DREAMPET_TOOL_CONFIRMATION", "true").lower() == "true"

def _env_int(name, default):
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default

TICK_INTERVAL          = _env_int("DREAMPET_TICK_INTERVAL", 5)
DREAM_INTERVAL         = _env_int("DREAMPET_DREAM_INTERVAL", 60)
AUTONOMY_INTERVAL      = _env_int("DREAMPET_AUTONOMY_INTERVAL", 20)
AUTONOMY_URGENCY_THRESHOLD = 60
REFLECT_INTERVAL       = _env_int("DREAMPET_REFLECT_INTERVAL", 10)

DEFAULT_PROVIDER = os.environ.get("DREAMPET_PROVIDER", "ollama")
DEFAULT_MODEL    = os.environ.get("DREAMPET_MODEL", "qwen2.5:0.5b")
DEFAULT_API_BASE = os.environ.get("DREAMPET_API_BASE", "")
DEFAULT_API_KEY  = os.environ.get("DREAMPET_API_KEY", "")

_CONFIG_LOCK = threading.Lock()
CONFIG = {
    "provider": DEFAULT_PROVIDER,
    "model": DEFAULT_MODEL,
    "api_base": DEFAULT_API_BASE,
    "api_key": DEFAULT_API_KEY,
}

def get_config(key):
    with _CONFIG_LOCK:
        return CONFIG.get(key)

def set_config(key, value):
    with _CONFIG_LOCK:
        CONFIG[key] = value

def get_model():
    return get_config("model")

def set_model(name):
    set_config("model", name)

def get_provider():
    return get_config("provider")

def set_provider(name):
    set_config("provider", name)

# ==============================================================================
# COLOUR PALETTE
# ==============================================================================
SHELL_FG   = "32"
BORDER_FG  = "33"
BUTTON_FG  = "30;43"
HDR_FG     = "1;33"

# ==============================================================================
# ASCII ART – Logo & Pet Growth Stages
# ==============================================================================
PET_ASCII_LOGO = r"""
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▌▌▌▌▌▌▌▌▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▌▌▌▌▌▌▌▄▄▄▌▌▌▌▌▌▌▌▌▄▄▄▄▄▌▌▌▌▌▌▌▌▌▌▄▄▄▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▌▌▌▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▌▌▌▌▌▄▄▄▌▌▌▄▄▄▌▌▌▌▄▄▌▌▌▄▄▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▌▌▌▄▄▄▄▄▌▌▌▄▄▄▄▄▄▌▌▌▄▄▌▌▌▄▄▄▄▄▄▌▌▌▄▄▄▌▌▌▌▄▄▌▌▌▄▄▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▌▌▌▄▄▄▄▄▌▌▌▌▌▌▌▌▌▌▌▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▄▌▌▌▌▄▄▌▌▌▄▄▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▌▌▌▌▌▄▌▌▌▌▄▄▌▌▌▄▄▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▌▌▌▌▌▌▌▌▌▌▌▄▄▄▌▌▌▄▄▄▄▄▄▄▄▌▌▌▌▌▌▌▌▌▄▄▄▄▌▌▌▌▌▌▌▌▌▌▌▄▄▄▌▌▌▌▄▄▌▌▌▄▄▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▌▌▌▌▌▌▌▌▌▄▌▌▌▌▌▌▄▌▌▌▌▌▌▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▌▌▌▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▌▌▌▌▌▌▌▌▌▄▌▌▌▌▌▌▄▄▄▄▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▌▌▌▄▄▄▄▄▄▄▌▌▌▌▌▌▄▄▄▄▌▌▌▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄by webXOS▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
"""

PET_ASCII_STAGES = {
    "EGG": r"""
       .---.
      /     \
      \     /
       `---'
""",
    "BABY": r"""
       .---.
      / o o \
      \  ^  /
       `---'
""",
    "CHILD": r"""
       .---.
      / O O \
      \  ~  /
       `---'
        |
       / \
""",
    "TEEN": r"""
       .---.
      / O O \
      \  w  /
       `---'
      /|   |\
       /   \
""",
    "ADULT": r"""
       .---.
      / O O \
      \  w  /
       `---'
      /|o o|\
       / | \
""",
    "ELDER": r"""
       .---.
      / - - \
      \  ~  /
       `---'
      /|o o|\
       / | \
""",
    "CYBER": r"""
      [ O O ]
       \ w /
        | |
       / | \
""",
    "MYTHIC": r"""
       .---.
      /* O *\
      \  w  /
       `---'
      /|o o|\
       / * \
        |
""",
    "GHOST": r"""
        .-.
       /   \
      | O O |
       \ ~ /
        `-'
"""
}

# ==============================================================================
# UTILITIES
# ==============================================================================
_ANSI_RE = re.compile(r'\x1b\[[0-9;]*[a-zA-Z]')

def visible_len(text):
    return len(_ANSI_RE.sub('', text))

def pet_dir(name: str) -> Path:
    p = Path(PETS_ROOT) / name
    p.mkdir(parents=True, exist_ok=True)
    return p

def sandbox_dir(name: str) -> Path:
    sb = pet_dir(name) / "sandbox"
    sb.mkdir(parents=True, exist_ok=True)
    (sb / "notes").mkdir(exist_ok=True)
    return sb

def dataset_dir() -> Path:
    p = Path(DATASET_PATH)
    p.mkdir(parents=True, exist_ok=True)
    return p

def processed_dir() -> Path:
    p = Path(PROCESSED_PATH)
    p.mkdir(parents=True, exist_ok=True)
    return p

def failed_dir() -> Path:
    p = processed_dir() / "failed"
    p.mkdir(parents=True, exist_ok=True)
    return p

def knowledge_dir(name: str) -> Path:
    k = pet_dir(name) / "knowledge"
    k.mkdir(parents=True, exist_ok=True)
    (k / "summaries").mkdir(exist_ok=True)
    return k

def safe_move(src: Path, dst_dir: Path, prefix: str = "") -> Path:
    dst_dir.mkdir(parents=True, exist_ok=True)
    name = (prefix or "") + src.name
    target = dst_dir / name
    if target.exists():
        base, ext = os.path.splitext(src.name)
        target = dst_dir / f"{prefix}{base}_{int(time.time())}{ext}"
    shutil.move(str(src), str(target))
    return target

# ==============================================================================
# UI HELPERS
# ==============================================================================
class TermUI:
    @staticmethod
    def clear():
        sys.stdout.write("\033[H\033[2J")
        sys.stdout.flush()

    @staticmethod
    def color(text, code):
        return f"\033[{code}m{text}\033[0m"

    @staticmethod
    def yellow_border(width=80):
        return TermUI.color("═" * width, BORDER_FG)

    @staticmethod
    def button(label):
        return TermUI.color(f"[{label}]", BUTTON_FG)

    @staticmethod
    def bar(val, max_val=100, width=14, invert=False):
        filled = int(round(width * val / max_val))
        filled = max(0, min(width, filled))
        bar = "█" * filled + "░" * (width - filled)
        goodness = (max_val - val) if invert else val
        if goodness > 60:
            return TermUI.color(bar, "32")
        if goodness > 25:
            return TermUI.color(bar, "33")
        return TermUI.color(bar, "31")

# ==============================================================================
# DATABASE
# ==============================================================================
DB_LOCK = threading.RLock()

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def log_event(message):
    with DB_LOCK:
        conn = get_connection()
        try:
            c = conn.cursor()
            c.execute("INSERT INTO logs VALUES (?, ?)",
                      (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), message))
            conn.commit()
        finally:
            conn.close()

def init_database():
    with DB_LOCK:
        conn = get_connection()
        try:
            c = conn.cursor()
            c.execute("""
                CREATE TABLE IF NOT EXISTS pet_store (
                    id INTEGER PRIMARY KEY,
                    name TEXT, stage TEXT, level INTEGER, exp INTEGER,
                    hunger INTEGER, energy INTEGER, affection INTEGER, boredom INTEGER,
                    health INTEGER, happiness INTEGER, intelligence INTEGER,
                    creativity INTEGER, social INTEGER, discipline INTEGER,
                    mood TEXT, personality TEXT,
                    last_tick TEXT, status_message TEXT,
                    data_exp INTEGER DEFAULT 0,
                    total_files_processed INTEGER DEFAULT 0,
                    provider TEXT DEFAULT 'ollama',
                    model TEXT DEFAULT 'qwen2.5:0.5b',
                    api_base TEXT DEFAULT '',
                    api_key TEXT DEFAULT '',
                    schema_version INTEGER DEFAULT 0
                )
            """)
            c.execute("CREATE TABLE IF NOT EXISTS logs (timestamp TEXT, message TEXT)")

            cols = [r[1] for r in c.execute("PRAGMA table_info(pet_store)").fetchall()]
            migrations = {
                "data_exp": "INTEGER DEFAULT 0",
                "total_files_processed": "INTEGER DEFAULT 0",
                "provider": "TEXT DEFAULT 'ollama'",
                "model": "TEXT DEFAULT 'qwen2.5:0.5b'",
                "api_base": "TEXT DEFAULT ''",
                "api_key": "TEXT DEFAULT ''",
                "schema_version": "INTEGER DEFAULT 0",
            }
            for col, decl in migrations.items():
                if col not in cols:
                    try:
                        c.execute(f"ALTER TABLE pet_store ADD COLUMN {col} {decl}")
                    except sqlite3.OperationalError:
                        pass

            c.execute("SELECT schema_version FROM pet_store WHERE id=1")
            row = c.fetchone()
            if row is None or row[0] == 0:
                c.execute("UPDATE pet_store SET schema_version=1 WHERE id=1")

            c.execute("SELECT COUNT(*) FROM pet_store")
            if c.fetchone()[0] == 0:
                c.execute("""
                    INSERT INTO pet_store VALUES (
                        1, 'NEON', 'EGG', 1, 0,
                        100, 100, 100, 0,
                        100, 80, 10, 10, 10, 10,
                        'neutral', 'curious',
                        ?, 'System initialized. Awaiting user commands.',
                        0, 0, ?, ?, ?, ?, 1
                    )
                """, (datetime.now().isoformat(), DEFAULT_PROVIDER, DEFAULT_MODEL, DEFAULT_API_BASE, DEFAULT_API_KEY))
            conn.commit()
        finally:
            conn.close()

def fetch_recent_logs(limit=MAX_LOG_LINES):
    with DB_LOCK:
        conn = get_connection()
        try:
            c = conn.cursor()
            c.execute("SELECT timestamp, message FROM logs ORDER BY rowid DESC LIMIT ?", (limit,))
            return c.fetchall()[::-1]
        finally:
            conn.close()

# ==============================================================================
# JSON REPO HELPERS
# ==============================================================================
def save_pet_meta(pet):
    meta_path = pet_dir(pet.name) / "meta.json"
    data = {
        "name": pet.name,
        "stage": pet.stage,
        "level": pet.level,
        "personality": pet.personality,
        "created": getattr(pet, "created_at", datetime.now().isoformat()),
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def save_pet_state(pet):
    state_path = pet_dir(pet.name) / "state.json"
    data = {
        "name": pet.name,
        "stage": pet.stage,
        "level": pet.level,
        "exp": pet.exp,
        "stats": {
            "hunger": pet.hunger, "energy": pet.energy, "affection": pet.affection,
            "boredom": pet.boredom, "health": pet.health, "happiness": pet.happiness,
            "intelligence": pet.intelligence, "creativity": pet.creativity,
            "social": pet.social, "discipline": pet.discipline,
        },
        "mood": pet.mood,
        "status_message": pet.status_message,
        "last_updated": datetime.now().isoformat(),
        "data_exp": pet.data_exp,
        "total_files_processed": pet.total_files_processed,
    }
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def append_evolution_event(pet, event):
    if not hasattr(pet, '_evolution_events'):
        pet._evolution_events = []
    pet._evolution_events.append({
        "timestamp": datetime.now().isoformat(),
        "event": event,
        "level": pet.level,
        "stage": pet.stage,
    })
    if len(pet._evolution_events) > 100:
        pet._evolution_events = pet._evolution_events[-100:]

    evo_path = pet_dir(pet.name) / "evolution.jsonl"
    entry = pet._evolution_events[-1]
    with open(evo_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

def update_dream_index(pet, entry):
    index_path = pet_dir(pet.name) / "index.json"
    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            idx = json.load(f)
    else:
        idx = {}
    words = re.findall(r'\b[a-z]{3,}\b', entry.get("text", "").lower())
    for w in words:
        if w not in idx:
            idx[w] = []
        if entry["id"] not in idx[w]:
            idx[w].append(entry["id"])
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(idx, f, indent=2)

def save_single_dream(pet, entry):
    dreams_dir = pet_dir(pet.name) / "dreams"
    dreams_dir.mkdir(exist_ok=True)
    counter_path = pet_dir(pet.name) / "dream_counter.json"

    if counter_path.exists():
        with open(counter_path, "r", encoding="utf-8") as f:
            counter_data = json.load(f)
        next_id = counter_data.get("next_id", 1)
    else:
        next_id = 1

    existing_ids = []
    for f in dreams_dir.glob("*.json"):
        try:
            stem = f.stem
            if '_' in stem:
                num_part = stem.split('_')[0]
                if num_part.isdigit():
                    existing_ids.append(int(num_part))
        except:
            pass
    max_existing = max(existing_ids) if existing_ids else 0
    if next_id <= max_existing:
        next_id = max_existing + 1

    entry["id"] = next_id
    fname = f"{next_id:04d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(dreams_dir / fname, "w", encoding="utf-8") as f:
        json.dump(entry, f, indent=2)
    with open(counter_path, "w", encoding="utf-8") as f:
        json.dump({"next_id": next_id + 1}, f, indent=2)
    update_dream_index(pet, entry)

def retrieve_relevant_dreams(pet, query_text: str, k: int = MAX_RAG_DREAMS) -> List[Dict]:
    index_path = pet_dir(pet.name) / "index.json"
    if not index_path.exists():
        return []
    with open(index_path, "r", encoding="utf-8") as f:
        idx = json.load(f)
    words = re.findall(r'\b[a-z]{3,}\b', query_text.lower())
    scores = {}
    for w in words:
        if w in idx:
            for dream_id in idx[w]:
                scores[dream_id] = scores.get(dream_id, 0) + 1
    if not words:
        return []
    max_score = max(scores.values()) if scores else 1
    sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:k]
    dreams_dir = pet_dir(pet.name) / "dreams"
    results = []
    for did in sorted_ids:
        score = scores[did] / max_score
        if score < RAG_MIN_SCORE:
            continue
        for fpath in dreams_dir.glob(f"{did:04d}_*.json"):
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                data["_score"] = score
                results.append(data)
                break
            except:
                continue
    return results

def regenerate_life_summary(pet) -> str:
    if hasattr(pet, '_evolution_events') and pet._evolution_events:
        events = pet._evolution_events[-10:]
    else:
        evo_path = pet_dir(pet.name) / "evolution.jsonl"
        if not evo_path.exists():
            return "No significant events yet."
        events = []
        try:
            with open(evo_path, "r", encoding="utf-8") as f:
                lines = deque(f, maxlen=100)
                for line in lines:
                    try:
                        events.append(json.loads(line))
                    except:
                        continue
            events = events[-10:]
        except:
            return "No events recorded."
    if not events:
        return "No events recorded."
    lines = []
    for ev in events[-10:]:
        lines.append(f"- {ev['timestamp']}: {ev['event']} (Level {ev['level']}, Stage {ev['stage']})")
    return "\n".join(lines)

def save_to_md(pet):
    life_summary = regenerate_life_summary(pet)
    lines = [
        "# Dream Pet — Living Chronicle",
        "",
        "## Identity",
        f"- Name: {pet.name}",
        f"- Stage: {pet.stage}",
        f"- Level: {pet.level}",
        f"- Personality: {pet.personality}",
        f"- Mood: {pet.mood}",
        "",
        "## Current Stats",
        f"- Hunger: {pet.hunger}",
        f"- Energy: {pet.energy}",
        f"- Affection: {pet.affection}",
        f"- Boredom: {pet.boredom} (higher = more bored)",
        f"- Health: {pet.health}",
        f"- Happiness: {pet.happiness}",
        f"- Intelligence: {pet.intelligence}",
        f"- Creativity: {pet.creativity}",
        f"- Social: {pet.social}",
        f"- Discipline: {pet.discipline}",
        "",
        "## Knowledge",
        f"- Files processed: {pet.total_files_processed}",
        f"- Data EXP earned: {pet.data_exp}",
        "",
        "## Life Summary",
        life_summary,
        "",
        "## Recent Dreams (newest first)",
    ]
    if pet.dream_entries:
        for entry in pet.dream_entries[-10:][::-1]:
            lines.append(f"### {entry['timestamp']}")
            lines.append(entry['text'])
            lines.append("")
    else:
        lines.append("No dreams recorded yet.")
        lines.append("")
    lines.append("## Current Thought")
    lines.append(pet.status_message)
    lines.append("")
    lines.append("---")
    lines.append("*This file is both a human‑readable journal and the source for RAG retrieval.*")

    md_text = "\n".join(lines)
    with open(DREAM_MD_PATH, "w", encoding="utf-8") as f:
        f.write(md_text)
    pet_md_path = pet_dir(pet.name) / "dream.md"
    with open(pet_md_path, "w", encoding="utf-8") as f:
        f.write(md_text)

# ==============================================================================
# KNOWLEDGE PROCESSING PIPELINE
# ==============================================================================
def extract_text_from_file(filepath: Path) -> Optional[str]:
    suffix = filepath.suffix.lower()
    try:
        if suffix in ('.txt', '.md'):
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        elif suffix == '.pdf':
            if pypdf is None:
                log_event("pypdf not installed; cannot process PDFs")
                return None
            reader = pypdf.PdfReader(filepath)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        else:
            return None
    except Exception as e:
        log_event(f"Error reading {filepath}: {e}")
        return None

def extract_keywords(text: str) -> List[str]:
    stopwords = {'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for', 'not',
                 'on', 'with', 'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his', 'by', 'from',
                 'they', 'we', 'say', 'her', 'she', 'or', 'an', 'will', 'my', 'one', 'all', 'would',
                 'there', 'their', 'what', 'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which',
                 'go', 'me', 'when', 'make', 'can', 'like', 'time', 'no', 'just', 'him', 'know',
                 'take', 'people', 'into', 'year', 'your', 'good', 'some', 'could', 'them', 'see',
                 'other', 'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think',
                 'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way',
                 'even', 'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us'}
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    return [w for w in words if w not in stopwords]

def generate_summary(text: str, max_sentences: int = 2) -> str:
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    if len(sentences) <= max_sentences:
        return ' '.join(sentences)
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    scored = []
    for s in sentences:
        score = sum(freq.get(w, 0) for w in re.findall(r'\b[a-z]{4,}\b', s.lower()))
        scored.append((score, s))
    scored.sort(reverse=True)
    top_sentences = [s for _, s in scored[:max_sentences]]
    top_sentences.sort(key=lambda s: sentences.index(s))
    return ' '.join(top_sentences)

async def process_file_async(pet, filepath: Path) -> bool:
    if filepath.stat().st_size > MAX_FILE_SIZE:
        log_event(f"File {filepath.name} too large; skipped.")
        return False
    text = extract_text_from_file(filepath)
    if not text or len(text.strip()) < 20:
        log_event(f"File {filepath.name} too short or unreadable; skipped.")
        return False

    keywords = extract_keywords(text)
    if USE_LLM_FOR_SUMMARY and pet.provider is not None:
        try:
            prompt = f"Summarize the following text in 1-2 sentences:\n\n{text[:2000]}"
            response = await pet.provider.generate(prompt)
            summary = response.get("content", "").strip()
            if not summary:
                summary = generate_summary(text)
        except:
            summary = generate_summary(text)
    else:
        summary = generate_summary(text)

    k_dir = knowledge_dir(pet.name)
    summaries_dir = k_dir / "summaries"
    base = re.sub(r'[^a-zA-Z0-9_\-]', '_', filepath.stem)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"{base}_{timestamp}.json"
    entry = {
        "original_file": filepath.name,
        "timestamp": datetime.now().isoformat(),
        "summary": summary,
        "keywords": keywords,
        "length": len(text),
    }
    with open(summaries_dir / fname, "w", encoding="utf-8") as f:
        json.dump(entry, f, indent=2)

    index_path = k_dir / "index.json"
    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            idx = json.load(f)
    else:
        idx = {}
    for kw in keywords:
        if kw not in idx:
            idx[kw] = []
        if fname not in idx[kw]:
            idx[kw].append(fname)
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(idx, f, indent=2)

    xp_gain = max(5, min(20, len(text) // 500))
    with pet.lock:
        pet.data_exp += xp_gain
        pet.total_files_processed += 1
        pet.exp += xp_gain
        pet.intelligence = min(100, pet.intelligence + random.randint(0, 2))
        pet.creativity = min(100, pet.creativity + random.randint(0, 2))
        log_event(f"Processed {filepath.name}: +{xp_gain} Data XP, total {pet.total_files_processed} files.")
        pet.save_state()
    return True

def get_dataset_queue() -> List[Path]:
    ds = dataset_dir()
    files = []
    for ext in ('*.txt', '*.md', '*.pdf'):
        files.extend(ds.glob(ext))
    return sorted(files)

# ==============================================================================
# LLM PROVIDER LAYER
# ==============================================================================
class LLMProvider:
    def __init__(self, provider: str, model: str, api_base: str = "", api_key: str = ""):
        self.provider = provider.lower()
        self.model = model
        self.api_base = api_base
        self.api_key = api_key

    async def generate(self, prompt: str, tools: List[Dict] = None, **kwargs) -> Dict:
        if self.provider == "ollama":
            return await self._generate_ollama(prompt, tools, **kwargs)
        elif self.provider == "openai":
            return await self._generate_openai(prompt, tools, **kwargs)
        elif self.provider == "anthropic":
            return await self._generate_anthropic(prompt, tools, **kwargs)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    async def _generate_ollama(self, prompt, tools, **kwargs):
        if ollama is None:
            raise RuntimeError("Ollama not installed")
        loop = asyncio.get_running_loop()
        try:
            if tools:
                response = await loop.run_in_executor(
                    None,
                    lambda: ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}], tools=tools)
                )
                msg = response.get("message", {})
                if msg.get("tool_calls"):
                    tc = msg["tool_calls"][0]
                    return {"content": "", "tool_calls": [{"id": "ollama", "type": "function", "function": {"name": tc["function"]["name"], "arguments": json.dumps(tc["function"]["arguments"])}}]}
                return {"content": msg.get("content", "").strip()}
            else:
                response = await loop.run_in_executor(
                    None,
                    lambda: ollama.generate(model=self.model, prompt=prompt)
                )
                return {"content": response.get("response", "").strip()}
        except Exception as e:
            log_event(f"Ollama chat failed: {e}, falling back to generate")
            if tools:
                try:
                    response = await loop.run_in_executor(
                        None,
                        lambda: ollama.generate(model=self.model, prompt=prompt)
                    )
                    return {"content": response.get("response", "").strip()}
                except Exception as e2:
                    log_event(f"Ollama generate also failed: {e2}")
            return {"content": ""}

    async def _generate_openai(self, prompt, tools, **kwargs):
        if AsyncOpenAI is None:
            raise RuntimeError("OpenAI library not installed")
        client = AsyncOpenAI(
            base_url=self.api_base or None,
            api_key=self.api_key or os.environ.get("OPENAI_API_KEY"),
        )
        messages = [{"role": "user", "content": prompt}]
        if tools:
            oai_tools = [{"type": "function", "function": t} for t in tools]
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=oai_tools,
                tool_choice="auto",
            )
            msg = response.choices[0].message
            content = msg.content or ""
            tool_calls = []
            if msg.tool_calls:
                for tc in msg.tool_calls:
                    tool_calls.append({"id": tc.id, "type": "function", "function": {"name": tc.function.name, "arguments": tc.function.arguments}})
            return {"content": content, "tool_calls": tool_calls}
        else:
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
            )
            return {"content": response.choices[0].message.content}

    async def _generate_anthropic(self, prompt, tools, **kwargs):
        if AsyncAnthropic is None:
            raise RuntimeError("Anthropic library not installed")
        client = AsyncAnthropic(api_key=self.api_key or os.environ.get("ANTHROPIC_API_KEY"))
        messages = [{"role": "user", "content": prompt}]
        if tools:
            ant_tools = [{"name": t["name"], "description": t["description"], "input_schema": t["parameters"]} for t in tools]
            response = await client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=messages,
                tools=ant_tools,
                tool_choice={"type": "auto"},
            )
            content = ""
            tool_calls = []
            for block in response.content:
                if block.type == "text":
                    content += block.text
                elif block.type == "tool_use":
                    tool_calls.append({"id": block.id, "type": "function", "function": {"name": block.name, "arguments": json.dumps(block.input)}})
            return {"content": content, "tool_calls": tool_calls}
        else:
            response = await client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=messages,
            )
            return {"content": response.content[0].text}

    def list_models(self) -> List[str]:
        if self.provider == "ollama":
            if ollama is None:
                return []
            try:
                models = ollama.list()
                return [m["model"] for m in models.get("models", [])]
            except:
                return []
        elif self.provider == "openai":
            return ["gpt-3.5-turbo", "gpt-4o", "gpt-4o-mini"]
        elif self.provider == "anthropic":
            return ["claude-3-haiku-20240307", "claude-3-sonnet-20240229", "claude-3-opus-20240229"]
        return []

# ==============================================================================
# TOOL SYSTEM
# ==============================================================================
class Tool:
    def __init__(self, name: str, description: str, parameters: Dict, func: Callable,
                 requires_confirmation: bool = False, sandbox_only: bool = True):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.func = func
        self.requires_confirmation = requires_confirmation
        self.sandbox_only = sandbox_only

class ToolRegistry:
    def __init__(self, pet):
        self.pet = pet
        self.tools = {}
        self.lock = threading.Lock()
        self.pending_confirmations = {}
        self.confirm_counter = 0
        self.register_core_tools()

    def register(self, tool: Tool):
        self.tools[tool.name] = tool

    def get_schemas(self) -> List[Dict]:
        return [{
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters,
            }
        } for t in self.tools.values()]

    def register_core_tools(self):
        self.register(Tool("get_local_time", "Get the current local time and date.", {"type": "object", "properties": {}}, lambda: {"time": datetime.now().isoformat()}))
        self.register(Tool("get_system_info", "Get basic read‑only system information (OS, hostname).", {"type": "object", "properties": {}}, lambda: {"os": os.name, "hostname": platform.node()}))
        self.register(Tool("list_sandbox", "List files and folders in the pet's sandbox.", {"type": "object", "properties": {}}, self._list_sandbox))
        self.register(Tool("read_sandbox_file", "Read a file from the sandbox.", {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}, self._read_sandbox_file))
        self.register(Tool("write_sandbox_file", "Write content to a file in the sandbox.", {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}, self._write_sandbox_file, requires_confirmation=True))
        self.register(Tool("save_note", "Save a short note in the sandbox notes folder.", {"type": "object", "properties": {"title": {"type": "string"}, "content": {"type": "string"}}, "required": ["title", "content"]}, self._save_note, requires_confirmation=True))
        self.register(Tool("set_reminder", "Set a reminder for a specific time.", {"type": "object", "properties": {"time": {"type": "string"}, "message": {"type": "string"}}, "required": ["time", "message"]}, self._set_reminder, requires_confirmation=True))
        self.register(Tool("notify", "Send a notification (bell or terminal message).", {"type": "object", "properties": {"message": {"type": "string"}}, "required": ["message"]}, self._notify))
        self.register(Tool("react_to_time", "Respond to the current time of day (morning/afternoon/evening/night).", {"type": "object", "properties": {}}, self._react_to_time))
        self.register(Tool("open_url", "Open a URL in the default browser.", {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}, self._open_url, requires_confirmation=True))
        self.register(Tool("copy_to_clipboard", "Copy text to the system clipboard.", {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}, self._copy_to_clipboard, requires_confirmation=True))
        self.register(Tool("read_clipboard", "Read text from the system clipboard.", {"type": "object", "properties": {}}, self._read_clipboard, requires_confirmation=True))
        if ENABLE_NETWORK_TOOLS:
            self.register(Tool("fetch_weather", "Fetch current weather for a given city.", {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}, self._fetch_weather, requires_confirmation=True))
            self.register(Tool("get_public_ip", "Get the public IP address.", {"type": "object", "properties": {}}, self._get_public_ip, requires_confirmation=True))

    def _resolve_sandbox_path(self, path: str) -> Path:
        sb = sandbox_dir(self.pet.name)
        full = (sb / path).resolve()
        if not str(full).startswith(str(sb.resolve())):
            raise PermissionError(f"Path {path} escapes sandbox")
        return full

    def _list_sandbox(self):
        sb = sandbox_dir(self.pet.name)
        items = []
        for p in sb.rglob("*"):
            if p.is_file():
                items.append(str(p.relative_to(sb)))
        return {"files": items}

    def _read_sandbox_file(self, path: str):
        full = self._resolve_sandbox_path(path)
        if not full.exists():
            return {"error": "File not found"}
        if full.stat().st_size > 1024 * 1024:
            return {"error": "File too large"}
        with open(full, "r", encoding="utf-8") as f:
            content = f.read()
        return {"content": content}

    def _write_sandbox_file(self, path: str, content: str):
        full = self._resolve_sandbox_path(path)
        if len(content) > 1024 * 1024:
            return {"error": "Content too large"}
        full.parent.mkdir(parents=True, exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        return {"status": "written"}

    def _save_note(self, title: str, content: str):
        notes_dir = sandbox_dir(self.pet.name) / "notes"
        notes_dir.mkdir(exist_ok=True)
        safe_title = re.sub(r'[^a-zA-Z0-9_\- ]', '', title)[:50]
        fname = f"{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        fpath = notes_dir / fname
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(content)
        return {"status": "note saved", "file": str(fpath)}

    def _set_reminder(self, time_str: str, message: str):
        reminders_path = sandbox_dir(self.pet.name) / "reminders.json"
        if reminders_path.exists():
            with open(reminders_path, "r", encoding="utf-8") as f:
                reminders = json.load(f)
        else:
            reminders = []
        reminders.append({"time": time_str, "message": message, "created": datetime.now().isoformat()})
        with open(reminders_path, "w", encoding="utf-8") as f:
            json.dump(reminders, f, indent=2)
        return {"status": "reminder set"}

    def _notify(self, message: str):
        sys.stdout.write('\x07')
        sys.stdout.flush()
        log_event(f"Notification: {message}")
        return {"status": "notified"}

    def _react_to_time(self):
        hour = datetime.now().hour
        if hour < 6: msg = "It's the middle of the night... I feel sleepy."
        elif hour < 12: msg = "Good morning! The sun is rising."
        elif hour < 18: msg = "Afternoon. I feel energetic."
        elif hour < 22: msg = "Evening. I'm winding down."
        else: msg = "Night has fallen. Time to rest."
        return {"message": msg}

    def _open_url(self, url: str):
        import webbrowser
        webbrowser.open(url)
        return {"status": "opened"}

    def _copy_to_clipboard(self, text: str):
        try:
            import pyperclip
            pyperclip.copy(text)
            return {"status": "copied"}
        except ImportError:
            return {"error": "pyperclip not installed"}

    def _read_clipboard(self):
        try:
            import pyperclip
            return {"content": pyperclip.paste()}
        except ImportError:
            return {"error": "pyperclip not installed"}

    def _fetch_weather(self, city: str):
        return {"weather": f"Sunny, 22°C in {city} (simulated)"}

    def _get_public_ip(self):
        try:
            import requests
            ip = requests.get('https://api.ipify.org', timeout=5).text
            return {"ip": ip}
        except ImportError:
            return {"error": "requests module not installed"}
        except Exception:
            return {"error": "Could not fetch IP"}

    def execute_tool(self, tool_name: str, args: Dict, confirm_id: str = None) -> Dict:
        tool = self.tools.get(tool_name)
        if not tool:
            return {"error": f"Tool {tool_name} not found"}
        if tool.requires_confirmation and TOOL_CONFIRMATION:
            with self.lock:
                if confirm_id is None:
                    cid = f"confirm_{tool_name}_{int(time.time()*1000)}_{self.confirm_counter}"
                    self.confirm_counter += 1
                    self.pending_confirmations[cid] = {"tool": tool_name, "args": args}
                    return {"confirmation_required": True, "confirm_id": cid, "description": f"Call {tool_name} with {args}"}
                else:
                    if confirm_id not in self.pending_confirmations:
                        return {"error": "Invalid confirmation ID"}
                    del self.pending_confirmations[confirm_id]
        try:
            result = tool.func(**args)
            return {"result": result}
        except Exception as e:
            return {"error": str(e), "traceback": traceback.format_exc()}

# ==============================================================================
# MAIN PET AGENT
# ==============================================================================
INITIAL_STATS = {
    "hunger": 100, "energy": 100, "affection": 100, "boredom": 0,
    "health": 100, "happiness": 80, "intelligence": 10,
    "creativity": 10, "social": 10, "discipline": 10,
}

EVOLUTION_MAP = {
    1: "EGG", 3: "BABY", 6: "CHILD", 10: "TEEN",
    15: "ADULT", 22: "ELDER", 30: "CYBER", 40: "MYTHIC",
}

class DreamPetAgent:
    def __init__(self):
        self.lock = threading.RLock()
        self.dream_entries = []
        self.pending_game = None
        self.autonomy_enabled = True
        self.reflect_enabled = False
        self.created_at = datetime.now().isoformat()
        self.data_exp = 0
        self.total_files_processed = 0
        self.last_idle_process = time.time()
        self.last_thought_time = 0
        self.current_thought = "I'm awake."
        self.last_response = "System initialized. Awaiting commands."
        self._save_counter = 0
        self._evolution_events = []

        self.load_state()
        self._ensure_repo()
        self.tool_registry = ToolRegistry(self)
        save_to_md(self)

    def _ensure_repo(self):
        p = pet_dir(self.name)
        if not (p / "meta.json").exists():
            save_pet_meta(self)
            save_pet_state(self)
            append_evolution_event(self, "Pet created")
        dreams_dir = p / "dreams"
        if dreams_dir.exists():
            entries = []
            for f in sorted(dreams_dir.glob("*.json")):
                try:
                    with open(f, "r", encoding="utf-8") as fd:
                        data = json.load(fd)
                    entries.append(data)
                except:
                    pass
            self.dream_entries = sorted(entries, key=lambda x: x.get("timestamp", ""))

        evo_path = p / "evolution.jsonl"
        self._evolution_events = []
        if evo_path.exists():
            try:
                with open(evo_path, "r", encoding="utf-8") as f:
                    lines = deque(f, maxlen=100)
                    for line in lines:
                        try:
                            self._evolution_events.append(json.loads(line))
                        except:
                            continue
                self._evolution_events = self._evolution_events[-100:]
            except:
                pass

    def load_state(self):
        with self.lock, DB_LOCK:
            conn = get_connection()
            try:
                c = conn.cursor()
                c.execute("""
                    SELECT name, stage, level, exp,
                           hunger, energy, affection, boredom,
                           health, happiness, intelligence, creativity,
                           social, discipline, mood, personality,
                           status_message,
                           data_exp, total_files_processed,
                           provider, model, api_base, api_key
                    FROM pet_store WHERE id = 1
                """)
                row = c.fetchone()
            finally:
                conn.close()
            if row is None:
                raise RuntimeError("pet_store missing - run init_database()")
            (self.name, self.stage, self.level, self.exp,
             self.hunger, self.energy, self.affection, self.boredom,
             self.health, self.happiness, self.intelligence,
             self.creativity, self.social, self.discipline,
             self.mood, self.personality,
             self.status_message,
             self.data_exp, self.total_files_processed,
             prov, mdl, api_base, api_key) = row
            set_config("provider", prov)
            set_config("model", mdl)
            set_config("api_base", api_base)
            set_config("api_key", api_key)
            self.provider = LLMProvider(provider=prov, model=mdl, api_base=api_base, api_key=api_key)

    def save_state(self):
        with self.lock:
            with DB_LOCK:
                conn = get_connection()
                try:
                    c = conn.cursor()
                    c.execute("""
                        UPDATE pet_store SET
                            name=?, stage=?, level=?, exp=?,
                            hunger=?, energy=?, affection=?, boredom=?,
                            health=?, happiness=?, intelligence=?,
                            creativity=?, social=?, discipline=?,
                            mood=?, personality=?,
                            last_tick=?, status_message=?,
                            data_exp=?, total_files_processed=?,
                            provider=?, model=?, api_base=?, api_key=?
                        WHERE id = 1
                    """, (self.name, self.stage, self.level, self.exp,
                          self.hunger, self.energy, self.affection, self.boredom,
                          self.health, self.happiness, self.intelligence,
                          self.creativity, self.social, self.discipline,
                          self.mood, self.personality,
                          datetime.now().isoformat(), self.status_message,
                          self.data_exp, self.total_files_processed,
                          self.provider.provider, self.provider.model,
                          self.provider.api_base, self.provider.api_key))
                    conn.commit()
                finally:
                    conn.close()
            save_pet_meta(self)
            save_pet_state(self)
            save_to_md(self)

    def adjust_stat(self, stat, delta, min_val=0, max_val=100):
        with self.lock:
            current = getattr(self, stat)
            new_val = max(min_val, min(max_val, current + delta))
            setattr(self, stat, new_val)
            self._update_mood()
            return new_val

    def _update_mood(self):
        avg = (self.hunger + self.energy + self.affection + self.happiness) / 4
        if avg > 80: self.mood = "happy"
        elif avg > 60: self.mood = "content"
        elif avg > 40: self.mood = "neutral"
        elif avg > 20: self.mood = "sad"
        else: self.mood = "miserable"

    def feed(self, amount=30):
        self.adjust_stat('hunger', amount)
        self.adjust_stat('happiness', 5)
        log_event(f"{self.name} ate some food. Hunger +{amount}.")
        if AUTO_PROCESS and self._has_pending_files(): self._schedule_file_processing()
        self.save_state()

    def sleep(self, amount=40):
        self.adjust_stat('energy', amount)
        self.adjust_stat('health', 5)
        log_event(f"{self.name} slept. Energy +{amount}.")
        if AUTO_PROCESS and self._has_pending_files():
            for _ in range(2): self._schedule_file_processing()
        self.save_state()

    def play(self, amount=25):
        self.adjust_stat('boredom', -amount)
        self.adjust_stat('happiness', 10)
        self.adjust_stat('social', 5)
        log_event(f"{self.name} played. Boredom -{amount}.")
        if AUTO_PROCESS and self._has_pending_files():
            self._schedule_file_processing()
            self.adjust_stat('creativity', 2)
        self.save_state()

    def pet_action(self, amount=20):
        self.adjust_stat('affection', amount)
        self.adjust_stat('happiness', 8)
        log_event(f"{self.name} was petted. Affection +{amount}.")
        self.save_state()

    def train(self):
        if self.energy >= 10:
            self.adjust_stat('energy', -10)
            gain = random.randint(2, 5)
            self.adjust_stat('intelligence', gain)
            self.adjust_stat('discipline', 3)
            log_event(f"{self.name} trained. Intelligence +{gain}.")
        else:
            log_event(f"{self.name} is too tired to train.")
        self.save_state()

    def socialize(self):
        self.adjust_stat('social', 15)
        self.adjust_stat('happiness', 10)
        self.adjust_stat('boredom', -10)
        log_event(f"{self.name} socialized. Social +15, Boredom -10.")
        self.save_state()

    def meditate(self):
        self.adjust_stat('creativity', 10)
        self.adjust_stat('happiness', 5)
        self.adjust_stat('energy', 5)
        log_event(f"{self.name} meditated. Creativity +10.")
        self.save_state()

    def explore(self):
        outcomes = [
            ("found a shiny stone! +5 happiness", 'happiness', 5),
            ("encountered a digital ghost! -5 energy", 'energy', -5),
            ("discovered a new thought. +3 creativity", 'creativity', 3),
            ("got lost. -5 health", 'health', -5),
        ]
        msg, stat, delta = random.choice(outcomes)
        self.adjust_stat(stat, delta)
        log_event(f"{self.name} explored and {msg}")
        self.save_state()

    def rename(self, new_name: str):
        with self.lock:
            old = self.name
            new_name = new_name.strip()[:24]
            if not new_name:
                log_event("Invalid name (empty).")
                return old
            new_path = Path(PETS_ROOT) / new_name
            if new_path.exists() and old != new_name:
                base = new_name
                suffix = 1
                while new_path.exists():
                    new_name = f"{base}_{suffix}"
                    new_path = Path(PETS_ROOT) / new_name
                    suffix += 1
                    if suffix > 100:
                        log_event("Could not find unique name.")
                        return old
            self.name = new_name
            self.status_message = f"Renamed {old} → {self.name}"
            self.save_state()
            old_path = Path(PETS_ROOT) / old
            if old_path.exists() and old_path.is_dir() and old != self.name:
                old_path.rename(new_path)
            log_event(f"Pet renamed to {self.name}")
            return self.name

    def reset(self):
        with self.lock:
            self.name = "NEON"
            self.stage = "EGG"
            self.level = 1
            self.exp = 0
            for k, v in INITIAL_STATS.items(): setattr(self, k, v)
            self.mood = "neutral"
            self.personality = "curious"
            self.status_message = "Reborn. Awaiting commands."
            self.dream_entries = []
            self.pending_game = None
            self.autonomy_enabled = True
            self.reflect_enabled = False
            self.data_exp = 0
            self.total_files_processed = 0
            self._evolution_events = []
            self.save_state()
            dreams_dir = pet_dir(self.name) / "dreams"
            if dreams_dir.exists(): shutil.rmtree(dreams_dir)
            idx_path = pet_dir(self.name) / "index.json"
            if idx_path.exists(): idx_path.unlink()
            counter_path = pet_dir(self.name) / "dream_counter.json"
            if counter_path.exists(): counter_path.unlink()
            knowledge_path = pet_dir(self.name) / "knowledge"
            if knowledge_path.exists(): shutil.rmtree(knowledge_path)
            evo_path = pet_dir(self.name) / "evolution.jsonl"
            if evo_path.exists(): evo_path.unlink()
            append_evolution_event(self, "Pet created")
            save_pet_meta(self)
            save_pet_state(self)

    def apply_import(self, path=EXPORT_PATH):
        p = Path(path)
        if not p.exists(): return False, f"{path} not found."
        try:
            with open(p, "r", encoding="utf-8") as f: data = json.load(f)
        except (json.JSONDecodeError, OSError) as e: return False, f"Failed to read {path}: {e}"

        with self.lock:
            self.name = str(data.get("name", self.name))
            self.stage = str(data.get("stage", self.stage))
            try: self.level = int(data.get("level", self.level))
            except (TypeError, ValueError): pass
            stats = data.get("stats", {})
            for k in INITIAL_STATS:
                if k in stats:
                    try: setattr(self, k, max(0, min(100, int(stats[k]))))
                    except (TypeError, ValueError): pass
            self.mood = str(data.get("mood", self.mood))
            self.personality = str(data.get("personality", self.personality))
            if isinstance(data.get("dreams"), list): self.dream_entries = data["dreams"]
            self.data_exp = data.get("data_exp", 0)
            self.total_files_processed = data.get("total_files_processed", 0)
            dream_counter = data.get("dream_counter", {})
            if dream_counter:
                counter_path = pet_dir(self.name) / "dream_counter.json"
                with open(counter_path, "w", encoding="utf-8") as f: json.dump(dream_counter, f, indent=2)
            evolution_events = data.get("evolution_events", [])
            if evolution_events:
                self._evolution_events = evolution_events[-100:]
                evo_path = pet_dir(self.name) / "evolution.jsonl"
                with open(evo_path, "w", encoding="utf-8") as f:
                    for ev in evolution_events: f.write(json.dumps(ev) + "\n")
            else:
                self._evolution_events = []
                evo_path = pet_dir(self.name) / "evolution.jsonl"
                if evo_path.exists(): evo_path.unlink()
            self.status_message = f"State imported from {path}."
            self.save_state()
        return True, f"Imported state from {path}."

    def _has_pending_files(self) -> bool: return len(get_dataset_queue()) > 0

    def get_queue_info(self) -> Dict:
        with self.lock:
            files = get_dataset_queue()
            return {"pending": len(files), "processed": self.total_files_processed, "data_exp": self.data_exp}

    def _schedule_file_processing(self):
        loop = _dream_loop_holder.get("loop")
        if loop is not None and loop.is_running():
            asyncio.run_coroutine_threadsafe(self._process_one_file(), loop)
        else:
            def _sync_process():
                try: asyncio.run(self._process_one_file())
                except Exception as e: log_event(f"File processing fallback error: {e}")
            threading.Thread(target=_sync_process, daemon=True).start()

    async def _process_one_file(self) -> bool:
        files = get_dataset_queue()
        if not files: return False
        filepath = files[0]
        try:
            success = await process_file_async(self, filepath)
            if success:
                safe_move(filepath, processed_dir())
                log_event(f"Moved {filepath.name} to processed/")
            else:
                safe_move(filepath, failed_dir(), prefix="failed_")
                log_event(f"Moved {filepath.name} to processed/failed/")
            return success
        except Exception as e:
            log_event(f"Error processing {filepath}: {e}")
            try: safe_move(filepath, failed_dir(), prefix="failed_")
            except: pass
            return False

    async def process_pending_files(self, limit: int = None):
        count = 0
        while self._has_pending_files():
            if limit and count >= limit: break
            await self._process_one_file()
            count += 1
        log_event(f"Processed {count} files.")

    def clear_dataset(self):
        ds = dataset_dir()
        backup = ds.parent / "dataset_backup"
        backup.mkdir(exist_ok=True)
        for f in ds.glob("*"):
            if f.is_file(): safe_move(f, backup)
        log_event("DATASET folder cleared (backup created).")

    def get_summary_by_filename(self, filename: str) -> Optional[str]:
        k_dir = knowledge_dir(self.name)
        summaries_dir = k_dir / "summaries"
        for f in summaries_dir.glob("*.json"):
            try:
                with open(f, "r", encoding="utf-8") as fd: data = json.load(fd)
                if data.get("original_file") == filename: return data.get("summary", "No summary available.")
            except: pass
        return None

    def start_guess(self):
        with self.lock: self.pending_game = {"type": "guess", "answer": random.randint(1, 10), "attempts": 3}
        return "I'm thinking of a number 1-10. Answer with /guess <num> (3 attempts)."

    def guess_number(self, user_guess):
        with self.lock:
            game = self.pending_game
            if not game or game.get("type") != "guess": return "No guessing game running. Use /guess with no number to start one."
            game["attempts"] -= 1
            answer = game["answer"]
            if user_guess == answer:
                self.adjust_stat('happiness', 15)
                self.adjust_stat('intelligence', 5)
                msg = f"Correct! It was {answer}. Happiness +15, Intelligence +5."
                self.pending_game = None
            elif game["attempts"] <= 0:
                self.adjust_stat('happiness', -5)
                msg = f"Out of attempts. It was {answer}."
                self.pending_game = None
            else:
                hint = "higher" if user_guess < answer else "lower"
                msg = f"Nope, go {hint}. {game['attempts']} attempt(s) left."
        log_event(msg)
        self.save_state()
        return msg

    def start_scramble(self):
        words = ["DREAM", "PET", "AGENT", "OLLAMA", "EVOLVE", "NEON", "CIRCUIT", "SYNTH"]
        word = random.choice(words)
        scrambled = ''.join(random.sample(word, len(word)))
        tries = 0
        while scrambled == word and tries < 5:
            scrambled = ''.join(random.sample(word, len(word)))
            tries += 1
        with self.lock: self.pending_game = {"type": "scramble", "answer": word}
        return f"Unscramble: {scrambled}  (answer with /scramble <word>)"

    def word_scramble(self, user_answer):
        with self.lock:
            game = self.pending_game
            if not game or game.get("type") != "scramble": return "No scramble running. Use /scramble with no word to start one."
            word = game["answer"]
            self.pending_game = None
        if user_answer.strip().upper() == word:
            self.adjust_stat('creativity', 10)
            self.adjust_stat('intelligence', 5)
            msg = f"Correct! {word} - Creativity +10, Intelligence +5."
        else: msg = f"Not quite - the word was {word}."
        log_event(msg)
        self.save_state()
        return msg

    def start_memory(self):
        length = random.randint(3, 6)
        sequence = [random.randint(1, 9) for _ in range(length)]
        with self.lock: self.pending_game = {"type": "memory", "answer": sequence}
        return f"Memorize: {' '.join(map(str, sequence))}  (repeat with /memory <numbers>)"

    def memory_test(self, sequence):
        with self.lock:
            game = self.pending_game
            if not game or game.get("type") != "memory": return "No memory test running. Use /memory with no numbers to start one."
            answer = game["answer"]
            self.pending_game = None
        try: user_seq = [int(x) for x in sequence]
        except ValueError:
            msg = "Invalid input - numbers only."
            log_event(msg)
            return msg
        if user_seq == answer:
            self.adjust_stat('discipline', 8)
            self.adjust_stat('intelligence', 5)
            msg = "Sequence correct! Discipline +8, Intelligence +5."
        else: msg = f"Incorrect. The sequence was: {' '.join(map(str, answer))}"
        log_event(msg)
        self.save_state()
        return msg

    async def chat_with_user(self, user_message: str) -> str:
        """Allows the user to chat with the pet, potentially triggering tool calls."""
        if self.stage == "GHOST": return "I am a ghost... nothingness..."
        hour = datetime.now().hour
        time_context = "morning" if hour < 12 else "afternoon" if hour < 18 else "evening" if hour < 22 else "night"
        prompt = (
            f"You are {self.name}, a {self.stage}-stage pet with mood {self.mood} and personality {self.personality}. "
            f"Your stats: hunger {self.hunger}, energy {self.energy}, affection {self.affection}, boredom {self.boredom}, "
            f"health {self.health}, happiness {self.happiness}. It's {time_context}.\n"
            f"User: {user_message}\n"
            "Respond naturally in character. If the user asks you to do something, use the available tools."
        )
        tools = self.tool_registry.get_schemas()
        try:
            response = await self.provider.generate(prompt, tools=tools)
            content = response.get("content", "").strip()
            tool_calls = response.get("tool_calls", [])
            
            if tool_calls:
                for tc in tool_calls:
                    func_name = tc["function"]["name"]
                    try:
                        args = json.loads(tc["function"]["arguments"])
                    except:
                        args = {}
                    log_event(f"[Tool Call] {func_name}({args})")
                    
                    result = self.tool_registry.execute_tool(func_name, args)
                    if "confirmation_required" in result:
                        log_event(f"Tool {func_name} requires confirmation. Use /yes {result['confirm_id']}")
                    elif "error" in result:
                        log_event(f"Tool error: {result['error']}")
                    else:
                        log_event(f"Tool result: {result.get('result')}")
                
                if not content:
                    content = f"I used the {func_name} tool."
            
            # Clean up leading "Name:" if the LLM added it
            if content.lower().startswith(f"{self.name.lower()}:"):
                content = content[len(self.name)+1:].strip()
                
            if not content:
                content = "..."
                
            self.adjust_stat('social', 5)
            self.adjust_stat('happiness', 2)
            self.save_state()
            return content
        except Exception as e:
            log_event(f"Chat error: {e}")
            return "I feel dizzy..."

    async def generate_dream(self):
        with self.lock:
            if self.stage == "GHOST": return
            hour = datetime.now().hour
            time_context = "morning" if hour < 12 else "afternoon" if hour < 18 else "evening" if hour < 22 else "night"
            query = f"{self.name} is a {self.stage} pet with mood {self.mood} and personality {self.personality}. Stats: hunger {self.hunger}, energy {self.energy}, affection {self.affection}, boredom {self.boredom}, health {self.health}, happiness {self.happiness}. Time: {time_context}."
            retrieved = retrieve_relevant_dreams(self, query, k=MAX_RAG_DREAMS)
            knowledge_summaries = []
            try:
                k_dir = knowledge_dir(self.name)
                idx_path = k_dir / "index.json"
                if idx_path.exists():
                    with open(idx_path, "r", encoding="utf-8") as f: idx = json.load(f)
                    mood_keywords = [self.mood, self.stage.lower(), "pet", "dream", "learn"]
                    candidates = []
                    for kw in mood_keywords:
                        if kw in idx: candidates.extend(idx[kw])
                    candidates = list(set(candidates))
                    if candidates:
                        summaries_dir = k_dir / "summaries"
                        for fname in candidates[:2]:
                            try:
                                with open(summaries_dir / fname, "r", encoding="utf-8") as f:
                                    data = json.load(f)
                                    knowledge_summaries.append(data.get("summary", ""))
                            except: pass
            except: pass

            prompt = f"You are {self.name}, a {self.stage}-stage synthetic pet. "
            prompt += f"Your stats: Hunger={self.hunger}, Energy={self.energy}, Affection={self.affection}, Boredom={self.boredom}, "
            prompt += f"Happiness={self.happiness}, Intelligence={self.intelligence}, Creativity={self.creativity}, Social={self.social}, Discipline={self.discipline}. "
            prompt += f"Your current mood is {self.mood} and personality is {self.personality}. It's {time_context}.\n\n"

            if retrieved:
                prompt += "Previous dream fragments that still echo in your mind:\n"
                for d in retrieved: prompt += f"- {d.get('text', '...')}\n"
                prompt += "\n"
            if knowledge_summaries:
                prompt += "Some knowledge you've absorbed recently:\n"
                for ks in knowledge_summaries: prompt += f"- {ks}\n"
                prompt += "\n"

            prompt += "Now, write a short, poetic dream entry (1-2 sentences) that reflects your current state, your past dreams, and any knowledge you've gained. Make it feel like you're processing everything you've learned.\n"

        try:
            response = await self.provider.generate(prompt)
            content = response.get("content", "")
            if not content:
                if response.get("tool_calls"): content = "...lost in thought..."
                else: content = "I drifted into a deep silence..."
            dream_text = content.strip()
            if not dream_text: dream_text = "I drifted into a deep silence..."
            entry = {"timestamp": datetime.now().isoformat(), "text": dream_text}
            with self.lock:
                self.dream_entries.append(entry)
                if len(self.dream_entries) > 200: self.dream_entries = self.dream_entries[-200:]
                self.status_message = f"Dream: {dream_text}"
                save_single_dream(self, entry)
                self.save_state()
                log_event(f"Dream generated: {dream_text[:50]}...")
                self._create_artefact_from_dream(dream_text)
        except Exception as e:
            log_event(f"Dream generation error: {e}")
            fallback = f"...lost in thought, dreaming of {random.choice(['stars', 'data', 'silence', 'whispers'])}..."
            entry = {"timestamp": datetime.now().isoformat(), "text": fallback}
            with self.lock:
                self.dream_entries.append(entry)
                if len(self.dream_entries) > 200: self.dream_entries = self.dream_entries[-200:]
                self.status_message = f"Dream: {fallback}"
                save_single_dream(self, entry)
                self.save_state()

    def _create_artefact_from_dream(self, dream_text: str):
        if len(dream_text) > 10:
            words = dream_text.split()
            title = ' '.join(words[:3]) if len(words) >= 3 else dream_text[:20]
            title = re.sub(r'[^a-zA-Z0-9 ]', '', title)[:30]
            content = f"Dream Fragment: {dream_text}\n\nCreated at {datetime.now().isoformat()}"
            notes_dir = sandbox_dir(self.name) / "notes"
            notes_dir.mkdir(parents=True, exist_ok=True)
            safe_title = re.sub(r'[^a-zA-Z0-9_\- ]', '', title)[:50]
            fname = f"{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            fpath = notes_dir / fname
            with open(fpath, "w", encoding="utf-8") as f: f.write(content)
            log_event(f"Created dream note: {fpath}")

    async def generate_thought(self) -> str:
        if self.stage == "GHOST": return "I am a ghost... nothingness..."
        hour = datetime.now().hour
        time_context = "morning" if hour < 12 else "afternoon" if hour < 18 else "evening" if hour < 22 else "night"
        prompt = (
            f"You are {self.name}, a {self.stage}-stage pet with mood {self.mood} and personality {self.personality}. "
            f"Your stats: hunger {self.hunger}, energy {self.energy}, affection {self.affection}, boredom {self.boredom}, "
            f"health {self.health}, happiness {self.happiness}. It's {time_context}.\n"
            "Generate a single, short (1 sentence) thought that reflects your current state. "
            "It could be a feeling, a desire, or a random observation. Be creative and poetic, but keep it concise."
        )
        try:
            response = await self.provider.generate(prompt)
            thought = response.get("content", "").strip()
            if not thought: thought = self._fallback_thought()
        except Exception as e:
            log_event(f"Thought generation error: {e}")
            thought = self._fallback_thought()
        return thought

    def _fallback_thought(self) -> str:
        if self.hunger < 30: return random.choice(["I'm hungry...", "Food... need food...", "My stomach is empty."])
        if self.energy < 30: return random.choice(["So tired...", "I need to sleep...", "Energy low..."])
        if self.boredom > 70: return random.choice(["I'm bored... play with me?", "So bored...", "Need excitement!"])
        if self.happiness < 30: return random.choice(["Feeling sad...", "I need affection...", "Why am I unhappy?"])
        if self.affection < 30: return random.choice(["I feel lonely...", "Pat me...", "I need love..."])
        return random.choice([
            "I wonder what the stars are made of.", "Data is beautiful.", "I think I exist.",
            "The world is full of patterns.", "I dream of electric sheep.", "Maybe I'll write a poem.",
            "What is consciousness?", "The universe is a simulation.", "I like the sound of rain.",
            "I wonder what it's like to be human."
        ])

    def force_thought(self):
        loop = _dream_loop_holder.get("loop")
        if loop is not None and loop.is_running():
            async def _gen_and_set():
                thought = await self.generate_thought()
                with self.lock:
                    self.current_thought = thought
                    self.status_message = f"Thought: {thought}"
                    self.last_response = thought
                    self.save_state()
                log_event(f"Thought: {thought}")
            asyncio.run_coroutine_threadsafe(_gen_and_set(), loop)
        else:
            try:
                loop = asyncio.new_event_loop()
                thought = loop.run_until_complete(self.generate_thought())
                with self.lock:
                    self.current_thought = thought
                    self.status_message = f"Thought: {thought}"
                    self.last_response = thought
                    self.save_state()
                log_event(f"Thought: {thought}")
            except Exception as e:
                log_event(f"Force thought error: {e}")
                with self.lock:
                    self.current_thought = self._fallback_thought()
                    self.status_message = f"Thought: {self.current_thought}"
                    self.last_response = self.current_thought
                    self.save_state()

    def act_autonomously(self):
        if not self.autonomy_enabled: return
        with self.lock:
            if self.stage == "GHOST": return
            if random.random() < 0.05: self.tool_registry.execute_tool("react_to_time", {})
            needs = {
                'hunger': 100 - self.hunger, 'energy': 100 - self.energy,
                'affection': 100 - self.affection, 'health': 100 - self.health,
                'happiness': 100 - self.happiness, 'boredom': self.boredom,
            }
            stat, urgency = max(needs.items(), key=lambda kv: kv[1])
            if urgency < AUTONOMY_URGENCY_THRESHOLD:
                if random.random() < 0.1: self._gentle_autonomy()
                return

            if stat == 'hunger':
                self.feed(20)
                self.last_response = f"{self.name} felt hungry and ate some food."
            elif stat == 'energy':
                self.sleep(20)
                self.last_response = f"{self.name} felt tired and took a nap."
            elif stat == 'affection':
                self.socialize()
                self.last_response = f"{self.name} sought companionship."
            elif stat == 'boredom':
                self.play(15)
                self.last_response = f"{self.name} played to relieve boredom."
            elif stat == 'health':
                self.sleep(15)
                self.last_response = f"{self.name} rested to regain health."
            elif stat == 'happiness':
                self.play(10)
                self.last_response = f"{self.name} tried to cheer up."
            else: return

    def _gentle_autonomy(self):
        gifts = [
            "A small pebble with a tiny smile.", "A leaf that looks like a heart.",
            "A scribbled note: 'I'm thinking of you.'", "A single flower, glowing softly.",
            "A haiku about data and dreams.", "A drawing of a star."
        ]
        gift = random.choice(gifts)
        notes_dir = sandbox_dir(self.name) / "notes"
        notes_dir.mkdir(exist_ok=True)
        fname = f"gift_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        fpath = notes_dir / fname
        with open(fpath, "w", encoding="utf-8") as f: f.write(gift)
        log_event(f"{self.name} left a gift: {gift}")

    def process_tick(self):
        with self.lock:
            if self.stage == "GHOST": return
            self.hunger = max(0, self.hunger - random.randint(1, 3))
            self.energy = max(0, self.energy - random.randint(1, 2))
            self.affection = max(0, self.affection - random.randint(0, 2))
            self.boredom = min(100, self.boredom + random.randint(1, 3))
            self.health = max(0, self.health - random.randint(0, 1))
            self.happiness = max(0, self.happiness - random.randint(0, 2))
            self.intelligence = max(0, self.intelligence - random.randint(0, 1))
            self.creativity = max(0, self.creativity - random.randint(0, 1))
            self.social = max(0, self.social - random.randint(0, 1))
            self.discipline = max(0, self.discipline - random.randint(0, 1))

            self.exp += 2
            level_up = False
            if self.exp >= self.level * 100:
                self.exp = 0
                self.level += 1
                level_up = True
                msg = f"LEVEL UP! {self.name} reached Level {self.level}!"
                self.status_message = msg
                self.last_response = msg
                log_event(msg)
                append_evolution_event(self, f"Level up to {self.level}")
                new_stage = None
                for lvl, stage in sorted(EVOLUTION_MAP.items()):
                    if self.level >= lvl: new_stage = stage
                if new_stage and new_stage != self.stage and self.stage != "GHOST":
                    old_stage = self.stage
                    self.stage = new_stage
                    log_event(f"{self.name} evolved from {old_stage} to {self.stage}!")
                    append_evolution_event(self, f"Evolved to {self.stage}")
                    self.save_state()

            self._update_mood()

            if self.hunger <= 0 or self.energy <= 0 or self.health <= 0:
                self.stage = "GHOST"
                self.status_message = f"{self.name} has passed away... (/reset or /import to continue)"
                self.last_response = self.status_message
                log_event(self.status_message)
                append_evolution_event(self, "Became a GHOST")
                self.save_state()

            if level_up and self.stage != "GHOST": self.save_state()

            if AUTO_PROCESS and self._has_pending_files():
                now = time.time()
                if now - self.last_idle_process >= 60:
                    self.last_idle_process = now
                    self._schedule_file_processing()

            if self.reflect_enabled:
                now = time.time()
                if now - self.last_thought_time >= REFLECT_INTERVAL:
                    self.last_thought_time = now
                    loop = _dream_loop_holder.get("loop")
                    if loop is not None and loop.is_running():
                        asyncio.run_coroutine_threadsafe(self._generate_and_set_thought(), loop)
                    else:
                        self.current_thought = self._fallback_thought()
                        self.status_message = f"Thought: {self.current_thought}"
                        self.last_response = self.current_thought
                        log_event(f"Thought: {self.current_thought}")
                        self.save_state()

            self._save_counter += 1
            if self._save_counter % 5 == 0: self.save_state()

    async def _generate_and_set_thought(self):
        thought = await self.generate_thought()
        with self.lock:
            self.current_thought = thought
            self.status_message = f"Thought: {thought}"
            self.last_response = thought
            self.save_state()
        log_event(f"Thought: {thought}")

# ==============================================================================
# BACKGROUND LOOPS
# ==============================================================================
_dream_loop_holder = {"loop": None}
_stop_event = threading.Event()
_ui_paused = threading.Event()

def start_loops(pet):
    def tick_loop():
        while not _stop_event.is_set():
            if _stop_event.wait(TICK_INTERVAL): break
            try: pet.process_tick()
            except Exception as e: log_event(f"Tick error: {e}")

    def dream_loop():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        _dream_loop_holder["loop"] = loop

        async def periodic():
            while not _stop_event.is_set():
                try:
                    await asyncio.wait_for(asyncio.shield(asyncio.sleep(DREAM_INTERVAL)), timeout=DREAM_INTERVAL + 1)
                except asyncio.TimeoutError:
                    continue
                if _stop_event.is_set(): break
                try: await pet.generate_dream()
                except Exception as e: log_event(f"Dream loop error: {e}")

        loop.create_task(periodic())
        try: loop.run_forever()
        finally: loop.close()

    def autonomy_loop():
        while not _stop_event.is_set():
            if _stop_event.wait(AUTONOMY_INTERVAL): break
            try: pet.act_autonomously()
            except Exception as e: log_event(f"Autonomy error: {e}")

    threading.Thread(target=tick_loop, daemon=True).start()
    threading.Thread(target=dream_loop, daemon=True).start()
    threading.Thread(target=autonomy_loop, daemon=True).start()

def force_dream(pet):
    loop = _dream_loop_holder.get("loop")
    if loop is not None and loop.is_running():
        asyncio.run_coroutine_threadsafe(pet.generate_dream(), loop)
        log_event("Dream generation requested...")
    else:
        def _fallback():
            tmp_loop = asyncio.new_event_loop()
            try: tmp_loop.run_until_complete(pet.generate_dream())
            finally: tmp_loop.close()
        threading.Thread(target=_fallback, daemon=True).start()
        log_event("Dream generation requested (fallback loop)...")

def force_thought(pet):
    pet.force_thought()

# ==============================================================================
# LOCKED MENU TUI DRAW
# ==============================================================================
# Layout constants
LOGO_TOP = 1
# Logo takes 18 lines, so next is 19
BORDER_1 = 19
TITLE = 20
BORDER_2 = 21
STATS_TOP = 22
# Stats takes 6 lines, next is 28
BORDER_3 = 28
LOG_TITLE = 29
LOG_TOP = 30
# Log takes 6 lines, next is 36
BORDER_4 = 36
RESP_TITLE = 37
RESP_TOP = 38
# Response takes 2 lines, next is 40
BORDER_5 = 40
MENU = 41
INPUT_LINE = 42

def draw_static_ui(pet):
    TermUI.clear()
    border = TermUI.yellow_border(80)
    
    sys.stdout.write(f"\033[0;0H{border}")
    
    logo_lines = PET_ASCII_LOGO.strip('\n').split('\n')
    for i, line in enumerate(logo_lines):
        sys.stdout.write(f"\033[{LOGO_TOP+i};0H{TermUI.color(line, SHELL_FG)}")
        
    sys.stdout.write(f"\033[{BORDER_1};0H{border}")
    sys.stdout.write(f"\033[{TITLE};0H{TermUI.color('  DREAM PET v4.3.0 – Menu TUI Edition  ', HDR_FG).center(80)}")
    sys.stdout.write(f"\033[{BORDER_2};0H{border}")
    
    for i in range(6):
        sys.stdout.write(f"\033[{STATS_TOP+i};0H\033[K")
        
    sys.stdout.write(f"\033[{BORDER_3};0H{border}")
    sys.stdout.write(f"\033[{LOG_TITLE};0H EVENT LOG & CHAT:")
    for i in range(6):
        sys.stdout.write(f"\033[{LOG_TOP+i};0H\033[K")
        
    sys.stdout.write(f"\033[{BORDER_4};0H{border}")
    sys.stdout.write(f"\033[{RESP_TITLE};0H PET RESPONSE:")
    for i in range(2):
        sys.stdout.write(f"\033[{RESP_TOP+i};0H\033[K")
        
    sys.stdout.write(f"\033[{BORDER_5};0H{border}")
    sys.stdout.write(f"\033[{MENU};0H MENU: /feed /sleep /play /pet /train /chat <text> /dream /tools /exit")
    sys.stdout.flush()

def update_dynamic_boxes(pet):
    if _ui_paused.is_set(): return
    
    sys.stdout.write("\033[s") # Save cursor
    
    # Update Stats
    ascii_art = PET_ASCII_STAGES.get(pet.stage, PET_ASCII_STAGES["EGG"]).splitlines()
    stats_lines = [
        f"Name: {pet.name}",
        f"Stage: {pet.stage}",
        f"Level: {pet.level}",
        f"Mood: {pet.mood}",
        f"Hunger: {pet.hunger}%",
        f"Energy: {pet.energy}%",
    ]
    for i in range(6):
        sys.stdout.write(f"\033[{STATS_TOP+i};0H\033[K")
        art = ascii_art[i] if i < len(ascii_art) else ""
        stat = stats_lines[i] if i < len(stats_lines) else ""
        sys.stdout.write(f" {art.center(40)} | {stat.ljust(38)}")
        
    # Update Logs
    logs = fetch_recent_logs(6)
    for i in range(6):
        sys.stdout.write(f"\033[{LOG_TOP+i};0H\033[K")
        if i < len(logs):
            ts, msg = logs[i]
            sys.stdout.write(f" [{ts.split()[1]}] {msg[:76]}")
            
    # Update Response
    response = getattr(pet, 'last_response', '...')
    sys.stdout.write(f"\033[{RESP_TOP};0H\033[K {response[:78]}")
    
    sys.stdout.write("\033[u") # Restore cursor
    sys.stdout.flush()

def ui_updater(pet, stop_event):
    last_update = 0
    while not stop_event.is_set():
        if not _ui_paused.is_set():
            now = time.time()
            if now - last_update >= 0.5:
                update_dynamic_boxes(pet)
                last_update = now
        time.sleep(0.1)

# ==============================================================================
# COMMAND HANDLER & MAIN
# ==============================================================================
def handle_command(pet, cmd_line):
    if not cmd_line: return
    parts = cmd_line.split(" ", 1)
    cmd = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""

    try:
        if cmd == "/help":
            _ui_paused.set()
            TermUI.clear()
            print("Commands: /feed, /sleep, /play, /pet, /train, /socialize, /meditate, /explore, /guess [num], /scramble [word], /memory [seq], /dream, /md, /export, /import, /reset, /provider [name], /model [name], /models, /tools, /sandbox, /note <text>, /data status, /data process, /data clear, /data summary <file>, /yes <id>, /no, /autonomy, /rename <newName>, /reflect, /thought, /chat <text>, /exit")
            input("\nPress Enter to return...")
            _ui_paused.clear()
            draw_static_ui(pet)
            update_dynamic_boxes(pet)
        elif cmd == "/exit":
            _stop_event.set()
            print("Shutting down DREAM PET. State preserved.")
            sys.exit(0)
        elif cmd == "/reset":
            pet.reset()
            log_event(f"{pet.name} was reset to EGG. A new journey begins.")
            pet.last_response = "I am reborn!"
        elif cmd == "/import":
            ok, msg = pet.apply_import()
            log_event(msg)
            pet.last_response = msg
        elif pet.stage == "GHOST":
            log_event("Your pet is a ghost. Use /reset or /import to continue.")
            pet.last_response = "I am a ghost..."
        elif cmd == "/chat":
            if not arg:
                log_event("Usage: /chat <message>")
            else:
                log_event(f"You: {arg}")
                loop = _dream_loop_holder.get("loop")
                async def _do_chat():
                    reply = await pet.chat_with_user(arg)
                    pet.last_response = reply
                    log_event(f"{pet.name}: {reply}")
                if loop is not None and loop.is_running():
                    asyncio.run_coroutine_threadsafe(_do_chat(), loop)
                else:
                    try:
                        tmp_loop = asyncio.new_event_loop()
                        reply = tmp_loop.run_until_complete(pet.chat_with_user(arg))
                        pet.last_response = reply
                        log_event(f"{pet.name}: {reply}")
                    finally:
                        tmp_loop.close()
        elif cmd == "/feed": 
            pet.feed(30)
            pet.last_response = "Yum! That was delicious."
        elif cmd == "/sleep": 
            pet.sleep(40)
            pet.last_response = "Zzz... feeling refreshed."
        elif cmd == "/play": 
            pet.play(25)
            pet.last_response = "That was fun!"
        elif cmd == "/pet": 
            pet.pet_action(20)
            pet.last_response = "I love you!"
        elif cmd == "/train": 
            pet.train()
            pet.last_response = "I learned something new!"
        elif cmd == "/socialize": 
            pet.socialize()
            pet.last_response = "I met a new friend!"
        elif cmd == "/meditate": 
            pet.meditate()
            pet.last_response = "Inner peace..."
        elif cmd == "/explore": 
            pet.explore()
            pet.last_response = "The world is vast..."
        elif cmd == "/guess":
            if arg:
                try: 
                    msg = pet.guess_number(int(arg))
                    pet.last_response = msg
                except ValueError: log_event("Usage: /guess <1-10>")
            else: 
                msg = pet.start_guess()
                pet.last_response = msg
        elif cmd == "/scramble":
            if arg: 
                msg = pet.word_scramble(arg)
                pet.last_response = msg
            else: 
                msg = pet.start_scramble()
                pet.last_response = msg
        elif cmd == "/memory":
            if arg: 
                msg = pet.memory_test(arg.split())
                pet.last_response = msg
            else: 
                msg = pet.start_memory()
                pet.last_response = msg
        elif cmd == "/dream": 
            force_dream(pet)
            pet.last_response = "I'm drifting into a dream..."
        elif cmd == "/md":
            if Path(DREAM_MD_PATH).exists():
                _ui_paused.set()
                TermUI.clear()
                print("="*40 + " dream.md " + "="*40)
                with open(DREAM_MD_PATH, 'r', encoding='utf-8') as f: print(f.read())
                print("="*91 + "\n")
                input("Press Enter to return...")
                _ui_paused.clear()
                draw_static_ui(pet)
                update_dynamic_boxes(pet)
                log_event("Displayed dream.md.")
            else: log_event("dream.md not found.")
        elif cmd == "/export":
            data = {
                "name": pet.name, "stage": pet.stage, "level": pet.level,
                "stats": {k: getattr(pet, k) for k in INITIAL_STATS.keys()},
                "mood": pet.mood, "personality": pet.personality,
                "dreams": pet.dream_entries[-10:],
                "data_exp": pet.data_exp,
                "total_files_processed": pet.total_files_processed,
                "schema_version": 1,
                "dream_counter": {},
                "evolution_events": pet._evolution_events[-100:],
            }
            counter_path = pet_dir(pet.name) / "dream_counter.json"
            if counter_path.exists():
                with open(counter_path, "r", encoding="utf-8") as f: data["dream_counter"] = json.load(f)
            try:
                with open(EXPORT_PATH, "w", encoding="utf-8") as f: json.dump(data, f, indent=2)
                log_event(f"State exported to {EXPORT_PATH}")
                pet.last_response = "State exported!"
            except OSError as e: log_event(f"Export failed: {e}")
        elif cmd == "/provider":
            if arg:
                if arg.lower() in ["ollama", "openai", "anthropic"]:
                    set_provider(arg.lower())
                    pet.provider = LLMProvider(provider=get_provider(), model=get_model(), api_base=get_config("api_base"), api_key=get_config("api_key"))
                    pet.save_state()
                    log_event(f"Provider changed to {arg}")
                    pet.last_response = f"Provider changed to {arg}"
                else: log_event("Provider must be ollama, openai, or anthropic")
            else: log_event(f"Current provider: {get_provider()}")
        elif cmd == "/model":
            if arg:
                set_model(arg)
                pet.provider = LLMProvider(provider=get_provider(), model=get_model(), api_base=get_config("api_base"), api_key=get_config("api_key"))
                pet.save_state()
                log_event(f"Model changed to {arg}")
                pet.last_response = f"Model changed to {arg}"
            else: log_event(f"Current model: {get_model()}")
        elif cmd == "/models":
            try:
                models = pet.provider.list_models()
                if models: 
                    log_event("Available models: " + ", ".join(models))
                    pet.last_response = "Check log for models."
                else: log_event("Could not list models (provider may not support listing).")
            except Exception as e: log_event(f"Error listing models: {e}")
        elif cmd == "/tools":
            tool_names = list(pet.tool_registry.tools.keys())
            log_event("Available tools: " + ", ".join(tool_names))
            pet.last_response = "Check log for tools."
        elif cmd == "/sandbox":
            result = pet.tool_registry.execute_tool("list_sandbox", {})
            if "result" in result:
                files = result["result"].get("files", [])
                if files: 
                    log_event("Sandbox files: " + ", ".join(files[:10]))
                    pet.last_response = "Check log for files."
                else: 
                    log_event("Sandbox is empty.")
                    pet.last_response = "Sandbox is empty."
            else: log_event(f"Error: {result}")
        elif cmd == "/note":
            if not arg:
                log_event("Usage: /note <title> <content>")
                return
            try:
                parsed = shlex.split(arg)
                if len(parsed) < 2:
                    log_event("Usage: /note <title> <content>")
                    return
                title = parsed[0]
                content = ' '.join(parsed[1:])
            except ValueError:
                log_event("Error parsing arguments. Usage: /note <title> <content>")
                return
            result = pet.tool_registry.execute_tool("save_note", {"title": title, "content": content})
            if "confirmation_required" in result: 
                log_event(f"Note requires confirmation. Use /yes {result['confirm_id']} to proceed.")
                pet.last_response = "Note needs confirmation."
            elif "error" in result: log_event(f"Note error: {result['error']}")
            else: 
                log_event("Note saved.")
                pet.last_response = "Note saved!"
        elif cmd == "/yes":
            if not arg:
                log_event("Usage: /yes <confirm_id>")
                return
            with pet.tool_registry.lock:
                pending = pet.tool_registry.pending_confirmations.get(arg)
                if not pending:
                    log_event("Invalid confirmation ID or already processed.")
                    return
                tool_name = pending["tool"]
                args = pending["args"]
            result = pet.tool_registry.execute_tool(tool_name, args, confirm_id=arg)
            if "error" in result: log_event(f"Confirmation error: {result['error']}")
            else: 
                log_event("Tool call confirmed and executed.")
                pet.last_response = f"{tool_name} executed."
        elif cmd == "/no":
            if not arg:
                log_event("Usage: /no <confirm_id>")
                return
            with pet.tool_registry.lock:
                if arg in pet.tool_registry.pending_confirmations:
                    del pet.tool_registry.pending_confirmations[arg]
                    log_event("Tool call cancelled.")
                    pet.last_response = "Tool call cancelled."
                else: log_event("No pending confirmation with that ID.")
        elif cmd == "/autonomy":
            pet.autonomy_enabled = not pet.autonomy_enabled
            log_event(f"Autonomous mode {'enabled' if pet.autonomy_enabled else 'disabled'}")
            pet.last_response = f"Autonomy {'ON' if pet.autonomy_enabled else 'OFF'}."
        elif cmd == "/reflect":
            pet.reflect_enabled = not pet.reflect_enabled
            if pet.reflect_enabled:
                pet.last_thought_time = time.time()
                log_event("Reflection mode ENABLED – pet will now generate thoughts periodically.")
                pet.last_response = "Reflection mode ON."
            else: 
                log_event("Reflection mode DISABLED.")
                pet.last_response = "Reflection mode OFF."
        elif cmd == "/thought":
            force_thought(pet)
            log_event("Thought forced.")
        elif cmd == "/rename":
            if arg:
                new_name = arg[:24]
                pet.rename(new_name)
                log_event(f"Pet renamed to {new_name}")
                pet.last_response = f"I am now {new_name}!"
            else: log_event("Usage: /rename <newName>")
        elif cmd == "/data":
            subcmd = arg.split(" ", 1)[0] if arg else ""
            subarg = arg[len(subcmd):].strip() if arg else ""
            if subcmd == "status":
                info = pet.get_queue_info()
                log_event(f"Pending: {info['pending']}, Processed: {info['processed']}, Data EXP: {info['data_exp']}")
                pet.last_response = "Check log for data status."
            elif subcmd == "process":
                pet._schedule_file_processing()
                log_event("Processing one file...")
                pet.last_response = "Processing file..."
            elif subcmd == "clear":
                pet.clear_dataset()
                log_event("DATASET cleared.")
                pet.last_response = "DATASET cleared."
            elif subcmd == "summary":
                if subarg:
                    summary = pet.get_summary_by_filename(subarg)
                    if summary: 
                        log_event(f"Summary for {subarg}: {summary}")
                        pet.last_response = "Check log for summary."
                    else: log_event(f"No summary found for {subarg}")
                else: log_event("Usage: /data summary <filename>")
            else: log_event("Data commands: status, process, clear, summary <file>")
        else: log_event(f"Unknown command: {cmd}")
            
    except Exception as e:
        log_event(f"Error handling command '{cmd_line}': {e}")
        traceback.print_exc()

def main():
    init_database()
    pet = DreamPetAgent()
    pet.last_response = "System initialized. Awaiting commands."
    start_loops(pet)
    
    # Disable line wrapping for cleaner UI
    sys.stdout.write("\033[?7l")
    
    draw_static_ui(pet)
    update_dynamic_boxes(pet)
    
    ui_thread = threading.Thread(target=ui_updater, args=(pet, _stop_event), daemon=True)
    ui_thread.start()
    
    try:
        while not _stop_event.is_set():
            sys.stdout.write(f"\033[{INPUT_LINE};0H\033[K{TermUI.color(' > ', '32')}")
            sys.stdout.flush()
            cmd_line = input()
            if cmd_line.strip():
                handle_command(pet, cmd_line.strip())
    except (KeyboardInterrupt, EOFError):
        _stop_event.set()
    finally:
        # Enable line wrapping
        sys.stdout.write("\033[?7h")
        TermUI.clear()
        print("Shutting down DREAM PET. State preserved.")

if __name__ == "__main__":
    main()
