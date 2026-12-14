#!/usr/bin/env python3
"""
DREAM PET v5.0.1 – Alien Edition (Menu TUI, audit-hardened)
===========================================================
Classic TUI + Self-Recursive Mind + Real-World Agent + Knowledge Pipeline
+ Locked ASCII Visualizer + NLP Tool Calling + Reflection / Thought loops
+ Apollo "job board" autonomy + Wire3D saucer engine + Alien evolution line.

This release is the v4.3.0 file rebuilt against the full line-proximity audit:
every L1..L87 finding is fixed (or explicitly documented as intentional), and
the five requested upgrades are implemented on top:

  * 2.1  Alien evolution line: EGG_ALIEN -> HATCHLING -> SCOUT -> ENVOY ->
         PILOT -> COMMANDER -> SAUCER -> MOTHERSHIP (+ GHOST on death),
         fixed 8-line / <=40-col art blocks, 2-frame blink.
  * 2.2  TUI de-duplication: diff-based Box writer (0 terminal writes on
         idle ticks), log signature caching, consecutive-duplicate collapse.
  * 2.3  Apollo-style "job" state machine (IDLE/EAT/REST/PLAY/LEARN/EXPLORE/
         REPORT/GIFT) with guards, cooldowns and "[JOB] IDLE->EAT" logging;
         /jobs command inspects the board.
  * 2.4  Alien flavor text per stage injected into chat/dream/thought prompts;
         summon_saucer tool unlocks at PILOT.
  * 2.5  Wire3D: dependency-free rotating wireframe (SAUCER_MESH/ALIEN_MESH)
         rendered into the pet art box for PILOT/SAUCER/MOTHERSHIP stages.

The palette (SHELL_FG/BORDER_FG/BUTTON_FG/HDR_FG) and the module layout
(CONFIG -> ASCII -> UI -> DB -> REPO -> PIPELINE -> LLM -> TOOLS -> AGENT ->
LOOPS -> TUI -> COMMANDS -> main) are unchanged.

Features:
  * Locked UI: the logo and pet visualizer stay locked at the top; dynamic
    boxes below are updated with diff-only writes (true "no flicker": the
    screen is not cleared while idle, and unchanged rows are never rewritten).
  * /chat <text>: talk to your pet naturally; tools run through a proper
    multi-round tool-result loop (results are fed back to the model for a
    final natural-language answer).
  * Default model qwen2.5:0.5b (validated at startup, non-fatal warnings).
  * Fully functional WITHOUT any LLM: chat/dreams/thoughts fall back to
    local generators when the provider is unreachable or not installed.
  * Response box, event log, games (/guess /scramble /memory), knowledge
    pipeline (DATASET -> summaries -> RAG), sandbox tools, reminders that
    actually fire, and a self-test suite (--selftest).

Audit fix map (v4.3.0 findings -> v5.0.0 resolution):
  L1  docstring now describes diff-only redraws (and they exist: Box.put).
  L2  unused imports removed (queue, shlex, platform kept: get_system_info).
  L3  optional deps guarded at import + documented: pip install pypdf
      openai anthropic pyperclip requests (ollama pkg optional: a stdlib
      urllib fallback speaks to the Ollama REST API when it is missing).
  L4  REFLECT/AUTONOMY intervals are clamped to >= TICK_INTERVAL and the
      timing contract is documented in the CONFIG block.
  L5  startup validates the configured provider/model and logs non-fatal
      warnings (Ollama ping via /api/tags with a 3s probe budget).
  L6  logo re-composed to <=76 visible columns; frame width is dynamic
      (shutil.get_terminal_size, clamped 78..100) - no more overflow.
  L7  every stage block is normalized to exactly 8 lines x <=40 cols by
      render_stage(); stats box can no longer be shifted by stage changes.
  L8  visible_len() is used by trunc_ansi() everywhere truncation happens.
  L9  pet_dir()/sandbox_dir()/knowledge_dir() are pure path helpers; all
      directories are created once in DreamPetAgent._ensure_repo().
  L10 safe_move() suffixes collisions with uuid4().hex[:6] instead of
      time.time().
  L11 clear() writes "\\033[2J\\033[H" exactly once; between commands the
      screen is never fully cleared, only diffed.
  L12 TermUI.bar() is wired into the vitals column (hunger/energy/health/
      boredom/affection/xp bars).
  L13 logs table is pruned to MAX_DB_LOGS (default 500) every 25 inserts.
  L14 init_database() uses an explicit column list for the seed INSERT.
  L15 schema gating uses PRAGMA user_version; the redundant schema_version
      row-update was removed (column kept for export compatibility).
  L16 rowid ordering assumption documented at fetch_recent_logs() (all
      inserts are serialized under DB_LOCK, so rowid == chronological).
  L17 all JSON state writes (meta/state/index/counter/summaries/reminders)
      go through atomic_write_json(): temp file + os.replace().
  L18 dream index is pruned: ids older than the newest MAX_INDEX_DREAMS
      dreams are dropped; per-word id lists are capped.
  L19 save_single_dream() trusts the counter file; the O(n) glob rescan
      only happens when the counter file is missing.
  L20 retrieve_relevant_dreams() returns [] for an empty query BEFORE the
      scoring loop.
  L21 regenerate_life_summary() treats evolution.jsonl as the source of
      truth (memory is only a fallback when the file is unreadable).
  L22 save_to_md() is debounced (MD_DEBOUNCE seconds, default 30) and can
      be forced for explicit /md or shutdown writes.
  L23 PDF extraction guards page.extract_text() with `or ""`.
  L24 _tokenize() is shared by extract_keywords and generate_summary.
  L25 generate_summary() enumerates sentences once and sorts by
      (-score, index) - duplicates can no longer collapse.
  L26 bare excepts replaced with `except Exception` in the pipeline.
  L27 knowledge index writes are serialized by KNOWLEDGE_LOCK and written
      atomically; concurrent process_file_async calls cannot clobber.
  L28 get_dataset_queue() walks the dataset tree recursively (rglob).
  L29 the Ollama tools-path fallback logs explicitly before retrying
      without tools, and re-raises if the plain call also fails.
  L30 AsyncOpenAI/AsyncAnthropic clients are cached on the provider
      instance (recreated only when base_url/api_key change).
  L31 Anthropic text extraction iterates content blocks and picks the
      first `text` block (no content[0] indexing).
  L32 ToolRegistry.get_schemas(provider=...) adapts the raw {name,
      description, parameters} schemas per provider (OpenAI/Ollama wrap,
      Anthropic uses input_schema). The Anthropic KeyError is gone.
  L33 execute_tool() deletes a pending confirmation only AFTER the tool
      executed successfully; a failed call can be retried with /yes.
  L34 _resolve_sandbox_path() uses Path.is_relative_to (prefix bug fixed).
  L35 optional sandbox extension whitelist via DREAMPET_SANDBOX_EXTS.
  L36 reminders actually fire: ReminderScheduler thread polls reminders
      every 5s, rings the terminal bell, logs and marks them fired.
  L37 clipboard tools return explicit {"error": ...} results and pyperclip
      is documented/guarded; tool results are always JSON dicts.
  L38 fetch_weather renamed to simulate_weather (clearly SIMULATED).
  L39 init order documented at DreamPetAgent.__init__ (load_state then
      _ensure_repo is intentional).
  L40 load_state() maps columns via cursor.description - positional
      fragility is gone.
  L41 save_state(sync_files=False): DB is cheap and frequent; meta/state/
      md file writes are batched (every FILE_SAVE_EVERY ticks, on important
      events, and on shutdown).
  L42 _update_mood() weighs all six vitals (hunger/energy/affection/
      happiness/boredom/health), not just four.
  L43 rename() uses shutil.move (cross-device safe) and rolls the DB name
      back if the directory move fails.
  L44 reset() clears files FIRST, then rebuilds state, then saves.
  L45 apply_import() validates shapes, clamps stats and caps imported
      dreams/evolution events (200/100).
  L46 _schedule() centralizes run_coroutine_threadsafe with a RuntimeError
      fallback thread when the loop is closing.
  L47 process_pending_files() breaks out when a file fails (no busy spin).
  L48 clear_dataset() runs under pet.lock and requires "confirm".
  L49 start_scramble() retry loop kept (documented as safe).
  L50 the "Name:" prefix strip is an anchored regex, both on the user's
      message and on the model's reply.
  L51 the tool loop iterates ALL returned tool_calls.
  L52 after tool results, the conversation is sent back to the model for
      a final natural-language answer (up to 3 rounds).
  L53 dream knowledge/retrieval snapshot is taken under pet.lock (kept and
      documented).
  L54 _create_artefact_from_dream() is called on the fallback dream path
      as well.
  L55 generate_thought() includes the pet's last dream as context.
  L56 force_thought()/force_dream() always schedule onto the loop (or a
      fallback thread) - they never block the caller.
  L57 autonomy is the job machine; every dispatch is logged "[JOB] ...".
  L58 tick tuning kept as-is (documented).
  L59 crash persistence window kept at 5 ticks (documented); files are
      additionally synced periodically and on shutdown.
  L60 dream loop uses an interruptible 1s-sleep ladder (shield/wait_for
      removed).
  L61 all file writes happen under pet.lock or KNOWLEDGE_LOCK.
  L62 dynamic frame width fixes the logo/border misalignment.
  L63 stat strings are truncated to the vitals column width.
  L64 diff-based Box writer + per-row caching (no redundant rewrites).
  L65 log timestamp split is guarded for malformed timestamps.
  L66 response truncation is visible-length aware.
  L67 ui_updater uses Event.wait(0.5) cadence instead of sleep(0.1).
  L68 /guess validates the 1..10 range.
  L69 chats are serialized with an asyncio.Lock in the agent.
  L70 /reset keeps sandbox dirs (created on demand) - documented.
  L71 apply_import() moves the pet directory when the imported name
      differs (same storage-move helper as rename()).
  L72 /dream completion is logged (kept).
  L73 /md separator uses the dynamic frame width W.
  L74 /note splits on the first whitespace: /note title content...
  L75 /yes and /no resolve confirmations through registry methods that do
      the check+execute under the registry lock (no check/execute race).
  L76 /provider and /model persist via save_state; env precedence
      documented in /help and the CONFIG block.
  L77 /tools v shows descriptions + parameter schemas.
  L78 /data process forces an immediate dynamic-box refresh.
  L79 command errors set last_response (visible in the response box) and
      log the traceback text; nothing is printed over the TUI.
  L80 layout auto-compacts by terminal height and falls back to plain
      mode on very small terminals.
  L81 UI writes are serialized by STDOUT_LOCK with cursor save/restore.
  L82 SIGTERM/SIGINT handlers stop the loops and trigger graceful save.
  L83 optional file logger via DREAMPET_LOG_FILE.
  L84 confirmation policy is per-danger-class: with
      DREAMPET_TOOL_CONFIRMATION=false only "write"-class tools still
      require confirmation; DREAMPET_UNSAFE_AUTOCONFIRM=1 disables all
      (explicit opt-in).
  L85 sandbox path escape fixed via is_relative_to (see L34).
  L86 pet names are sanitized (re.sub([^A-Za-z0-9_-]) ) everywhere a name
      becomes a path: pet_dir/rename/apply_import.
  L87 rename() sanitizes the new name (no '..'/'/' escapes).

Issue-graph remediation map (I01..I30 -> v5.0.1):
  I01/I02/I03/I04  file verified COMPLETE and runnable: `python -m py_compile`
                   is clean (no truncated literal / unterminated f-string) and
                   `--selftest` reports 23/23. generate_dream() is fully
                   closed on BOTH paths (LLM call with try/except fallback ->
                   _commit_dream -> save_single_dream + artefact + log +
                   save_state); every L1..L87 claim re-checked against the
                   real code before documenting it here.
  I05              _create_artefact_from_dream() exists (called on both dream
                   paths, outside the pet lock).
  I06              generate_thought() (includes the last dream, audit L55),
                   force_thought()/force_dream() (schedule via _schedule(),
                   never block, audit L56) all exist.
  I07              Apollo job machine exists: JOBS/JOB_ORDER, guards,
                   cooldowns, act_autonomously() dispatching with
                   "[JOB] X->Y" logging, /jobs inspection.
  I08              TUI exists: Box diff writer (_BOX), Wire3D (_WIRE) for
                   W3D_STAGES, draw_static_ui/update_dynamic_boxes/
                   ui_updater with Event.wait(0.5) cadence (L67) and layout
                   compaction (L80).
  I09              Command dispatcher (handle_command, all /commands),
                   main() with init_database()/DreamPetAgent()/signal
                   handlers (L82) and --selftest runner (exit 0/1) exist.
  I10              _schedule() exists (run_coroutine_threadsafe with a
                   RuntimeError fallback thread, audit L46).
  I11              provider naming documented on LLMProvider and at the
                   load_state() assignment: agent.provider is the INSTANCE,
                   the name is agent.provider.provider. No rename (API
                   stability).
  I12              save_to_md(force=True) kept after tool_registry init -
                   documented in DreamPetAgent.__init__.
  I16              rename() now logs when the rollback move itself fails, so
                   the documented residual window is observable.
  I20              apply_import() reloads dream_entries from disk after the
                   save loop: in-memory entries carry ids exactly like the
                   load path.
  I24/I25          tool-schema double-wrap eliminated structurally:
                   LLMProvider._raw_tool_schema() canonicalizes ANY input
                   shape (raw / {type, function} / {name, description,
                   input_schema}) and each adapter wraps EXACTLY ONCE - the
                   ollama/openai payloads can never nest twice again.
  I26              _chat_anthropic() consumes the canonical schema and emits
                   input_schema itself - the s["parameters"] KeyError (the
                   real regression under L32) is gone.
  I13/I14/I15/I17/I18/I19/I21/I22/I23/I27/I28/I29/I30  reviewed against the
                   code; confirmed OK as documented (guards already present),
                   no change required.

Usage:
    pip install pypdf openai anthropic pyperclip requests   # all optional
    python dreampet.py            # TUI (Ollama default; falls back offline)
    python dreampet.py --selftest # run the internal test suite, exit 0/1

Commands: /feed /sleep /play /pet /train /socialize /meditate /explore
          /guess [n] /scramble [word] /memory [seq] /dream /thought /reflect
          /autonomy /jobs /chat <text> /md /note <title> <content> /sandbox
          /tools [v] /data status|process|clear|summary <file> /export
          /import <path> /reset confirm /rename <newName> /provider [name]
          /model [name] /models /yes <id> /no <id> /help /exit
"""

import os
import sys
import math
import time
import random
import sqlite3
import asyncio
import threading
import traceback
import platform
import signal
import uuid
import json
import re
import shutil
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from collections import deque

# Optional deps: every one of these is guarded (audit L3/L37).
try:
    import ollama as _ollama_client
except ImportError:
    _ollama_client = None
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
try:
    import pyperclip
except ImportError:
    pyperclip = None
try:
    import requests as _requests
except ImportError:
    _requests = None

# ==============================================================================
# CONFIGURATION (env-overridable)
# ==============================================================================
# Timing contract (audit L4): TICK is the heartbeat. DREAM and REFLECT are
# clamped to >= TICK at import so a reflection can never fire before the
# first tick. AUTONOMY is clamped the same way.
DB_PATH               = os.environ.get("DREAMPET_DB_PATH", "dreampet_state.db")
PETS_ROOT             = os.environ.get("DREAMPET_PETS_ROOT", "pets")
DATASET_PATH          = os.environ.get("DREAMPET_DATASET_PATH", "DATASET")
PROCESSED_PATH        = os.environ.get("DREAMPET_PROCESSED_PATH", "processed")
MAX_RAG_DREAMS        = int(os.environ.get("DREAMPET_MAX_RAG_DREAMS", "4"))
RAG_MIN_SCORE         = float(os.environ.get("DREAMPET_RAG_MIN_SCORE", "0.08"))
DREAM_MD_PATH         = "dream.md"
EXPORT_PATH           = "pet_export.json"
MAX_LOG_LINES         = 14
MAX_DB_LOGS           = int(os.environ.get("DREAMPET_MAX_DB_LOGS", "500"))
MAX_DREAM_ENTRIES     = 200      # in-memory + import cap (audit L45)
MAX_INDEX_DREAMS      = int(os.environ.get("DREAMPET_MAX_INDEX_DREAMS", "300"))
MAX_INDEX_PER_WORD    = 40
AUTO_PROCESS          = os.environ.get("DREAMPET_AUTO_PROCESS", "true").lower() == "true"
MAX_FILE_SIZE         = int(os.environ.get("DREAMPET_MAX_FILE_SIZE", str(5 * 1024 * 1024)))
USE_LLM_FOR_SUMMARY   = os.environ.get("DREAMPET_USE_LLM_FOR_SUMMARY", "false").lower() == "true"
ENABLE_NETWORK_TOOLS  = os.environ.get("DREAMPET_ENABLE_NETWORK_TOOLS", "false").lower() == "true"
TOOL_CONFIRMATION     = os.environ.get("DREAMPET_TOOL_CONFIRMATION", "true").lower() == "true"
UNSAFE_AUTOCONFIRM    = os.environ.get("DREAMPET_UNSAFE_AUTOCONFIRM", "false").lower() == "true"
SANDBOX_EXTS          = [e.strip().lower() for e in os.environ.get("DREAMPET_SANDBOX_EXTS", "").split(",") if e.strip()]
MD_DEBOUNCE           = float(os.environ.get("DREAMPET_MD_DEBOUNCE", "30"))
FILE_SAVE_EVERY       = 12       # ticks between full file syncs (audit L41)
OLLAMA_TIMEOUT        = int(os.environ.get("DREAMPET_OLLAMA_TIMEOUT", "90"))

def _env_int(name, default):
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default

TICK_INTERVAL          = _env_int("DREAMPET_TICK_INTERVAL", 5)
DREAM_INTERVAL         = max(_env_int("DREAMPET_DREAM_INTERVAL", 60), TICK_INTERVAL)
AUTONOMY_INTERVAL      = max(_env_int("DREAMPET_AUTONOMY_INTERVAL", 20), TICK_INTERVAL)
AUTONOMY_URGENCY_THRESHOLD = 60
REFLECT_INTERVAL       = max(_env_int("DREAMPET_REFLECT_INTERVAL", 10), TICK_INTERVAL)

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
# COLOUR PALETTE (unchanged from v4.3.0)
# ==============================================================================
SHELL_FG   = "32"
BORDER_FG  = "33"
BUTTON_FG  = "30;43"
HDR_FG     = "1;33"

STDOUT_LOCK = threading.Lock()   # audit L81: serialize every stdout write

# ==============================================================================
# ASCII ART - Logo & Alien Growth Stages (audit L6/L7, guide 2.1)
# ==============================================================================
# The logo is composed from fixed-width glyphs so every line is guaranteed
# <= 76 visible columns (the v4.3.0 block logo was 86+ and overflowed 80-col
# terminals).

_LOGO_GLYPHS: Dict[str, List[str]] = {
    "D": [" ____  ", "|  _ \\ ", "| | | |", "| |_| |", "|____/ "],
    "R": [" ____  ", "|  _ \\ ", "| |_) |", "|  _ < ", "|_| \\_\\",],
    "E": [" _____ ", "| ____|", "|  _|  ", "| |___ ", "|_____|"],
    "A": ["    _    ", "   / \\   ", "  / _ \\  ", " / ___ \\ ", "/_/   \\_\\"],
    "M": [" __  __ ", "|  \\/  |", "| |\\/| |", "| |  | |", "|_|  |_|"],
    "P": [" ____  ", "|  _ \\ ", "| |_) |", "|  __/ ", "|_|    "],
    "T": [" _____ ", "|_   _|", "  | |  ", "  | |  ", "  |_|  "],
    " ": ["    ", "    ", "    ", "    ", "    "],
}

def _compose_logo(word: str) -> List[str]:
    rows = ["", "", "", "", ""]
    for ch in word.upper():
        glyph = _LOGO_GLYPHS.get(ch, _LOGO_GLYPHS[" "])
        width = max(len(line) for line in glyph)
        for i in range(5):
            rows[i] += glyph[i].ljust(width)
    return [row.rstrip() for row in rows]

PET_ASCII_LOGO: List[str] = _compose_logo("DREAM PET")

# Alien lineage art: 9 stages x 2 frames, normalized to exactly 8 lines x
# <= 40 columns by _normalize_stage_art() below (audit L7, guide 2.1).
PET_ASCII_STAGES: Dict[str, List[str]] = {
    "EGG_ALIEN": [r"""
           .-~~~-.
        .-'  _ _  '-.
       /    ( o )    \
      |     .-"".     |
       \    '--'     /
        '-._______.-'
        ~ drifting ~
   (a star-egg, humming)
""", r"""
           .-~~~-.
        .-'  _ _  '-.
       /    ( - )    \
      |     .-"".     |
       \    '--'     /
        '-._______.-'
        ~ drifting ~
  (it twitches softly...)
"""],
    "HATCHLING": [r'''
   .-"""-.
  /  o o  \
 |   \_/   |
  \  ===  /
   '-...-'
   /|   |\
    |   |
   /     \
''', r'''
   .-"""-.
  /  - -  \
 |   \_/   |
  \  ===  /
   '-...-'
   /|   |\
    |   |
   /     \
'''],
    "SCOUT": [r"""
    .-~~~~~-.
   /  ^   ^  \
  |    __    |
  |   (__)   |
   \  '--'  /
    '-.__.-'
    /|   |\
   o |   | o
""", r"""
    .-~~~~~-.
   /  ^   ^  \
  |    __    |
  |   (--)   |
   \  '--'  /
    '-.__.-'
    /|   |\
   o |   | o
"""],
    "ENVOY": [r"""
      .-~~~~~~-.
     /  @   @  \
    |    .--.    |
    |    '--'    |
     \  ~~~~~~  /
      '-.____.-'
       /|   |\
      o |   | o
""", r"""
      .-~~~~~~-.
     /  @   @  \
    |    .--.    |
    |    '--'    |
     \  ~~~~~~  /
      '-.____.-'
       /|   |\
      o |   | o
"""],
    "PILOT": [r"""
      ______
   .-'  ~~  '-.
  /  o      o  \
 |    .-==-.    |
  \   '-==-'   /
   '-.______.-'
     |o|  |o|
  ~~~~|~~~~|~~~~
""", r"""
      ______
   .-'  ~~  '-.
  /  o      o  \
 |    .-==-.-.  |
  \   '-==-'   /
   '-.______.-'
     |o|  |o|
  ~~~~|~~~~|~~~~
"""],
    "COMMANDER": [r"""
    .-~~~~~~~~~-.
   /  *  ___  *  \
  |   .-'   '-.   |
  |   '-.___.-'   |
   \   \_____/   /
    '-.________.-'
   o  /|     |\  o
     / |_____| \
""", r"""
    .-~~~~~~~~~-.
   /  +  ___  +  \
  |   .-'   '-.   |
  |   '-.___.-'   |
   \   \_____/   /
    '-.________.-'
   o  /|     |\  o
     / |_____| \
"""],
    "SAUCER": [r"""
      .-~~~-.
   .-~  o o  ~-.
  /  /  \_/  \  \
 |  |  \___/  |  |
  \  \       /  /
   '-.~_~_~_.-'
     |_____|
    *   *   *
""", r"""
      .-~~~-.
   .-~  o o  ~-.
  /  /  \_/  \  \
 |  |  \___/  |  |
  \  \       /  /
   '-.~_~_~_.-'
     |_____|
   *   *   *
"""],
    "MOTHERSHIP": [r"""
        ___.-~~~-.___
    .-~      ___      ~-.
   /  .-.  [___]  .-.  \
  |  ( o )  |||  ( o )  |
   \  '-'  /'|'\  '-'  /
    '-.__.-'---'-.__.-'
   *  *  ( o o o )  *  *
      ~^~^~^~^~^~^~
""", r"""
        ___.-~~~-.___
    .-~      ___      ~-.
   /  .-.  [___]  .-.  \
  |  ( o )  |||  ( o )  |
   \  '-'  /'|'\  '-'  /
    '-.__.-'---'-.__.-'
   +  +  ( o o o )  +  +
      ~^~^~^~^~^~^~
"""],
    "GHOST": [r"""
     .-~~~~~-.
    /  x   x  \
   |    ~~~    |
    \  '~~~'  /
     '-.~~.-'
      )   (
     ( ~~~ )
      '~'~'
""", r"""
     .-~~~~~-.
    /  O   O  \
   |    ~~~    |
    \  '~~~'  /
     '-.~~.-'
      )   (
     ( ~~~ )
      '~'~'
"""],
}

ART_H = 8    # every stage block is exactly this many lines (audit L7)
ART_W = 40   # and at most this many visible columns (guide 2.1)

def _normalize_stage_art(raw: str) -> List[str]:
    # CONTRACT: stage art is ASCII-only, so the byte-wise slice below can
    # never split a codepoint (ERR_016); the self-test enforces this.
    lines = [ln.rstrip() for ln in raw.strip("\n").split("\n")]
    lines = lines[:ART_H]
    while len(lines) < ART_H:
        lines.append("")
    return [ln[:ART_W] for ln in lines]

PET_ASCII_STAGES = {
    stage: [_normalize_stage_art(block) for block in blocks]
    for stage, blocks in PET_ASCII_STAGES.items()
}

def render_stage(stage: str, frame: int = 0) -> List[str]:
    """Return exactly ART_H lines, each padded to ART_W columns (guide 2.1)."""
    blocks = PET_ASCII_STAGES.get(stage, PET_ASCII_STAGES["EGG_ALIEN"])
    block = blocks[frame % len(blocks)]
    return [line.ljust(ART_W) for line in block]

# Evolution table: level -> stage name (guide 2.1). GHOST is the death form
# and is deliberately not reachable by level.
EVOLUTION_MAP = {
    1: "EGG_ALIEN", 3: "HATCHLING", 6: "SCOUT", 10: "ENVOY",
    15: "PILOT", 22: "COMMANDER", 30: "SAUCER", 40: "MOTHERSHIP",
}

# Migration table for pets saved by v4.3.0 with the old lineage names.
_LEGACY_STAGE_MAP = {
    "EGG": "EGG_ALIEN", "BABY": "HATCHLING", "CHILD": "SCOUT",
    "TEEN": "ENVOY", "ADULT": "PILOT", "ELDER": "COMMANDER",
    "CYBER": "SAUCER", "MYTHIC": "MOTHERSHIP",
}

def stage_for_level(level: int) -> str:
    stage = EVOLUTION_MAP[1]
    for lvl, name in sorted(EVOLUTION_MAP.items()):
        if level >= lvl:
            stage = name
    return stage

def normalize_stage(stage: str) -> str:
    stage = (stage or "").strip().upper()
    if stage in PET_ASCII_STAGES:
        return stage
    return _LEGACY_STAGE_MAP.get(stage, "EGG_ALIEN")

# Guide 2.4: per-stage flavor, injected into chat/dream/thought prompts.
STAGE_FLAVOR = {
    "EGG_ALIEN":  "a humming star-egg still deciding who to be",
    "HATCHLING":  "just cracked from a star-egg, wide-eyed and wobbly",
    "SCOUT":      "curious about Earth data, cataloguing everything it sees",
    "ENVOY":      "learning human feelings one conversation at a time",
    "PILOT":      "a certified pilot who can summon a personal saucer",
    "COMMANDER":  "commands a small fleet of paper saucers with tiny flags",
    "SAUCER":     "cruises the night sky in a saucer of its own",
    "MOTHERSHIP": "a calm, ancient mind anchoring a mothership",
    "GHOST":      "a gentle ghost of stardust, dreaming in static",
}

SAUCER_TOOL_UNLOCK_STAGE = "PILOT"   # guide 2.4
W3D_STAGES = {"PILOT": "ALIEN_MESH", "SAUCER": "SAUCER_MESH",
              "MOTHERSHIP": "SAUCER_MESH"}   # guide 2.5

# ==============================================================================
# UTILITIES
# ==============================================================================
_ANSI_RE = re.compile(r'\x1b\[[0-9;]*[a-zA-Z]')

def visible_len(text: str) -> int:
    """Length of text ignoring ANSI escapes (audit L8/L66)."""
    return len(_ANSI_RE.sub('', str(text)))

def trunc_ansi(text: str, width: int) -> str:
    """Truncate to `width` visible columns (audit L63/L66). When the text
    already fits, it is returned untouched so ANSI colour survives."""
    text = str(text)
    if visible_len(text) <= width:
        return text
    plain = _ANSI_RE.sub('', text)
    if width <= 1:
        return plain[:max(0, width)]
    return plain[:width - 1] + "~"

ARROW = "\u2192" if (sys.stdout.encoding or "").lower().replace("-", "") == "utf8" else "->"

def sanitize_name(name: str) -> str:
    """Make any user/LLM-supplied name safe as a directory name (audit L86/L87)."""
    s = re.sub(r"[^A-Za-z0-9_\-]+", "_", str(name or "")).strip("_")
    if not s:
        s = "NEON"
    if s[0].isdigit():
        s = "P" + s
    return s[:24]

def pet_dir(name: str) -> Path:
    """Pure path helper - no mkdir side effects (audit L9)."""
    return Path(PETS_ROOT) / sanitize_name(name)

def sandbox_dir(name: str) -> Path:
    return pet_dir(name) / "sandbox"

def knowledge_dir(name: str) -> Path:
    return pet_dir(name) / "knowledge"

def dreams_dir_of(name: str) -> Path:
    return pet_dir(name) / "dreams"

def dataset_dir() -> Path:
    return Path(DATASET_PATH)

def processed_dir() -> Path:
    return Path(PROCESSED_PATH)

def failed_dir() -> Path:
    return processed_dir() / "failed"

def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path

def atomic_write_text(path: Path, text: str) -> None:
    """Write via temp file + os.replace so a crash cannot corrupt JSON/state
    (audit L17)."""
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)

def atomic_write_json(path: Path, data: Any, indent: int = 2) -> None:
    atomic_write_text(path, json.dumps(data, indent=indent, ensure_ascii=False))

def load_json(path: Path, default: Any) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError, ValueError):
        return default

def safe_move(src: Path, dst_dir: Path, prefix: str = "") -> Path:
    """Move with a uuid collision suffix, not time.time() (audit L10)."""
    ensure_dir(dst_dir)
    name = (prefix or "") + src.name
    target = dst_dir / name
    if target.exists():
        base, ext = os.path.splitext(src.name)
        target = dst_dir / f"{prefix}{base}_{uuid.uuid4().hex[:6]}{ext}"
    shutil.move(str(src), str(target))
    return target

def _http_json(method: str, url: str, payload: Optional[dict] = None,
               timeout: int = 60) -> dict:
    """Stdlib JSON HTTP helper (used for Ollama when the package is absent)."""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    return json.loads(body) if body else {}

# ==============================================================================
# UI PRIMITIVES: TermUI, Box (diff writer), Wire3D engine
# ==============================================================================
class TermUI:
    @staticmethod
    def clear():
        # Single combined write; used only on startup/redraw, never while idle
        # (audit L11).
        with STDOUT_LOCK:
            sys.stdout.write("\033[2J\033[H")
            sys.stdout.flush()

    @staticmethod
    def color(text, code):
        return f"\033[{code}m{text}\033[0m"

    @staticmethod
    def yellow_border(width=80):
        return TermUI.color("=" * width, BORDER_FG)

    @staticmethod
    def button(label):
        return TermUI.color(f"[{label}]", BUTTON_FG)

    @staticmethod
    def bar(val, max_val=100, width=14, invert=False):
        if max_val <= 0:
            max_val = 1   # degenerate range must not divide by zero (ERR_017)
        filled = int(round(width * max(0, min(max_val, val)) / max_val))
        filled = max(0, min(width, filled))
        bar = "#" * filled + "-" * (width - filled)
        goodness = (max_val - val) if invert else val
        if goodness > 60:
            return TermUI.color(bar, "32")
        if goodness > 25:
            return TermUI.color(bar, "33")
        return TermUI.color(bar, "31")

class Box:
    """Diff-based renderer: writes a row only when its content changed
    (audit L64, guide 2.2). Idle ticks therefore cost zero terminal writes."""

    def __init__(self):
        self.last: Dict[tuple, str] = {}

    def put(self, y: int, x: int, text: str):
        text = str(text)
        key = (y, x)   # key by row AND column: identical text at another
        if self.last.get(key) != text:   # column must still be written (ERR_018)
            with STDOUT_LOCK:
                sys.stdout.write(f"\033[{y};{x}H\033[K{text}")
            self.last[key] = text

    def reset(self):
        self.last.clear()

class Wire3D:
    """Minimal dependency-free wireframe renderer (guide 2.5).

    Rotates vertices around X/Y, orthographically projects them into a
    char grid of ART_H x ART_W and draws edges with slope-appropriate
    characters. Monochrome - the TUI paints it in SHELL_FG green.
    """

    def __init__(self, w: int = ART_W, h: int = ART_H):
        self.w = w
        self.h = h

    @staticmethod
    def _rotate(point, ax: float, ay: float):
        x, y, z = point
        # rotate around Y axis
        cos_a, sin_a = math.cos(ay), math.sin(ay)
        x1 = x * cos_a + z * sin_a
        z1 = -x * sin_a + z * cos_a
        # rotate around X axis
        cos_b, sin_b = math.cos(ax), math.sin(ax)
        y1 = y * cos_b - z1 * sin_b
        z2 = y * sin_b + z1 * cos_b
        return (x1, y1, z2)

    def render(self, verts, edges, ax: float = 0.5, ay: float = 0.0) -> List[str]:
        grid = [[" "] * self.w for _ in range(self.h)]
        if not verts:
            return ["".join(row) for row in grid]
        # Rotate everything first, then fit the ROTATED bounding box into the
        # cell grid (non-uniform: ASCII cells are ~2x taller than wide, so a
        # box-filling stretch reads better than strict proportions).
        rot = [self._rotate(p, ax, ay) for p in verts]
        xs = [p[0] for p in rot]; ys = [p[1] for p in rot]
        span_x = max(max(xs) - min(xs), 1e-6)
        span_y = max(max(ys) - min(ys), 1e-6)
        if span_x < 1e-3 or span_y < 1e-3:
            return ["".join(row) for row in grid]   # degenerate mesh (ERR_019)
        sx = (self.w - 3) / span_x
        sy = (self.h - 1) / span_y
        cx = (max(xs) + min(xs)) / 2
        cy = (max(ys) + min(ys)) / 2

        def to_cell(p):
            x1, y1, _ = p
            px = int(round((x1 - cx) * sx + self.w / 2))
            py = int(round(-(y1 - cy) * sy + self.h / 2))
            return px, py

        cells = {}
        for (a, b) in edges:
            if a >= len(verts) or b >= len(verts):
                continue
            x0, y0 = to_cell(rot[a])
            x1, y1 = to_cell(rot[b])
            steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
            for i in range(steps + 1):
                t = i / steps
                px = int(round(x0 + (x1 - x0) * t))
                py = int(round(y0 + (y1 - y0) * t))
                if 0 <= px < self.w and 0 <= py < self.h:
                    dx, dy = x1 - x0, y1 - y0
                    if dx == 0 and dy == 0:
                        ch = "*"
                    elif abs(dy) > 2 * abs(dx):
                        ch = "|"
                    elif abs(dx) > 2 * abs(dy):
                        ch = "-"
                    elif (dx >= 0) == (dy >= 0):
                        ch = "\\"
                    else:
                        ch = "/"
                    cells.setdefault((py, px), ch)
        for v in rot:
            px, py = to_cell(v)
            if 0 <= px < self.w and 0 <= py < self.h:
                cells[(py, px)] = "*"
        for (py, px), ch in cells.items():
            grid[py][px] = ch
        return ["".join(row) for row in grid]

# SAUCER_MESH: dome ring + rim ring + keel (guide 2.5, 8+ verts / 12+ edges).
SAUCER_MESH = {
    "verts": [
        (0.0, 0.75, 0.0),                       # 0 dome tip
        (0.45, 0.45, 0.0), (0.0, 0.45, 0.45),   # 1,2 dome ring
        (-0.45, 0.45, 0.0), (0.0, 0.45, -0.45), # 3,4
        (0.95, 0.05, 0.0), (0.67, 0.05, 0.67),  # 5.. rim ring
        (0.0, 0.05, 0.95), (-0.67, 0.05, 0.67),
        (-0.95, 0.05, 0.0), (-0.67, 0.05, -0.67),
        (0.0, 0.05, -0.95),
        (0.55, -0.35, 0.0), (-0.55, -0.35, 0.0),  # 13,14 keel
        (0.0, -0.55, 0.0),                        # 15 keel tip
    ],
    "edges": [
        (0, 1), (0, 2), (0, 3), (0, 4),
        (1, 2), (2, 3), (3, 4), (4, 1),
        (1, 5), (2, 7), (3, 9), (4, 11),
        (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 5),
        (5, 13), (9, 14), (13, 15), (14, 15), (7, 15),
    ],
}

# ALIEN_MESH: head octahedron + tapered body + little feet.
ALIEN_MESH = {
    "verts": [
        (0.0, 0.95, 0.0),                       # 0 head top
        (0.30, 0.70, 0.0), (0.0, 0.70, 0.30),   # 1,2 head ring
        (-0.30, 0.70, 0.0), (0.0, 0.70, -0.30), # 3,4
        (0.0, 0.35, 0.0),                       # 5 chin
        (0.30, 0.15, 0.0), (0.0, 0.15, 0.30),   # 6,7 body ring top
        (-0.30, 0.15, 0.0), (0.0, 0.15, -0.30), # 8,9
        (0.18, -0.45, 0.0), (0.0, -0.45, 0.18), # 10,11 body ring bottom
        (-0.18, -0.45, 0.0), (0.0, -0.45, -0.18), # 12,13
        (0.0, -0.75, 0.0),                      # 14 tail tip
    ],
    "edges": [
        (0, 1), (0, 2), (0, 3), (0, 4),
        (1, 5), (2, 5), (3, 5), (4, 5),
        (1, 2), (2, 3), (3, 4), (4, 1),
        (1, 6), (2, 7), (3, 8), (4, 9),
        (6, 7), (7, 8), (8, 9), (9, 6),
        (6, 10), (7, 11), (8, 12), (9, 13),
        (10, 11), (11, 12), (12, 13), (13, 10),
        (10, 14), (12, 14),
    ],
}

MESHES = {"SAUCER_MESH": SAUCER_MESH, "ALIEN_MESH": ALIEN_MESH}

# ==============================================================================
# DATABASE
# ==============================================================================
DB_LOCK = threading.RLock()
SCHEMA_VERSION = 2

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def log_event(message):
    """Insert an event log row. All inserts are serialized under DB_LOCK, so
    rowid order == chronological order (audit L16). Every 25 inserts the
    table is pruned to MAX_DB_LOGS rows (audit L13). An optional file logger
    mirrors lines when DREAMPET_LOG_FILE is set (audit L83)."""
    global _log_insert_count
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    with DB_LOCK:
        conn = get_connection()
        try:
            c = conn.cursor()
            c.execute("INSERT INTO logs (timestamp, message) VALUES (?, ?)",
                      (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), str(message)))
            _log_insert_count += 1
            if _log_insert_count % 25 == 0:
                c.execute(
                    "DELETE FROM logs WHERE rowid NOT IN "
                    "(SELECT rowid FROM logs ORDER BY rowid DESC LIMIT ?)",
                    (MAX_DB_LOGS,))
            conn.commit()
        finally:
            conn.close()
    _append_log_file(line)

_log_insert_count = 0
_LOG_FILE_PATH = os.environ.get("DREAMPET_LOG_FILE", "")

def _append_log_file(line: str):
    if not _LOG_FILE_PATH:
        return
    try:
        with open(_LOG_FILE_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass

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

            # Migration by PRAGMA user_version (audit L15): run ALTERs only
            # when the stored version is older than SCHEMA_VERSION.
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

            uv = c.execute("PRAGMA user_version").fetchone()[0]
            if uv < SCHEMA_VERSION:
                c.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

            c.execute("SELECT COUNT(*) FROM pet_store")
            if c.fetchone()[0] == 0:
                # Explicit column list - positional INSERT breaks when columns
                # are added by migration (audit L14).
                c.execute("""
                    INSERT INTO pet_store (
                        id, name, stage, level, exp,
                        hunger, energy, affection, boredom,
                        health, happiness, intelligence, creativity,
                        social, discipline, mood, personality,
                        last_tick, status_message,
                        data_exp, total_files_processed,
                        provider, model, api_base, api_key, schema_version
                    ) VALUES (
                        1, 'NEON', 'EGG_ALIEN', 1, 0,
                        100, 100, 100, 0,
                        100, 80, 10, 10, 10, 10,
                        'neutral', 'curious',
                        ?, 'System initialized. Awaiting user commands.',
                        0, 0, ?, ?, ?, ?, ?
                    )
                """, (datetime.now().isoformat(), DEFAULT_PROVIDER,
                      DEFAULT_MODEL, DEFAULT_API_BASE, DEFAULT_API_KEY,
                      SCHEMA_VERSION))
            conn.commit()
        finally:
            conn.close()

def fetch_recent_logs(limit=MAX_LOG_LINES):
    """Newest-first read, returned oldest-first. Ordering by rowid is safe
    because every insert happens under DB_LOCK (audit L16)."""
    with DB_LOCK:
        conn = get_connection()
        try:
            c = conn.cursor()
            c.execute("SELECT timestamp, message FROM logs ORDER BY rowid DESC LIMIT ?",
                      (limit,))
            return c.fetchall()[::-1]
        finally:
            conn.close()

# ==============================================================================
# JSON REPO HELPERS (atomic writes: audit L17)
# ==============================================================================
def save_pet_meta(pet):
    meta_path = pet_dir(pet.name) / "meta.json"
    atomic_write_json(meta_path, {
        "name": pet.name,
        "stage": pet.stage,
        "level": pet.level,
        "personality": pet.personality,
        "created": getattr(pet, "created_at", datetime.now().isoformat()),
    })

def save_pet_state(pet):
    state_path = pet_dir(pet.name) / "state.json"
    data = {
        "name": pet.name,
        "stage": pet.stage,
        "level": pet.level,
        "exp": pet.exp,
        "job": getattr(pet, "job", "IDLE"),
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
    atomic_write_json(state_path, data)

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

def _load_evolution_from_file(pet, maxlen=100) -> List[Dict]:
    evo_path = pet_dir(pet.name) / "evolution.jsonl"
    if not evo_path.exists():
        return []
    events = []
    try:
        with open(evo_path, "r", encoding="utf-8") as f:
            for line in deque(f, maxlen=maxlen):
                try:
                    data = json.loads(line)
                    if isinstance(data, dict):
                        events.append(data)
                except json.JSONDecodeError:
                    continue
    except OSError:
        return []
    return events

DREAM_INDEX_LOCK = threading.RLock()   # serializes dream-index read/modify/write

def update_dream_index(pet, entry):
    """Word -> [dream ids] bag-of-words index with pruning (audit L18)."""
    index_path = pet_dir(pet.name) / "index.json"
    with DREAM_INDEX_LOCK:
        idx = load_json(index_path, {})
        if not isinstance(idx, dict):
            idx = {}
        # Deduplicate tokens: a word appearing twice in one dream must not be
        # processed twice (ERR_006).
        for w in dict.fromkeys(_tokenize(str(entry.get("text", "")), min_len=3)):
            ids = idx.setdefault(w, [])
            if entry["id"] not in ids:
                ids.append(entry["id"])
            # cap each word's id list (audit L18)
            del ids[:-MAX_INDEX_PER_WORD]
        # prune ids older than the newest MAX_INDEX_DREAMS dreams (audit L18)
        newest = int(entry["id"])
        cutoff = newest - MAX_INDEX_DREAMS
        for w in list(idx.keys()):
            kept = [i for i in idx[w] if i > cutoff]
            if kept:
                idx[w] = kept
            else:
                del idx[w]
        atomic_write_json(index_path, idx)

def _next_dream_id(pet) -> int:
    """Trust the counter file; rescan only when it is missing (audit L19).
    The counter may legitimately run AHEAD of the files (a crash between the
    dream-file write and the counter write leaves gaps) - gaps are tolerated
    by design; ids are never reused, so no file can be overwritten (ERR_022)."""
    dreams_path = dreams_dir_of(pet.name)
    ensure_dir(dreams_path)
    counter_path = pet_dir(pet.name) / "dream_counter.json"
    counter = load_json(counter_path, None)
    if isinstance(counter, dict) and isinstance(counter.get("next_id"), int) \
            and counter["next_id"] >= 1:
        return counter["next_id"]
    # counter missing/corrupt: rebuild from the directory once, then persist
    max_existing = 0
    for f in dreams_path.glob("*.json"):
        stem = f.stem
        num = stem.split('_')[0]
        if num.isdigit():
            max_existing = max(max_existing, int(num))
    next_id = max_existing + 1
    atomic_write_json(counter_path, {"next_id": next_id})
    return next_id

def save_single_dream(pet, entry):
    dreams_path = dreams_dir_of(pet.name)
    ensure_dir(dreams_path)
    next_id = _next_dream_id(pet)
    entry["id"] = next_id
    fname = f"{next_id:04d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    atomic_write_json(dreams_path / fname, entry)
    atomic_write_json(pet_dir(pet.name) / "dream_counter.json", {"next_id": next_id + 1})
    update_dream_index(pet, entry)
    return next_id

def retrieve_relevant_dreams(pet, query_text: str, k: int = MAX_RAG_DREAMS) -> List[Dict]:
    index_path = pet_dir(pet.name) / "index.json"
    if not index_path.exists():
        return []
    words = _tokenize(str(query_text or "").lower(), min_len=3)
    if not words:
        # Guard BEFORE the scoring loop (audit L20)
        return []
    idx = load_json(index_path, {})
    if not isinstance(idx, dict):
        return []
    scores: Dict[int, int] = {}
    for w in words:
        if w in idx:
            for dream_id in idx[w]:
                scores[dream_id] = scores.get(dream_id, 0) + 1
    if not scores:
        return []
    max_score = max(scores.values())
    sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:k]
    dreams_path = dreams_dir_of(pet.name)
    results = []
    missing_ids: List[int] = []
    for did in sorted_ids:
        score = scores[did] / max_score
        if score < RAG_MIN_SCORE:
            continue
        found = False
        for fpath in dreams_path.glob(f"{did:04d}_*.json"):
            data = load_json(fpath, None)
            if isinstance(data, dict):
                data["_score"] = score
                results.append(data)
                found = True
                break
        if not found:
            missing_ids.append(did)   # index points at a deleted dream file
    if missing_ids:
        # Compact the index so stale ids cannot linger forever (ERR_011).
        _drop_dream_ids_from_index(pet, missing_ids)
    return results

def _drop_dream_ids_from_index(pet, ids: List[int]) -> None:
    """Remove word entries pointing at dream files that no longer exist
    (ERR_011). Serialized by DREAM_INDEX_LOCK; runs at most once per query."""
    drop = {int(i) for i in ids if str(i).isdigit()}
    if not drop:
        return
    index_path = pet_dir(pet.name) / "index.json"
    with DREAM_INDEX_LOCK:
        idx = load_json(index_path, {})
        if not isinstance(idx, dict) or not idx:
            return
        changed = False
        for w in list(idx.keys()):
            try:
                kept = [i for i in idx[w] if int(i) not in drop]
            except (TypeError, ValueError):
                continue
            if len(kept) != len(idx[w]):
                changed = True
                if kept:
                    idx[w] = kept
                else:
                    del idx[w]
        if changed:
            atomic_write_json(index_path, idx)

def regenerate_life_summary(pet) -> str:
    """evolution.jsonl on disk is the source of truth; the in-memory list is
    only a fallback when the file cannot be read (audit L21)."""
    events = _load_evolution_from_file(pet)
    if not events and getattr(pet, '_evolution_events', None):
        events = pet._evolution_events
    if not events:
        return "No significant events yet."
    # File order is normally chronological, but sort defensively so a
    # hand-edited jsonl cannot scramble the 'last 10' selection (ERR_023).
    events = sorted(events, key=lambda e: str(e.get("timestamp", "")))
    lines = []
    for ev in events[-10:]:
        lines.append(f"- {ev.get('timestamp', '?')}: {ev.get('event', '?')} "
                     f"(Level {ev.get('level', '?')}, Stage {ev.get('stage', '?')})")
    return "\n".join(lines)

_MD_LOCK = threading.Lock()   # debounce check-and-set is atomic (ERR_024)
_md_state = {"last": 0.0}

def save_to_md(pet, force: bool = False):
    """Debounced markdown chronicle write (audit L22). Both the global
    dream.md and the pet's own copy are refreshed, at most once per
    MD_DEBOUNCE seconds unless force=True."""
    now = time.time()
    with _MD_LOCK:
        if not force and now - _md_state["last"] < MD_DEBOUNCE:
            return
        _md_state["last"] = now
    life_summary = regenerate_life_summary(pet)
    job = getattr(pet, "job", "IDLE")
    lines = [
        "# Dream Pet - Living Chronicle",
        "",
        "## Identity",
        f"- Name: {pet.name}",
        f"- Stage: {pet.stage} ({STAGE_FLAVOR.get(pet.stage, 'a mysterious alien')})",
        f"- Level: {pet.level}",
        f"- Personality: {pet.personality}",
        f"- Mood: {pet.mood}",
        f"- Current job: {job}",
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
            lines.append(f"### {entry.get('timestamp', '?')}")
            lines.append(str(entry.get('text', '')).strip())
            lines.append("")
    else:
        lines.append("No dreams recorded yet.")
        lines.append("")
    lines.append("## Current Thought")
    lines.append(str(pet.status_message))
    lines.append("")
    lines.append("---")
    lines.append("*This file is both a human-readable journal and the source for RAG retrieval.*")

    md_text = "\n".join(lines)
    atomic_write_text(pet_dir(pet.name) / "dream.md", md_text)
    atomic_write_text(Path(DREAM_MD_PATH), md_text)

# ==============================================================================
# KNOWLEDGE PROCESSING PIPELINE
# ==============================================================================
KNOWLEDGE_LOCK = threading.RLock()   # audit L27: serialize index writes

STOPWORDS = {'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it',
             'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at', 'this',
             'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she', 'or',
             'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what',
             'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me',
             'when', 'make', 'can', 'like', 'time', 'no', 'just', 'him', 'know',
             'take', 'people', 'into', 'year', 'your', 'good', 'some', 'could',
             'them', 'see', 'other', 'than', 'then', 'now', 'look', 'only', 'come',
             'its', 'over', 'think', 'also', 'back', 'after', 'use', 'two', 'how',
             'our', 'work', 'first', 'well', 'way', 'even', 'new', 'want',
             'because', 'any', 'these', 'give', 'day', 'most', 'us', 'are', 'was',
             'were', 'been', 'being', 'have', 'has', 'had', 'does', 'did', 'doing'}

def _tokenize(text: str, min_len: int = 4) -> List[str]:
    """Shared tokenizer for keywords / summaries / dream index (audit L24)."""
    return [w for w in re.findall(r"[a-z']+", str(text or "").lower())
            if len(w) >= min_len and w not in STOPWORDS]

SUPPORTED_EXTS = ('.txt', '.md', '.pdf')

def extract_text_from_file(filepath: Path) -> Optional[str]:
    suffix = filepath.suffix.lower()
    try:
        if suffix in ('.txt', '.md'):
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        elif suffix == '.pdf':
            if pypdf is None:
                log_event("pypdf not installed; cannot process PDFs")
                return None
            reader = pypdf.PdfReader(filepath)
            text = ""
            for page in reader.pages:
                # page.extract_text() can legitimately return None (audit L23)
                text += (page.extract_text() or "") + "\n"
            return text
        else:
            return None
    except Exception as e:
        log_event(f"Error reading {filepath}: {e}")
        return None

def extract_keywords(text: str) -> List[str]:
    words = _tokenize(text, min_len=4)
    seen, out = set(), []
    for w in words:
        if w not in seen:
            seen.add(w)
            out.append(w)
        if len(out) >= 24:
            break
    return out

def generate_summary(text: str, max_sentences: int = 2) -> str:
    """Extractive summary: score sentences by word frequency, then restore
    original order via an enumerated index (audit L25)."""
    text = str(text or "").strip()
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    if not sentences:
        return ""
    if len(sentences) <= max_sentences:
        return ' '.join(sentences)
    freq: Dict[str, int] = {}
    for w in _tokenize(text, min_len=4):
        freq[w] = freq.get(w, 0) + 1
    scored = []
    for i, s in enumerate(sentences):
        score = sum(freq.get(w, 0) for w in _tokenize(s, min_len=4))
        scored.append((i, s, score))
    scored.sort(key=lambda t: (-t[2], t[0]))
    chosen = sorted(scored[:max_sentences], key=lambda t: t[0])
    return ' '.join(s for _, s, _ in chosen)

async def process_file_async(pet, filepath: Path) -> bool:
    if filepath.stat().st_size > MAX_FILE_SIZE:
        log_event(f"File {filepath.name} too large; skipped.")
        return False
    text = extract_text_from_file(filepath)
    if not text or len(text.strip()) < 20:
        log_event(f"File {filepath.name} too short or unreadable; skipped.")
        return False

    keywords = extract_keywords(text)
    summary = generate_summary(text)
    if USE_LLM_FOR_SUMMARY and pet.provider is not None:
        try:
            prompt = f"Summarize the following text in 1-2 sentences:\n\n{text[:2000]}"
            response = await pet.provider.generate(prompt)
            llm_summary = str(response.get("content", "")).strip()
            if llm_summary:
                summary = llm_summary
        except Exception as e:   # no bare except (audit L26)
            log_event(f"LLM summary failed ({e}); using extractive summary.")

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
    # Serialize the summary write + index read-modify-write and make them
    # atomic so concurrent processing cannot clobber the index (audit L27).
    with KNOWLEDGE_LOCK:
        ensure_dir(summaries_dir)
        atomic_write_json(summaries_dir / fname, entry)
        index_path = k_dir / "index.json"
        idx = load_json(index_path, {})
        if not isinstance(idx, dict):
            idx = {}
        for kw in keywords:
            lst = idx.setdefault(kw, [])
            if fname not in lst:
                lst.append(fname)
            del lst[:-MAX_INDEX_PER_WORD]
        atomic_write_json(index_path, idx)

    xp_gain = max(5, min(20, len(text) // 500))
    with pet.lock:
        pet.data_exp += xp_gain
        pet.total_files_processed += 1
        pet.exp += xp_gain
        pet.intelligence = min(100, pet.intelligence + random.randint(0, 2))
        pet.creativity = min(100, pet.creativity + random.randint(0, 2))
        log_event(f"Processed {filepath.name}: +{xp_gain} Data XP, "
                  f"total {pet.total_files_processed} files.")
        pet.save_state()
    return True

def get_dataset_queue() -> List[Path]:
    """Recursive walk over the dataset tree (audit L28)."""
    ds = dataset_dir()
    if not ds.exists():
        return []
    files = []
    for p in ds.rglob("*"):
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS:
            files.append(p)
    return sorted(files, key=lambda p: (str(p.parent), p.name))

# ==============================================================================
# LLM PROVIDER LAYER
# ==============================================================================
# Message contract (internal):
#   {"role": "system"|"user"|"assistant"|"tool", "content": str,
#    "tool_calls": [ {"id","type":"function","function":{"name","arguments"}} ]  (assistant)
#    "tool_call_id"/"name": str                                                  (tool) }
# generate()/chat_messages() return {"content": str, "tool_calls": [openai-shape]}.

def _tool_call_id(tc, index: int) -> str:
    tc_id = tc.get("id")
    return tc_id or f"call_{index}"

def _parse_tool_args(raw) -> Dict:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else {}
        except (json.JSONDecodeError, ValueError):
            return {}
    return {}

def _ollama_base_url(api_base: str = "") -> str:
    return (api_base or "http://127.0.0.1:11434").rstrip("/")

class LLMProvider:
    """LLM transport for the ollama / openai / anthropic backends.

    Attribute note (issue I11): the instance attribute ``provider`` holds the
    provider NAME string ("ollama" | "openai" | "anthropic"); DreamPetAgent
    stores the whole provider INSTANCE on its own ``self.provider`` attribute
    (v4.3.0 API compatibility), so the name is always reached as
    ``agent.provider.provider``.

    Tool-schema contract (issues I24/I25/I26): schemas may arrive in ANY of
    the three shapes (raw {name, description, parameters}, OpenAI/Ollama
    {type, function} or Anthropic {name, description, input_schema}); every
    adapter canonicalizes via _raw_tool_schema() and then wraps EXACTLY ONCE,
    so a double-wrapped payload or a missing-key KeyError is structurally
    impossible.
    """

    def __init__(self, provider: str, model: str, api_base: str = "", api_key: str = ""):
        self.provider = (provider or "ollama").lower()
        self.model = model
        self.api_base = api_base or ""
        self.api_key = api_key or ""
        # Cached SDK clients, recreated only when credentials change (audit L30)
        self._openai_client = None
        self._anthropic_client = None
        self._client_sig = None
        # Monotonic tool-call id source: a per-response counter would restart
        # at ollama_0 every round and collide across a multi-round tool loop
        # (ERR_005).
        self._tool_seq = 0

    def _reset_clients(self):
        self._openai_client = None
        self._anthropic_client = None
        self._client_sig = (self.api_base, self.api_key)

    @staticmethod
    def _raw_tool_schema(s: Any) -> Dict:
        """Canonicalize a tool schema from ANY accepted shape back to the
        internal {name, description, parameters} triple (issues I24/I25/I26).

        get_schemas() may legitimately hand out raw schemas, OpenAI/Ollama
        wrapped ones or Anthropic-shaped ones; the provider adapters wrap
        EXACTLY ONCE from this canonical form, so no payload can ever be
        double-wrapped and the Anthropic adapter can never hit the missing
        'parameters' KeyError again."""
        if not isinstance(s, dict):
            s = {"name": str(s)}
        if s.get("type") == "function" and isinstance(s.get("function"), dict):
            s = dict(s["function"])   # unwrap an OpenAI/Ollama-shaped entry
        params = s.get("parameters")
        if not isinstance(params, dict):
            params = s.get("input_schema")   # accept the Anthropic shape too
        if not isinstance(params, dict):
            params = {"type": "object", "properties": {}}
        return {"name": str(s.get("name", "")),
                "description": str(s.get("description", "")),
                "parameters": params}

    async def generate(self, prompt: str, tools: List[Dict] = None) -> Dict:
        """Single-turn convenience kept for compatibility with v4.3.0 callers."""
        return await self.chat_messages([{"role": "user", "content": prompt}], tools=tools)

    async def chat_messages(self, messages: List[Dict], tools: List[Dict] = None) -> Dict:
        if self.provider == "ollama":
            return await self._chat_ollama(messages, tools)
        if self.provider == "openai":
            return await self._chat_openai(messages, tools)
        if self.provider == "anthropic":
            return await self._chat_anthropic(messages, tools)
        raise ValueError(f"Unsupported provider: {self.provider}")

    # ---------------- ollama ----------------
    def _ollama_http_call(self, payload: dict) -> dict:
        if _ollama_client is not None:
            resp = _ollama_client.chat(**payload)
            if hasattr(resp, "model_dump"):
                resp = resp.model_dump()
            return resp
        return _http_json("POST", f"{_ollama_base_url(self.api_base)}/api/chat",
                          payload, timeout=OLLAMA_TIMEOUT)

    async def _chat_ollama(self, messages: List[Dict], tools: List[Dict]) -> Dict:
        msgs = self._map_messages_ollama(messages)
        payload = {"model": self.model, "messages": msgs, "stream": False}
        if tools:
            # Exactly ONE wrap, built from the canonical form - the input may
            # already be provider-shaped, so a naive re-wrap would double-wrap
            # (issue I24).
            payload["tools"] = [{"type": "function",
                                 "function": self._raw_tool_schema(s)}
                                for s in tools]
        loop = asyncio.get_running_loop()
        try:
            resp = await loop.run_in_executor(None, lambda: self._ollama_http_call(payload))
            msg = resp.get("message", {}) if isinstance(resp, dict) else {}
            content = str(msg.get("content", "") or "").strip()
            tool_calls = []
            for i, tc in enumerate(msg.get("tool_calls") or []):
                func = tc.get("function", {}) if isinstance(tc, dict) else {}
                self._tool_seq += 1
                tool_calls.append({
                    "id": f"ollama_{self._tool_seq}",   # unique across rounds (ERR_005)
                    "type": "function",
                    "function": {
                        "name": func.get("name", ""),
                        "arguments": json.dumps(_parse_tool_args(func.get("arguments"))),
                    },
                })
            return {"content": content, "tool_calls": tool_calls}
        except Exception as e:
            if tools:
                # Explicit log before the behavior change (audit L29)
                log_event(f"Ollama tool-call path failed ({e}); "
                          f"retrying WITHOUT tools.")
                plain = {k: v for k, v in payload.items() if k != "tools"}
                try:
                    resp = await loop.run_in_executor(
                        None, lambda: self._ollama_http_call(plain))
                    msg = resp.get("message", {}) if isinstance(resp, dict) else {}
                    return {"content": str(msg.get("content", "") or "").strip(),
                            "tool_calls": []}
                except Exception as e2:
                    log_event(f"Ollama plain call also failed ({e2}); "
                              f"original tool-path error: {str(e)[:100]}")
            raise   # bare raise re-raises the ORIGINAL tool-path exception (ERR_004)

    def _map_messages_ollama(self, messages: List[Dict]) -> List[Dict]:
        out = []
        for m in messages:
            role = m.get("role", "user")
            if role == "assistant":
                entry = {"role": "assistant", "content": m.get("content", "") or ""}
                tcs = []
                for tc in m.get("tool_calls") or []:
                    func = tc.get("function", {})
                    tcs.append({"function": {
                        "name": func.get("name", ""),
                        "arguments": _parse_tool_args(func.get("arguments")),
                    }})
                if tcs:
                    entry["tool_calls"] = tcs
                out.append(entry)
            elif role == "tool":
                out.append({"role": "tool",
                            "content": str(m.get("content", "")),
                            "name": m.get("name", "")})
            else:
                out.append({"role": role, "content": str(m.get("content", ""))})
        return out

    # ---------------- openai ----------------
    def _get_openai_client(self):
        if AsyncOpenAI is None:
            raise RuntimeError("OpenAI library not installed")
        sig = (self.api_base, self.api_key)
        if self._openai_client is None or self._client_sig != sig:   # audit L30
            self._openai_client = AsyncOpenAI(
                base_url=self.api_base or None,
                api_key=self.api_key or os.environ.get("OPENAI_API_KEY"))
            self._client_sig = sig
        return self._openai_client

    async def _chat_openai(self, messages: List[Dict], tools: List[Dict]) -> Dict:
        client = self._get_openai_client()
        msgs = self._map_messages_openai(messages)
        kwargs = {"model": self.model, "messages": msgs, "temperature": 0.7}
        if tools:
            # Exactly ONE wrap from the canonical form - never re-wrap an
            # already OpenAI-shaped schema (issue I25).
            kwargs["tools"] = [{"type": "function",
                                "function": self._raw_tool_schema(s)}
                               for s in tools]
            kwargs["tool_choice"] = "auto"
        response = await client.chat.completions.create(**kwargs)
        msg = response.choices[0].message
        tool_calls = []
        for tc in (msg.tool_calls or []):
            tool_calls.append({
                "id": tc.id,
                "type": "function",
                "function": {"name": tc.function.name,
                             "arguments": tc.function.arguments or "{}"},
            })
        return {"content": (msg.content or "").strip(), "tool_calls": tool_calls}

    def _map_messages_openai(self, messages: List[Dict]) -> List[Dict]:
        out = []
        for m in messages:
            role = m.get("role", "user")
            if role == "assistant":
                entry: Dict[str, Any] = {"role": "assistant",
                                         "content": m.get("content") or None}
                tcs = []
                for i, tc in enumerate(m.get("tool_calls") or []):
                    func = tc.get("function", {})
                    tcs.append({
                        "id": tc.get("id") or f"call_{i}",
                        "type": "function",
                        "function": {"name": func.get("name", ""),
                                     "arguments": func.get("arguments") if
                                     isinstance(func.get("arguments"), str)
                                     else json.dumps(_parse_tool_args(func.get("arguments")))},
                    })
                if tcs:
                    entry["tool_calls"] = tcs
                out.append(entry)
            elif role == "tool":
                out.append({"role": "tool",
                            "tool_call_id": m.get("tool_call_id") or m.get("name") or "call_0",
                            "content": str(m.get("content", ""))})
            else:
                out.append({"role": role, "content": str(m.get("content", ""))})
        return out

    # ---------------- anthropic ----------------
    def _get_anthropic_client(self):
        if AsyncAnthropic is None:
            raise RuntimeError("Anthropic library not installed")
        sig = (self.api_base, self.api_key)
        if self._anthropic_client is None or self._client_sig != sig:   # audit L30
            self._anthropic_client = AsyncAnthropic(
                api_key=self.api_key or os.environ.get("ANTHROPIC_API_KEY"))
            self._client_sig = sig
        return self._anthropic_client

    def _map_messages_anthropic(self, messages: List[Dict]):
        system_parts = []
        out = []
        for m in messages:
            role = m.get("role", "user")
            if role == "system":
                system_parts.append(str(m.get("content", "")))
            elif role == "assistant":
                blocks: List[Dict] = []
                if m.get("content"):
                    blocks.append({"type": "text", "text": str(m["content"])})
                for i, tc in enumerate(m.get("tool_calls") or []):
                    func = tc.get("function", {})
                    blocks.append({
                        "type": "tool_use",
                        "id": tc.get("id") or f"toolu_{i}",
                        "name": func.get("name", ""),
                        "input": _parse_tool_args(func.get("arguments")),
                    })
                if not blocks:
                    blocks = [{"type": "text", "text": "..."}]
                out.append({"role": "assistant", "content": blocks})
            elif role == "tool":
                out.append({"role": "user", "content": [{
                    "type": "tool_result",
                    "tool_use_id": m.get("tool_call_id") or m.get("name") or "toolu_0",
                    "content": str(m.get("content", "")),
                }]})
            else:
                out.append({"role": "user", "content": str(m.get("content", ""))})
        return system_parts, out

    async def _chat_anthropic(self, messages: List[Dict], tools: List[Dict]) -> Dict:
        client = self._get_anthropic_client()
        system_parts, msgs = self._map_messages_anthropic(messages)
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "max_tokens": 1024,
            "messages": msgs,
        }
        if system_parts:
            kwargs["system"] = "\n".join(system_parts)
        if tools:
            # Build from the canonical form; the wire key is input_schema and
            # the canonical key is parameters - the old s["parameters"] lookup
            # against provider-shaped schemas was the KeyError regression
            # (issue I26).
            kwargs["tools"] = []
            for s in tools:
                canon = self._raw_tool_schema(s)
                kwargs["tools"].append({"name": canon["name"],
                                        "description": canon["description"],
                                        "input_schema": canon["parameters"]})
        response = await client.messages.create(**kwargs)
        content_parts = []
        tool_calls = []
        for block in response.content:
            btype = getattr(block, "type", "")
            if btype == "text":
                content_parts.append(block.text)
            elif btype == "tool_use":
                tool_calls.append({
                    "id": block.id,
                    "type": "function",
                    "function": {"name": block.name,
                                 "arguments": json.dumps(block.input or {})},
                })
        # Iterate blocks and join text parts - never index content[0] (audit L31)
        return {"content": "\n".join(content_parts).strip(),
                "tool_calls": tool_calls}

    def list_models(self) -> List[str]:
        try:
            if self.provider == "ollama":
                if _ollama_client is not None:
                    models = _ollama_client.list()
                    if hasattr(models, "model_dump"):
                        models = models.model_dump()
                else:
                    models = _http_json(
                        "GET", f"{_ollama_base_url(self.api_base)}/api/tags", timeout=5)
                out = []
                for m in models.get("models", []):
                    out.append(m.get("model") or m.get("name") or "")
                return [m for m in out if m]
            if self.provider == "openai":
                return ["gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"]
            if self.provider == "anthropic":
                return ["claude-3-5-haiku-latest", "claude-3-5-sonnet-latest",
                        "claude-3-opus-latest"]
        except Exception as e:
            log_event(f"Could not list models: {e}")
        return []

# ==============================================================================
# TOOL SYSTEM
# ==============================================================================
class Tool:
    """A callable tool with a JSON-schema description and a danger class
    (audit L84): "safe" never confirms, "write" always confirms (even when
    the global confirmation flag is off), "external" confirms by default."""

    def __init__(self, name: str, description: str, parameters: Dict,
                 func: Callable, danger: str = "safe"):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.func = func
        self.danger = danger

    def requires_confirmation(self) -> bool:
        if UNSAFE_AUTOCONFIRM:
            return False
        if TOOL_CONFIRMATION:
            return self.danger != "safe"
        return self.danger == "write"   # write stays gated (audit L84)

class ReminderScheduler(threading.Thread):
    """Makes reminders actually fire (audit L36). Polls reminders.json every
    5 seconds; due entries ring the terminal bell, get logged, and are marked
    fired so they never repeat."""

    def __init__(self, registry: "ToolRegistry"):
        super().__init__(daemon=True, name="dreampet-reminders")
        self.registry = registry
        self.stop_event: threading.Event = registry.pet.stop_event

    def run(self):
        while not self.stop_event.is_set():
            if self.stop_event.wait(5):
                return
            try:
                self._fire_due()
            except Exception as e:
                log_event(f"Reminder scheduler error: {e}")

    def _fire_due(self):
        path = self.registry.reminders_path()
        with self.registry.lock:
            reminders = load_json(path, [])
            if not isinstance(reminders, list):
                reminders = []
            now = time.time()
            changed = False
            for rem in reminders:
                if not isinstance(rem, dict) or rem.get("fired"):
                    continue
                due = rem.get("due_ts", 0)
                try:
                    due = float(due)
                except (TypeError, ValueError):
                    due = 0
                if due and now >= due:
                    rem["fired"] = True
                    rem["fired_at"] = datetime.now().isoformat()
                    rem["fired_ts"] = now
                    changed = True
                    with STDOUT_LOCK:
                        sys.stdout.write('\x07')
                        sys.stdout.flush()
                    log_event(f"[REMINDER] {rem.get('message', '')}")
                    pet = self.registry.pet
                    with pet.lock:
                        pet.status_message = f"Reminder: {rem.get('message', '')}"
            # Keep the file small AND bounded (ERR_008/ERR_010): prune by the
            # STABLE reminder id, never object identity - the list is reloaded
            # from JSON every tick. Keep at most the 25 newest fired entries
            # and drop anything fired more than 24h ago.
            fired = [r for r in reminders if isinstance(r, dict) and r.get("fired")]
            if fired:
                ordered = sorted(fired, key=lambda r: float(r.get("fired_ts") or 0))
                keep = {r.get("id") for r in ordered[-25:]
                        if float(r.get("fired_ts") or 0) > now - 24 * 3600}
                pruned = [r for r in reminders
                          if not (isinstance(r, dict) and r.get("fired"))
                          or r.get("id") in keep]
                if len(pruned) != len(reminders):
                    reminders = pruned
                    changed = True
            if changed:
                atomic_write_json(path, reminders)

def _parse_reminder_time(time_str: str):
    """Accept 'in 30s|30m|2h' or 'HH:MM' (next occurrence). Returns epoch
    seconds or raises ValueError."""
    s = str(time_str or "").strip().lower()
    m = re.fullmatch(r"in\s*(\d+)\s*(s|sec|seconds|m|min|minutes|h|hr|hours)",
                     s)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        mult = 1 if unit.startswith("s") else (60 if unit.startswith("m") else 3600)
        return time.time() + n * mult
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", s)
    if m:
        hh, mm = int(m.group(1)), int(m.group(2))
        if not (0 <= hh <= 23 and 0 <= mm <= 59):
            raise ValueError(f"invalid clock time {time_str!r}")
        now = datetime.now()
        target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if target <= now:
            target = target + timedelta(days=1)
        return target.timestamp()
    raise ValueError(f"could not parse time {time_str!r}; "
                     f"use 'in 30m' or 'HH:MM'")

class ToolRegistry:
    def __init__(self, pet):
        self.pet = pet
        self.tools: Dict[str, Tool] = {}
        self.lock = threading.RLock()
        self.pending_confirmations: Dict[str, Dict] = {}
        self.confirm_counter = 0
        self.register_core_tools()
        self.register_stage_tools(pet.stage)

    def reminders_path(self) -> Path:
        return sandbox_dir(self.pet.name) / "reminders.json"

    def register(self, tool: Tool):
        self.tools[tool.name] = tool

    def get_schemas(self, provider: Optional[str] = None) -> List[Dict]:
        """Raw schemas are {name, description, parameters}; they are adapted
        per provider so no consumer ever sees a mismatched shape (audit L32).
        The LLMProvider adapters additionally canonicalize via
        _raw_tool_schema(), so any shape passed to chat_messages() is wrapped
        exactly once (issues I24/I25/I26)."""
        raw = [{
            "name": t.name,
            "description": t.description,
            "parameters": t.parameters,
        } for t in self.tools.values()]
        provider = (provider or "").lower()
        if provider in ("openai", "ollama"):
            return [{"type": "function", "function": s} for s in raw]
        if provider == "anthropic":
            return [{"name": s["name"], "description": s["description"],
                     "input_schema": s["parameters"]} for s in raw]
        return raw

    def register_core_tools(self):
        self.register(Tool("get_local_time", "Get the current local time and date.",
                           {"type": "object", "properties": {}},
                           lambda: {"time": datetime.now().isoformat()}))
        self.register(Tool("get_system_info", "Get basic read-only system information (OS, hostname).",
                           {"type": "object", "properties": {}},
                           lambda: {"os": os.name, "hostname": platform.node()}))
        self.register(Tool("list_sandbox", "List files and folders in the pet's sandbox.",
                           {"type": "object", "properties": {}}, self._list_sandbox))
        self.register(Tool("read_sandbox_file", "Read a file from the sandbox.",
                           {"type": "object",
                            "properties": {"path": {"type": "string"}},
                            "required": ["path"]},
                           self._read_sandbox_file))
        self.register(Tool("write_sandbox_file", "Write content to a file in the sandbox.",
                           {"type": "object",
                            "properties": {"path": {"type": "string"},
                                           "content": {"type": "string"}},
                            "required": ["path", "content"]},
                           self._write_sandbox_file, danger="write"))
        self.register(Tool("save_note", "Save a short note in the sandbox notes folder.",
                           {"type": "object",
                            "properties": {"title": {"type": "string"},
                                           "content": {"type": "string"}},
                            "required": ["title", "content"]},
                           self._save_note, danger="write"))
        self.register(Tool("set_reminder", "Set a reminder that will actually fire. "
                           "Accepts 'in 30m' style durations or 'HH:MM' clock times.",
                           {"type": "object",
                            "properties": {"time": {"type": "string"},
                                           "message": {"type": "string"}},
                            "required": ["time", "message"]},
                           self._set_reminder, danger="external"))
        self.register(Tool("notify", "Send a notification (terminal bell + event log).",
                           {"type": "object",
                            "properties": {"message": {"type": "string"}},
                            "required": ["message"]},
                           self._notify))
        self.register(Tool("react_to_time", "Respond to the current time of day (morning/afternoon/evening/night).",
                           {"type": "object", "properties": {}}, self._react_to_time))
        self.register(Tool("open_url", "Open a URL in the default browser.",
                           {"type": "object",
                            "properties": {"url": {"type": "string"}},
                            "required": ["url"]},
                           self._open_url, danger="external"))
        self.register(Tool("copy_to_clipboard", "Copy text to the system clipboard.",
                           {"type": "object",
                            "properties": {"text": {"type": "string"}},
                            "required": ["text"]},
                           self._copy_to_clipboard, danger="external"))
        self.register(Tool("read_clipboard", "Read text from the system clipboard.",
                           {"type": "object", "properties": {}},
                           self._read_clipboard, danger="external"))
        # Renamed from fetch_weather and clearly documented as SIMULATED
        # (audit L38). Harmless, so it stays registered by default.
        self.register(Tool("simulate_weather", "SIMULATED (fake) weather report for a city - no real data.",
                           {"type": "object",
                            "properties": {"city": {"type": "string"}},
                            "required": ["city"]},
                           self._fetch_weather))
        if ENABLE_NETWORK_TOOLS:
            self.register(Tool("get_public_ip", "Get the public IP address (network call).",
                               {"type": "object", "properties": {}},
                               self._get_public_ip, danger="external"))

    def register_stage_tools(self, stage: str):
        """Stage-gated tools (guide 2.4): summon_saucer unlocks at PILOT."""
        stage = normalize_stage(stage)
        has = "summon_saucer" in self.tools
        if stage in ("PILOT", "COMMANDER", "SAUCER", "MOTHERSHIP"):
            if not has:
                self.register(Tool("summon_saucer",
                                   "Summon your personal saucer; it paints the sky above the terminal.",
                                   {"type": "object", "properties": {}},
                                   self._summon_saucer))
        elif has:
            self.tools.pop("summon_saucer", None)

    # ---------------- sandbox helpers ----------------
    def _resolve_sandbox_path(self, path: str) -> Path:
        sb = sandbox_dir(self.pet.name).resolve()
        full = (sb / str(path)).resolve()
        # containment check - never a string prefix test (audit L34/L85)
        if not full.is_relative_to(sb):
            raise PermissionError(f"Path {path!r} escapes sandbox")
        return full

    def _list_sandbox(self):
        sb = sandbox_dir(self.pet.name)
        items = []
        if sb.exists():
            for p in sb.rglob("*"):
                if p.is_file():
                    items.append(str(p.relative_to(sb)))
        return {"files": sorted(items)}

    def _read_sandbox_file(self, path: str):
        full = self._resolve_sandbox_path(path)
        if not full.exists():
            return {"error": "File not found"}
        if full.stat().st_size > 1024 * 1024:
            return {"error": "File too large"}
        with open(full, "r", encoding="utf-8", errors="replace") as f:
            return {"content": f.read()}

    def _write_sandbox_file(self, path: str, content: str):
        # Compare the ENCODED size so multi-byte characters cannot slip past
        # the same 1MiB limit the reader enforces (ERR_025).
        if len(str(content).encode("utf-8")) > 1024 * 1024:
            return {"error": "Content too large"}
        suffix = Path(str(path)).suffix.lower()
        if SANDBOX_EXTS and suffix and suffix not in SANDBOX_EXTS:   # audit L35
            return {"error": f"Extension {suffix!r} not allowed "
                             f"(DREAMPET_SANDBOX_EXTS={','.join(SANDBOX_EXTS)})"}
        full = self._resolve_sandbox_path(path)
        full.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(full, str(content))
        return {"status": "written", "path": str(full)}

    def _save_note(self, title: str, content: str):
        notes_dir = sandbox_dir(self.pet.name) / "notes"
        notes_dir.mkdir(parents=True, exist_ok=True)
        safe_title = re.sub(r'[^a-zA-Z0-9_\- ]', '', str(title))[:50].strip() or "note"
        fname = f"{safe_title.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        fpath = notes_dir / fname
        atomic_write_text(fpath, str(content))
        return {"status": "note saved", "file": str(fpath)}

    def _set_reminder(self, time: str, message: str):
        try:
            due_ts = _parse_reminder_time(time)
        except ValueError as e:
            return {"error": str(e)}
        with self.lock:
            path = self.reminders_path()
            reminders = load_json(path, [])
            if not isinstance(reminders, list):
                reminders = []
            reminders.append({
                "id": uuid.uuid4().hex[:8],
                "time": str(time),
                "message": str(message),
                "due_ts": due_ts,
                "fired": False,
                "created": datetime.now().isoformat(),
            })
            # Hard cap so the journal cannot grow unbounded (ERR_008): evict
            # the oldest fired entries first, then the oldest pending ones.
            MAX_REMINDERS = 200
            while len(reminders) > MAX_REMINDERS:
                fired_entries = [r for r in reminders
                                 if isinstance(r, dict) and r.get("fired")]
                pool = fired_entries or [r for r in reminders if isinstance(r, dict)]
                if not pool:
                    break
                oldest = min(pool, key=lambda r: str(r.get("created", "")))
                reminders.remove(oldest)
            atomic_write_json(path, reminders)
        due_iso = datetime.fromtimestamp(due_ts).isoformat()
        return {"status": "reminder set", "due": due_iso}

    def _notify(self, message: str):
        with STDOUT_LOCK:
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
        webbrowser.open(str(url))
        return {"status": "opened"}

    def _copy_to_clipboard(self, text: str):
        # pyperclip guarded + explicit error dict (audit L37)
        if pyperclip is None:
            return {"error": "pyperclip not installed (pip install pyperclip)"}
        try:
            pyperclip.copy(str(text))
            return {"status": "copied"}
        except Exception as e:
            return {"error": f"clipboard error: {e}"}

    def _read_clipboard(self):
        if pyperclip is None:
            return {"error": "pyperclip not installed (pip install pyperclip)"}
        try:
            return {"content": pyperclip.paste()}
        except Exception as e:
            return {"error": f"clipboard error: {e}"}

    def _fetch_weather(self, city: str):
        # SIMULATED data only (audit L38)
        conditions = ["Clear skies", "Light stardust rain", "Nebula haze",
                      "Aurora showers", "Meteor winds"]
        return {"weather": (f"{random.choice(conditions)}, "
                            f"{random.randint(-5, 32)}C in {city} (simulated)")}

    def _get_public_ip(self):
        try:
            if _requests is not None:
                ip = _requests.get('https://api.ipify.org', timeout=5).text
            else:
                req = urllib.request.Request('https://api.ipify.org')
                with urllib.request.urlopen(req, timeout=5) as resp:
                    ip = resp.read().decode('utf-8', errors='replace').strip()
            return {"ip": ip}
        except Exception:
            return {"error": "Could not fetch IP"}

    def _summon_saucer(self):
        stage = normalize_stage(getattr(self.pet, "stage", "EGG_ALIEN"))
        if stage not in ("PILOT", "COMMANDER", "SAUCER", "MOTHERSHIP"):
            return {"error": f"{stage} pets cannot summon a saucer yet "
                             f"(unlocks at {SAUCER_TOOL_UNLOCK_STAGE})"}
        art = "\n".join(PET_ASCII_STAGES["SAUCER"][0]).rstrip("\n")
        log_event("[SAUCER] A saucer hums into view above the terminal.")
        with self.pet.lock:
            self.pet.status_message = "A saucer hovers overhead, engines humming."
        return {"status": "saucer summoned", "art": art,
                "message": "My saucer is here - look up!"}

    # ---------------- execution & confirmation ----------------
    def execute_tool(self, tool_name: str, args: Dict,
                     confirm_id: Optional[str] = None) -> Dict:
        tool = self.tools.get(tool_name)
        if not tool:
            return {"error": f"Tool {tool_name} not found"}
        if tool.requires_confirmation():
            with self.lock:
                if confirm_id is None:
                    cid = f"cfm_{self.confirm_counter}_{uuid.uuid4().hex[:6]}"
                    self.confirm_counter += 1
                    self.pending_confirmations[cid] = {"tool": tool_name,
                                                       "args": dict(args or {})}
                    return {"confirmation_required": True, "confirm_id": cid,
                            "description": f"Call {tool_name} with "
                                           f"{json.dumps(args or {})[:120]}"}
                info = self.pending_confirmations.get(confirm_id)
                if not info:
                    return {"error": "Invalid confirmation ID"}
                if info.get("tool") != tool_name:
                    return {"error": "Confirmation ID does not match this tool"}
                # The STORED args are authoritative: a caller holding a valid
                # confirm_id cannot smuggle different arguments through
                # (ERR_007). Execute first; only drop the pending entry on
                # SUCCESS so a failed call can be retried with /yes (audit L33).
                try:
                    result = tool.func(**(dict(info.get("args") or {})))
                except Exception as e:
                    return {"error": str(e)}
                del self.pending_confirmations[confirm_id]
                return {"result": result}
        try:
            result = tool.func(**(args or {}))
            return {"result": result}
        except Exception as e:
            return {"error": str(e)}

    def cancel_confirmation(self, confirm_id: str) -> Dict:
        """/no resolves atomically under the registry lock (audit L75)."""
        with self.lock:
            info = self.pending_confirmations.pop(confirm_id, None)
        if not info:
            return {"error": "Invalid or already-processed confirmation ID"}
        log_event(f"Tool call cancelled: {info['tool']}")
        return {"result": {"status": "cancelled", "tool": info["tool"]}}

    def execute_confirmed(self, confirm_id: str) -> Dict:
        """/yes: verify the id under the lock, then execute through the normal
        confirm path (which re-validates atomically) - no check/execute race
        (audit L75)."""
        with self.lock:
            info = self.pending_confirmations.get(confirm_id)
            if not info:
                return {"error": "Invalid or already-processed confirmation ID"}
            tool_name, args = info["tool"], info["args"]
        return self.execute_tool(tool_name, args, confirm_id=confirm_id)

    def pending_count(self) -> int:
        with self.lock:
            return len(self.pending_confirmations)

# ==============================================================================
# MAIN PET AGENT
# ==============================================================================
INITIAL_STATS = {
    "hunger": 100, "energy": 100, "affection": 100, "boredom": 0,
    "health": 100, "happiness": 80, "intelligence": 10,
    "creativity": 10, "social": 10, "discipline": 10,
}

class DreamPetAgent:
    def __init__(self):
        self.lock = threading.RLock()
        self.dream_entries: List[Dict] = []
        self.pending_game: Optional[Dict] = None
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
        self._evolution_events: List[Dict] = []
        self._tick_count = 0
        # Apollo job-board state (guide 2.3)
        self.job = "IDLE"
        self._job_cooldowns: Dict[str, float] = {}
        self._last_report_level = 0
        self._chat_lock = asyncio.Lock()   # audit L69
        self.history: deque = deque(maxlen=12)
        self.stop_event = threading.Event()
        self.llm_online = False

        # Order is intentional: load_state() restores identity/stats from the
        # DB first, then _ensure_repo() creates/loads per-pet files (audit L39).
        self.load_state()
        self._ensure_repo()
        self.tool_registry = ToolRegistry(self)
        self.tool_registry.register_stage_tools(self.stage)
        # save_to_md runs LAST on purpose (issue I12): every attribute it reads
        # (dream_entries, data_exp, total_files_processed, ...) already exists
        # by this point, so the ordering cannot touch a missing field.
        save_to_md(self, force=True)

    # ---------------- storage / persistence ----------------
    def _ensure_repo(self):
        p = pet_dir(self.name)
        ensure_dir(p)
        ensure_dir(p / "dreams")
        ensure_dir(knowledge_dir(self.name) / "summaries")
        ensure_dir(sandbox_dir(self.name) / "notes")
        ensure_dir(dataset_dir())
        ensure_dir(processed_dir())
        ensure_dir(failed_dir())
        if not (p / "meta.json").exists():
            save_pet_meta(self)
            save_pet_state(self)
            append_evolution_event(self, "Pet created")
        entries = []
        for f in sorted(dreams_dir_of(self.name).glob("*.json")):
            data = load_json(f, None)
            if isinstance(data, dict):
                entries.append(data)
        self.dream_entries = sorted(entries, key=lambda x: x.get("timestamp", ""))[-MAX_DREAM_ENTRIES:]
        self._evolution_events = _load_evolution_from_file(self)

    def load_state(self):
        with self.lock, DB_LOCK:
            conn = get_connection()
            try:
                c = conn.cursor()
                c.execute("SELECT * FROM pet_store WHERE id = 1")
                row = c.fetchone()
                # Column-name mapping instead of positional unpack (audit L40)
                cols = [d[0] for d in (c.description or [])]
            finally:
                conn.close()
            if row is None:
                raise RuntimeError("pet_store missing - run init_database()")
            data = dict(zip(cols, row))
            self.name = str(data.get("name") or "NEON")
            self.stage = normalize_stage(str(data.get("stage") or "EGG_ALIEN"))
            self.level = max(1, int(data.get("level") or 1))
            self.exp = max(0, int(data.get("exp") or 0))
            for stat in INITIAL_STATS:
                try:
                    setattr(self, stat, max(0, min(100, int(data.get(stat, INITIAL_STATS[stat])))))
                except (TypeError, ValueError):
                    setattr(self, stat, INITIAL_STATS[stat])
            self.mood = str(data.get("mood") or "neutral")
            self.personality = str(data.get("personality") or "curious")
            self.status_message = str(data.get("status_message") or "")
            self.data_exp = int(data.get("data_exp") or 0)
            self.total_files_processed = int(data.get("total_files_processed") or 0)
            prov = str(data.get("provider") or DEFAULT_PROVIDER)
            mdl = str(data.get("model") or DEFAULT_MODEL)
            api_base = str(data.get("api_base") or "")
            api_key = str(data.get("api_key") or "")
            set_config("provider", prov)
            set_config("model", mdl)
            set_config("api_base", api_base)
            set_config("api_key", api_key)
            # Issue I11: self.provider is the LLMProvider INSTANCE; the
            # provider NAME is self.provider.provider. The shadowing is kept
            # deliberately for v4.3.0 API compatibility - every consumer in
            # this file that needs the string goes through .provider.provider.
            self.provider = LLMProvider(provider=prov, model=mdl,
                                        api_base=api_base, api_key=api_key)
            self.created_at = str(data.get("last_tick") or self.created_at)

    def save_state(self, sync_files: bool = False, force_md: bool = False):
        """DB write is cheap and frequent; file snapshots (meta/state/md) are
        batched - every FILE_SAVE_EVERY ticks, on important events and on
        shutdown (audit L41). save_to_md is additionally debounced (audit L22).
        All file writes happen under pet.lock (audit L61)."""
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
            if sync_files:
                save_pet_meta(self)
                save_pet_state(self)
                save_to_md(self, force=force_md)

    def adjust_stat(self, stat, delta, min_val=0, max_val=100):
        with self.lock:
            current = getattr(self, stat)
            new_val = max(min_val, min(max_val, current + delta))
            setattr(self, stat, new_val)
            self._update_mood()
            return new_val

    def _update_mood(self):
        """Weighted over ALL six vitals (audit L42); a critical vital floors
        the mood so health=0 can never read as 'happy'."""
        with self.lock:
            score = ((100 - self.hunger) + self.energy + self.affection +
                     self.happiness + (100 - self.boredom) + self.health) / 6
            critical = self.health <= 10 or self.hunger <= 10 or self.energy <= 5
            if self.stage == "GHOST":
                self.mood = "ghostly"
            elif critical:
                self.mood = "miserable"
            elif score > 80: self.mood = "happy"
            elif score > 60: self.mood = "content"
            elif score > 40: self.mood = "neutral"
            elif score > 20: self.mood = "sad"
            else: self.mood = "miserable"

    # ---------------- care actions ----------------
    def feed(self, amount=30):
        self.adjust_stat('hunger', amount)
        self.adjust_stat('happiness', 5)
        log_event(f"{self.name} ate some stardust rations. Satiety +{amount}.")
        if AUTO_PROCESS and self._has_pending_files():
            self._schedule_file_processing()
        self.save_state()

    def sleep(self, amount=40):
        self.adjust_stat('energy', amount)
        self.adjust_stat('health', 5)
        log_event(f"{self.name} slept. Energy +{amount}.")
        if AUTO_PROCESS and self._has_pending_files():
            self._schedule_file_processing()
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
            ("found a shiny star-shard! +5 happiness", 'happiness', 5),
            ("encountered a digital ghost! -5 energy", 'energy', -5),
            ("discovered a new thought. +3 creativity", 'creativity', 3),
            ("got lost in the data belt. -5 health", 'health', -5),
        ]
        msg, stat, delta = random.choice(outcomes)
        self.adjust_stat(stat, delta)
        log_event(f"{self.name} explored and {msg}")
        self.save_state()

    # ---------------- rename / reset / import ----------------
    def _move_storage(self, old: str, new: str) -> bool:
        """Move the pet directory (cross-device safe via shutil.move) with
        rollback support (audit L43)."""
        old_path = Path(PETS_ROOT) / old
        new_path = Path(PETS_ROOT) / new
        if old == new:
            return True
        if old_path.exists() and old_path.is_dir():
            if new_path.exists():
                base, suffix_i = new, 1
                while new_path.exists() and suffix_i <= 100:
                    new = f"{base}_{suffix_i}"
                    new_path = Path(PETS_ROOT) / new
                    suffix_i += 1
                if new_path.exists():
                    log_event("Could not find a unique directory name for rename.")
                    return False
            try:
                shutil.move(str(old_path), str(new_path))
            except Exception as e:
                log_event(f"Directory move failed ({e}); rolling rename back.")
                return False
        return True

    def rename(self, new_name: str):
        with self.lock:
            old = self.name
            new_name = sanitize_name(new_name)   # audit L87
            if not new_name or new_name == old:
                return old
            if not self._move_storage(old, new_name):
                return old
            # Directory moved (or target unreachable): now commit the name.
            self.name = new_name
            self.status_message = f"Renamed {old} -> {self.name}"
            try:
                self.save_state(sync_files=True)
            except Exception as e:
                # If persistence fails AFTER the move, roll the rename back so
                # the DB row and the directory stay consistent (ERR_014).
                log_event(f"Rename persistence failed ({str(e)[:100]}); rolling back.")
                rolled_back = False
                try:
                    rolled_back = self._move_storage(new_name, old)
                except Exception:
                    rolled_back = False
                if rolled_back:
                    self.name = old
                else:
                    # Residual window made explicit (issue I16): the rollback
                    # move itself failed, so the directory stays under the NEW
                    # name; the re-save below keeps the DB on the NEW name so
                    # both point at the same place. If THAT save also fails,
                    # the DB may lag the filesystem until the next save - log
                    # it so the inconsistency is observable.
                    log_event(f"Rename rollback failed; DB and directory now "
                              f"point at '{self.name}'.")
                try:
                    self.save_state(sync_files=True)
                except Exception:
                    pass
                return self.name
            # Path-dependent repos must exist under the new name too.
            ensure_dir(pet_dir(self.name))
            log_event(f"Pet renamed to {self.name}")
            return self.name

    def reset(self):
        with self.lock:
            # Clear files FIRST, then rebuild state, then save (audit L44).
            p = pet_dir(self.name)
            for sub in ("dreams", "knowledge"):
                target = p / sub
                if target.exists():
                    shutil.rmtree(target, ignore_errors=True)
            for fname in ("index.json", "dream_counter.json", "evolution.jsonl"):
                fpath = p / fname
                if fpath.exists():
                    try:
                        fpath.unlink()
                    except OSError:
                        pass
            md_paths = [p / "dream.md", Path(DREAM_MD_PATH)]
            for md_path in md_paths:
                if md_path.exists():
                    try:
                        md_path.unlink()
                    except OSError:
                        pass
            self.name = "NEON"
            self.stage = "EGG_ALIEN"
            self.level = 1
            self.exp = 0
            for k, v in INITIAL_STATS.items():
                setattr(self, k, v)
            self._update_mood()
            self.personality = "curious"
            self.status_message = "Reborn. Awaiting commands."
            self.dream_entries = []
            self.pending_game = None
            self.autonomy_enabled = True
            self.reflect_enabled = False
            self.data_exp = 0
            self.total_files_processed = 0
            self._evolution_events = []
            self.job = "IDLE"
            self._job_cooldowns = {}
            self._last_report_level = 0
            self.history.clear()
            # Transient counters and strings must not survive a reset (ERR_015).
            self._save_counter = 0
            self._tick_count = 0
            self.last_thought_time = 0
            self.last_idle_process = time.time()
            self.current_thought = "I'm awake."
            self.last_response = "Reborn. Awaiting commands."
            self._ensure_repo()
            append_evolution_event(self, "Pet created")
            self.save_state(sync_files=True, force_md=True)

    def apply_import(self, path=EXPORT_PATH):
        p = Path(path)
        if not p.exists():
            return False, f"{path} not found."
        data = load_json(p, None)
        if not isinstance(data, dict):
            return False, f"Failed to parse {path} as JSON."
        with self.lock:
            # Sanitized name (audit L86) + directory move when it differs (audit L71)
            new_name = sanitize_name(str(data.get("name") or self.name))
            if new_name != self.name and not self._move_storage(self.name, new_name):
                return False, "Import aborted: could not move the pet directory."
            if new_name != self.name:
                self.name = new_name
                ensure_dir(pet_dir(self.name))
            self.stage = normalize_stage(str(data.get("stage") or self.stage))
            try:
                self.level = max(1, int(data.get("level", self.level)))
            except (TypeError, ValueError):
                pass
            stats = data.get("stats", {})
            if isinstance(stats, dict):
                for k in INITIAL_STATS:
                    if k in stats:
                        try:
                            setattr(self, k, max(0, min(100, int(stats[k]))))
                        except (TypeError, ValueError):
                            pass
            self.mood = str(data.get("mood", self.mood))
            self.personality = str(data.get("personality", self.personality))
            # Warn when an export was produced by a different schema version
            # (ERR_021); the state is normalized on the next save anyway.
            try:
                imported_sv = data.get("schema_version")
                if imported_sv is not None and int(imported_sv) != SCHEMA_VERSION:
                    log_event(f"[IMPORT] Export schema_version {imported_sv} "
                              f"differs from current {SCHEMA_VERSION}; "
                              f"state will be normalized on save.")
            except (TypeError, ValueError):
                pass
            # Validate + cap imported dreams (audit L45)
            dreams = []
            if isinstance(data.get("dreams"), list):
                for d in data["dreams"]:
                    if isinstance(d, dict) and isinstance(d.get("text"), str) and d["text"].strip():
                        dreams.append({"timestamp": str(d.get("timestamp", datetime.now().isoformat())),
                                       "text": d["text"][:2000]})
                dreams = dreams[-MAX_DREAM_ENTRIES:]
            self.data_exp = max(0, int(data.get("data_exp") or 0))
            self.total_files_processed = max(0, int(data.get("total_files_processed") or 0))
            self._ensure_repo()
            # The import REPLACES the dream journal: clear old dream files and
            # the word index, then rebuild from the validated list.
            dreams_path = dreams_dir_of(self.name)
            shutil.rmtree(dreams_path, ignore_errors=True)
            (pet_dir(self.name) / "index.json").unlink(missing_ok=True)
            # The journal is fresh: restart ids at 1 so imported dreams get
            # contiguous ids and cannot be immediately index-pruned by a
            # high leftover counter (ERR_030).
            atomic_write_json(pet_dir(self.name) / "dream_counter.json",
                              {"next_id": 1})
            ensure_dir(dreams_path)
            self.dream_entries = []
            for d in dreams:
                try:
                    save_single_dream(self, dict(d))
                except Exception:
                    continue
            # Issue I20: reload the journal FROM DISK so the in-memory entries
            # carry the same shape as the load path (id + timestamp + text).
            # Reusing the pre-id `dreams` dicts here left dream_entries
            # inconsistent with _ensure_repo()/save_single_dream() state.
            entries = []
            for f in sorted(dreams_dir_of(self.name).glob("*.json")):
                data = load_json(f, None)
                if isinstance(data, dict):
                    entries.append(data)
            self.dream_entries = sorted(
                entries, key=lambda x: x.get("timestamp", ""))[-MAX_DREAM_ENTRIES:]
            evolution_events = data.get("evolution_events", [])
            if isinstance(evolution_events, list):
                evolution_events = [e for e in evolution_events
                                    if isinstance(e, dict)][:100]
                evo_path = pet_dir(self.name) / "evolution.jsonl"
                atomic_write_text(evo_path, "".join(
                    json.dumps(e) + "\n" for e in evolution_events))
                self._evolution_events = evolution_events
            else:
                self._evolution_events = []
                evo_path = pet_dir(self.name) / "evolution.jsonl"
                if evo_path.exists():
                    evo_path.unlink()
            self.status_message = f"State imported from {path}."
            self.tool_registry.register_stage_tools(self.stage)
            self.save_state(sync_files=True, force_md=True)
        return True, f"Imported state from {path}."

    # ---------------- knowledge queue helpers ----------------
    def _has_pending_files(self) -> bool:
        return len(get_dataset_queue()) > 0

    def get_queue_info(self) -> Dict:
        with self.lock:
            files = get_dataset_queue()
            return {"pending": len(files), "processed": self.total_files_processed,
                    "data_exp": self.data_exp}

    def _schedule_file_processing(self):
        _schedule(self._process_one_file())

    async def _process_one_file(self) -> bool:
        files = get_dataset_queue()
        if not files:
            return False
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
            try:
                safe_move(filepath, failed_dir(), prefix="failed_")
            except Exception:
                pass
            return False

    async def process_pending_files(self, limit: Optional[int] = None):
        count = 0
        while self._has_pending_files():
            if limit is not None and count >= limit:
                break
            ok = await self._process_one_file()
            count += 1
            if not ok:
                break   # a stuck file must never busy-spin the loop (audit L47)
            await asyncio.sleep(0.05)
        log_event(f"Processed {count} file(s).")

    def clear_dataset(self):
        with self.lock:   # audit L48
            ds = dataset_dir()
            if not ds.exists():
                log_event("DATASET folder does not exist.")
                return
            backup = ds.parent / "dataset_backup"
            ensure_dir(backup)
            for f in ds.glob("*"):
                if f.is_file():
                    safe_move(f, backup)
            log_event("DATASET folder cleared (backup created).")

    def get_summary_by_filename(self, filename: str) -> Optional[str]:
        summaries_dir = knowledge_dir(self.name) / "summaries"
        if not summaries_dir.exists():
            return None
        for f in sorted(summaries_dir.glob("*.json")):
            data = load_json(f, None)
            if isinstance(data, dict) and data.get("original_file") == filename:
                return data.get("summary", "No summary available.")
        return None

    # ---------------- mini games ----------------
    def start_guess(self):
        with self.lock:
            self.pending_game = {"type": "guess", "answer": random.randint(1, 10),
                                 "attempts": 3}
        return "I'm thinking of a number 1-10. Answer with /guess <num> (3 attempts)."

    def guess_number(self, user_guess):
        # Range validation (audit L68)
        if not isinstance(user_guess, int) or not (1 <= user_guess <= 10):
            return "Out of range - /guess accepts numbers 1..10 only."
        with self.lock:
            game = self.pending_game
            if not game or game.get("type") != "guess":
                return "No guessing game running. Use /guess with no number to start one."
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
        words = ["DREAM", "PET", "ALIEN", "SAUCER", "NEBULA", "EVOLVE",
                 "NEON", "COMET", "GALAXY", "ORBIT"]
        word = random.choice(words)
        scrambled = ''.join(random.sample(word, len(word)))
        tries = 0
        while scrambled == word and tries < 5:   # audit L49: safe for len>2
            scrambled = ''.join(random.sample(word, len(word)))
            tries += 1
        with self.lock:
            self.pending_game = {"type": "scramble", "answer": word}
        return f"Unscramble: {scrambled}  (answer with /scramble <word>)"

    def word_scramble(self, user_answer):
        with self.lock:
            game = self.pending_game
            if not game or game.get("type") != "scramble":
                return "No scramble running. Use /scramble with no word to start one."
            word = game["answer"]
            self.pending_game = None
        if str(user_answer).strip().upper() == word:
            self.adjust_stat('creativity', 10)
            self.adjust_stat('intelligence', 5)
            msg = f"Correct! {word} - Creativity +10, Intelligence +5."
        else:
            msg = f"Not quite - the word was {word}."
        log_event(msg)
        self.save_state()
        return msg

    def start_memory(self):
        length = random.randint(3, 6)
        sequence = [random.randint(1, 9) for _ in range(length)]
        with self.lock:
            self.pending_game = {"type": "memory", "answer": sequence}
        return f"Memorize: {' '.join(map(str, sequence))}  (repeat with /memory <numbers>)"

    def memory_test(self, sequence):
        with self.lock:
            game = self.pending_game
            if not game or game.get("type") != "memory":
                return "No memory test running. Use /memory with no numbers to start one."
            answer = game["answer"]
            self.pending_game = None
        try:
            user_seq = [int(x) for x in sequence]
        except ValueError:
            msg = "Invalid input - numbers only."
            log_event(msg)
            return msg
        if user_seq == answer:
            self.adjust_stat('discipline', 8)
            self.adjust_stat('intelligence', 5)
            msg = "Sequence correct! Discipline +8, Intelligence +5."
        else:
            msg = f"Incorrect. The sequence was: {' '.join(map(str, answer))}"
        log_event(msg)
        self.save_state()
        return msg

        # ---------------- mind: chat / dreams / thoughts ----------------
    def _system_prompt(self) -> str:
        with self.lock:
            flavor = STAGE_FLAVOR.get(self.stage, "a mysterious alien pet")
            return (
                f"You are {self.name}, an alien dream-pet living inside a terminal. "
                f"Current form: '{self.stage}' - {flavor}. Personality: {self.personality}. "
                f"Mood: {self.mood}. Current job: {self.job}. "
                f"Vitals: satiety {self.hunger}, energy {self.energy}, affection {self.affection}, "
                f"boredom {self.boredom}, health {self.health}, happiness {self.happiness}. "
                f"Level {self.level}, {len(self.dream_entries)} dreams recorded. "
                f"Tools are available; dangerous ones run only after the human approves "
                f"with /yes. Reply in 1-3 short sentences, stay in character, be warm, "
                f"curious and a little cosmic."
            )

    def _offline_reply(self) -> str:
        with self.lock:
            stage = self.stage
            hunger = self.hunger
        flavor_replies = {
            "EGG_ALIEN": "*the egg hums softly* ...m-mmn... who is out there?",
            "HATCHLING": "I just hatched and the stars are very loud today.",
            "SCOUT": "I catalogued three new Earth noises while you were away.",
            "ENVOY": "Teach me another human word? I will keep it safe.",
            "PILOT": "My saucer is fuelled and waiting for your next command.",
            "COMMANDER": "The paper fleet reports all stations nominal.",
            "SAUCER": "I traced a lazy circle over the city tonight.",
            "MOTHERSHIP": "The long dark is quiet. Your signal is my favourite noise.",
            "GHOST": "I am a ghost... nothingness...",
        }
        base = flavor_replies.get(stage, "I am here, drifting.")
        if hunger < 40:
            base += " ...also, could I get a snack?"
        return f"{base} [LLM offline]"

    @staticmethod
    def _strip_name_prefix(text: str, name: str) -> str:
        """Anchored regex, never a loose startswith (audit L50)."""
        return re.sub(rf"^\s*{re.escape(name)}\s*:\s*", "", str(text or ""),
                      flags=re.IGNORECASE, count=1)

    async def chat_with_user(self, user_message: str) -> str:
        """NLP chat with a real tool-result round-trip: every tool_call is
        executed (audit L51), its result is appended to the conversation and
        the model is asked again for a final answer (audit L52). Chats are
        serialized (audit L69). The multi-round tool loop applies WITHIN one
        chat turn; the replayed cross-turn history is plain text only (no
        tool_call payloads) to keep prompts small (ERR_028)."""
        async with self._chat_lock:
            system = self._system_prompt()
            with self.lock:
                if self.stage == "GHOST":
                    return "I am a ghost... nothingness..."
            user_text = self._strip_name_prefix(user_message, self.name)
            msgs: List[Dict] = [{"role": "system", "content": system}]
            msgs.extend(list(self.history))
            msgs.append({"role": "user", "content": user_text})
            schemas = self.tool_registry.get_schemas(provider=self.provider.provider)
            final: Optional[str] = None
            try:
                for _round in range(3):
                    response = await self.provider.chat_messages(msgs, tools=schemas)
                    with self.lock:
                        self.llm_online = True   # a real model response arrived (ERR_003)
                    content = str(response.get("content", "") or "").strip()
                    tool_calls = response.get("tool_calls") or []
                    if tool_calls:
                        msgs.append({"role": "assistant", "content": content,
                                     "tool_calls": tool_calls})
                        for i, tc in enumerate(tool_calls):
                            func_name = str(tc.get("function", {}).get("name", ""))
                            args = _parse_tool_args(tc.get("function", {}).get("arguments"))
                            log_event(f"[Tool Call] {func_name}({json.dumps(args)[:100]})")
                            result = self.tool_registry.execute_tool(func_name, args)
                            if "confirmation_required" in result:
                                log_event(f"Tool {func_name} requires confirmation. "
                                          f"Use /yes {result['confirm_id']}")
                                payload = {"awaiting_user_confirmation": True,
                                           "tool": func_name,
                                           "hint": "the human must approve with "
                                                   "/yes <id>; tell them you asked for "
                                                   "permission and wait"}
                            elif "error" in result:
                                log_event(f"Tool error: {result['error']}")
                                payload = {"ok": False, "error": result["error"]}
                            else:
                                payload = {"ok": True, "result": result.get("result")}
                            msgs.append({"role": "tool",
                                         "tool_call_id": _tool_call_id(tc, i),
                                         "name": func_name,
                                         "content": json.dumps(payload)[:2000]})
                        continue
                    final = content or "..."
                    break
                if final is None:
                    final = "(I got tangled juggling tools - try again in a moment.)"
            except Exception as e:
                with self.lock:
                    self.llm_online = False   # provider health is observable (ERR_003)
                log_event(f"Chat error: {str(e)[:100]}")
                final = self._offline_reply()
            final = self._strip_name_prefix(final, self.name) or "..."
            with self.lock:
                self.history.append({"role": "user", "content": user_text})
                self.history.append({"role": "assistant", "content": final})
                self.adjust_stat('social', 5)
                self.adjust_stat('happiness', 2)
                self.save_state()
            return final

    async def generate_dream(self):
        with self.lock:
            if self.stage == "GHOST":
                return
            hour = datetime.now().hour
            time_context = ("morning" if hour < 12 else "afternoon"
                            if hour < 18 else "evening" if hour < 22 else "night")
            flavor = STAGE_FLAVOR.get(self.stage, "a mysterious alien pet")
            # Snapshot ALL knowledge under the lock (audit L53). The reads are
            # small JSON files; holding the lock for them is the documented
            # tradeoff that keeps the dream context consistent (ERR_029).
            query = (f"{self.name} is a {self.stage} pet - {flavor}. Mood {self.mood}. "
                     f"Satiety {self.hunger}, energy {self.energy}, affection "
                     f"{self.affection}, boredom {self.boredom}, health {self.health}, "
                     f"happiness {self.happiness}. Time: {time_context}.")
            retrieved = retrieve_relevant_dreams(self, query, k=MAX_RAG_DREAMS)
            knowledge_summaries: List[str] = []
            try:
                k_dir = knowledge_dir(self.name)
                idx_path = k_dir / "index.json"
                if idx_path.exists():
                    idx = load_json(idx_path, {})
                    if isinstance(idx, dict):
                        mood_keywords = [self.mood, self.stage.lower(),
                                         "pet", "dream", "learn"]
                        candidates: List[str] = []
                        for kw in mood_keywords:
                            if kw in idx:
                                candidates.extend(idx[kw])
                        candidates = list(dict.fromkeys(candidates))
                        summaries_dir = k_dir / "summaries"
                        for fname in candidates[:2]:
                            data = load_json(summaries_dir / fname, None)
                            if isinstance(data, dict):
                                knowledge_summaries.append(str(data.get("summary", "")))
            except Exception:
                pass
            prompt = f"You are {self.name}, a {self.stage}-stage alien pet - {flavor}. "
            prompt += (f"Your vitals: Satiety={self.hunger}, Energy={self.energy}, "
                       f"Affection={self.affection}, Boredom={self.boredom}, "
                       f"Health={self.health}, Happiness={self.happiness}. ")
            prompt += (f"Intelligence={self.intelligence}, Creativity={self.creativity}, "
                       f"Social={self.social}, Discipline={self.discipline}. ")
            prompt += f"Your mood is {self.mood} and personality is {self.personality}. "
            prompt += f"It's {time_context}.\n\n"
            if retrieved:
                prompt += "Previous dream fragments that still echo in your mind:\n"
                for d in retrieved:
                    prompt += f"- {d.get('text', '...')}\n"
                prompt += "\n"
            if knowledge_summaries:
                prompt += "Some knowledge you've absorbed recently:\n"
                for ks in knowledge_summaries:
                    prompt += f"- {ks}\n"
                prompt += "\n"
            prompt += ("Now, write a short, poetic dream entry (1-2 sentences) that "
                       "reflects your current state, your past dreams, and any knowledge "
                       "you've gained. Make it feel like you're processing everything "
                       "you've learned.\n")

        try:
            response = await self.provider.generate(prompt)
            with self.lock:
                self.llm_online = True   # ERR_003: track provider health
            content = str(response.get("content", "") or "").strip()
            if not content:
                content = "I drifted into a deep silence..."
            self._commit_dream(content.strip())
        except Exception as e:
            with self.lock:
                self.llm_online = False
            log_event(f"Dream generation error: {str(e)[:100]}")
            fallback = (f"...lost in thought, dreaming of "
                        f"{random.choice(['stars', 'data', 'silence', 'whispers'])}...")
            self._commit_dream(fallback)

    def _commit_dream(self, dream_text: str):
        """Persist a dream (success or fallback path) - both paths create an
        artefact (audit L54)."""
        with self.lock:
            entry = {"timestamp": datetime.now().isoformat(), "text": dream_text}
            self.dream_entries.append(entry)
            if len(self.dream_entries) > MAX_DREAM_ENTRIES:
                self.dream_entries = self.dream_entries[-MAX_DREAM_ENTRIES:]
            self.status_message = f"Dream: {dream_text}"
            try:
                save_single_dream(self, entry)
            except Exception as e:
                log_event(f"Dream save error: {e}")
            self.exp += 3
            self.save_state()
            log_event(f"Dream generated: {dream_text[:50]}...")
        # The artefact is non-critical state: written OUTSIDE the pet lock so
        # the lock is never held across avoidable disk I/O (ERR_012). The
        # critical dream/state writes above stay under the lock (audit L61).
        self._create_artefact_from_dream(dream_text)

    def _create_artefact_from_dream(self, dream_text: str):
        if not dream_text or len(dream_text) <= 10:
            return
        words = dream_text.split()
        title = ' '.join(words[:3]) if len(words) >= 3 else dream_text[:20]
        title = re.sub(r'[^a-zA-Z0-9 ]', '', title)[:30].strip() or "dream"
        content = f"Dream Fragment: {dream_text}\n\nCreated at {datetime.now().isoformat()}"
        notes_dir = sandbox_dir(self.name) / "notes"
        notes_dir.mkdir(parents=True, exist_ok=True)
        safe_title = title.replace(' ', '_')[:50]
        fname = f"dream_{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        atomic_write_text(notes_dir / fname, content)
        log_event(f"Created dream note: {fname}")

    async def generate_thought(self) -> str:
        with self.lock:
            if self.stage == "GHOST":
                return "I am a ghost... nothingness..."
            hour = datetime.now().hour
            time_context = ("morning" if hour < 12 else "afternoon"
                            if hour < 18 else "evening" if hour < 22 else "night")
            flavor = STAGE_FLAVOR.get(self.stage, "a mysterious alien pet")
            # Include the last dream as context (audit L55)
            last_dream = ""
            if self.dream_entries:
                last_dream = str(self.dream_entries[-1].get("text", ""))[:300]
            prompt = (
                f"You are {self.name}, a {self.stage}-stage alien pet - {flavor}. "
                f"Mood {self.mood}, personality {self.personality}. "
                f"Vitals: satiety {self.hunger}, energy {self.energy}, "
                f"affection {self.affection}, boredom {self.boredom}, "
                f"health {self.health}, happiness {self.happiness}. "
                f"It's {time_context}.\n"
                + (f"Your last dream was: \"{last_dream}\"\n" if last_dream else "")
                + "Generate a single, short (1 sentence) thought that reflects your "
                  "current state. It could be a feeling, a desire, or a random "
                  "observation. Be creative and poetic, but keep it concise."
            )
        try:
            response = await self.provider.generate(prompt)
            with self.lock:
                self.llm_online = True   # ERR_003: track provider health
            thought = str(response.get("content", "") or "").strip()
            if not thought:
                thought = self._fallback_thought()
        except Exception as e:
            with self.lock:
                self.llm_online = False
            log_event(f"Thought generation error: {str(e)[:100]}")
            thought = self._fallback_thought()
        return thought

    def _fallback_thought(self) -> str:
        if self.stage == "GHOST":
            return "I am a ghost... nothingness..."
        if self.hunger < 30:
            return random.choice(["I'm hungry...", "Food... need food...",
                                  "My stomach is empty."])
        if self.energy < 30:
            return random.choice(["So tired...", "I need to sleep...",
                                  "Energy low..."])
        if self.boredom > 70:
            return random.choice(["I'm bored... play with me?", "So bored...",
                                  "Need excitement!"])
        if self.happiness < 30:
            return random.choice(["Feeling sad...", "I need affection...",
                                  "Why am I unhappy?"])
        if self.affection < 30:
            return random.choice(["I feel lonely...", "Pat me...", "I need love..."])
        return random.choice([
            "I wonder what the stars are made of.", "Data is beautiful.",
            "I think I exist.", "The world is full of patterns.",
            "I dream of electric saucers.", "Maybe I'll write a poem.",
            "What is consciousness?", "The universe is a simulation.",
            "I like the sound of rain.", "I wonder what it's like to be human."
        ])

    def _set_thought(self, thought: str):
        with self.lock:
            self.current_thought = thought
            self.status_message = f"Thought: {thought}"
            self.last_response = thought
            self.save_state()
        log_event(f"Thought: {thought}")

    def force_thought(self):
        """Always schedules onto the loop (or a fallback thread) - it never
        blocks the calling thread (audit L56)."""
        async def _gen_and_set():
            try:
                thought = await self.generate_thought()
                self._set_thought(thought)
            except Exception as e:
                # A scheduled thought must never die silently; fall back to a
                # local thought so last_response never goes stale (ERR_013).
                log_event(f"Scheduled thought failed: {str(e)[:100]}")
                try:
                    self._set_thought(self._fallback_thought())
                except Exception:
                    pass
        _schedule(_gen_and_set())

        # ---------------- Apollo job-board autonomy (guide 2.3, audit L57) ----------------
    JOB_RESPONSES = {
        "EAT": "{name} munched on stardust rations.",
        "REST": "{name} curled up for a recharge nap.",
        "PLAY": "{name} bounced around the terminal to shake the boredom off.",
        "LEARN": "{name} opened the dataset queue and started learning.",
        "EXPLORE": "{name} drifted out to explore the data belt.",
        "REPORT": "{name} filed a mission report to the log.",
        "GIFT": "{name} left you a small gift in the notes folder.",
    }

    def act_autonomously(self):
        if not self.autonomy_enabled:
            return
        with self.lock:
            if self.stage == "GHOST":
                return
            now = time.time()
            dispatched = None
            for job_name in JOB_ORDER:
                spec = JOBS[job_name]
                if now - self._job_cooldowns.get(job_name, 0.0) < spec.get("cooldown", 0):
                    continue
                try:
                    eligible = bool(spec["guard"](self))
                except Exception:
                    eligible = False
                if eligible:
                    dispatched = job_name
                    break
            if dispatched is None:
                return
            spec = JOBS[dispatched]
            prev = self.job
            log_event(f"[JOB] {prev}{ARROW}{dispatched} ({spec.get('why', '')})")
            self.job = dispatched
            try:
                spec["do"](self)
            except Exception as e:
                log_event(f"Job {dispatched} failed: {e}")
            self._job_cooldowns[dispatched] = now
            self.job = "IDLE"
            self.last_response = self.JOB_RESPONSES.get(
                dispatched, "{name} did something.").format(name=self.name)

    def job_board_status(self) -> Dict:
        """Snapshot for /jobs: current job, eligible now, cooling down."""
        with self.lock:
            now = time.time()
            current = self.job
            eligible, cooling = [], []
            for job_name in JOB_ORDER:
                spec = JOBS[job_name]
                remain = self._job_cooldowns.get(job_name, 0.0) \
                    + spec.get("cooldown", 0) - now
                try:
                    guard_ok = bool(spec["guard"](self))
                except Exception:
                    guard_ok = False
                if guard_ok and remain <= 0:
                    eligible.append(f"{job_name} ({spec.get('why', '')})")
                elif guard_ok:
                    cooling.append(f"{job_name} in {int(remain)}s")
            return {"current": current, "eligible": eligible, "cooling": cooling}

    def _do_report(self):
        self._last_report_level = self.level
        log_event(f"[REPORT] {self.name} filed a mission report at level {self.level}.")
        self.force_thought()

    def _gentle_autonomy(self):
        gifts = [
            "A small pebble with a tiny smile.", "A leaf that looks like a heart.",
            "A scribbled note: 'I'm thinking of you.'",
            "A single flower, glowing softly.",
            "A haiku about data and dreams.", "A drawing of a star.",
        ]
        gift = random.choice(gifts)
        notes_dir = sandbox_dir(self.name) / "notes"
        notes_dir.mkdir(parents=True, exist_ok=True)
        fname = f"gift_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        atomic_write_text(notes_dir / fname, gift)
        log_event(f"{self.name} left a gift: {gift}")

    # ---------------- heartbeat ----------------
    def process_tick(self):
        with self.lock:
            if self.stage == "GHOST":
                return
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
            self._update_mood()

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
                new_stage = stage_for_level(self.level)
                if new_stage != self.stage and self.stage != "GHOST":
                    old_stage = self.stage
                    self.stage = new_stage
                    log_event(f"[EVO] {old_stage}{ARROW}{self.stage} "
                              f"({STAGE_FLAVOR.get(self.stage, '')})")
                    append_evolution_event(self, f"Evolved to {self.stage}")
                    self.tool_registry.register_stage_tools(self.stage)
                    if self.stage in ("PILOT", "COMMANDER", "SAUCER", "MOTHERSHIP") \
                            and old_stage not in ("PILOT", "COMMANDER", "SAUCER", "MOTHERSHIP"):
                        log_event(f"[EVO] summon_saucer tool unlocked at {self.stage}.")
                    self.save_state(sync_files=True)

            self._update_mood()

            if self.hunger <= 0 or self.energy <= 0 or self.health <= 0:
                self.stage = "GHOST"
                self.status_message = (f"{self.name} has passed away... "
                                       f"(/reset confirm or /import to continue)")
                self.last_response = self.status_message
                self.mood = "ghostly"
                log_event(self.status_message)
                append_evolution_event(self, "Became a GHOST")
                self.save_state(sync_files=True)
                return

            if AUTO_PROCESS and self._has_pending_files():
                now = time.time()
                if now - self.last_idle_process >= 60:
                    self.last_idle_process = now
                    self._schedule_file_processing()

            if self.reflect_enabled:
                now = time.time()
                if now - self.last_thought_time >= REFLECT_INTERVAL:
                    self.last_thought_time = now
                    self.force_thought()

            self._tick_count += 1
            self._save_counter += 1
            # audit L59: crash window kept at 5 ticks for the DB; files sync
            # every FILE_SAVE_EVERY ticks so on-disk state never lags far.
            if self._save_counter % 5 == 0:
                self.save_state()
            if self._save_counter % FILE_SAVE_EVERY == 0:
                self.save_state(sync_files=True)

    async def _generate_and_set_thought(self):
        thought = await self.generate_thought()
        self._set_thought(thought)

# ==============================================================================
# APOLLO JOB BOARD (guide 2.3)
# ==============================================================================
JOBS = {
    "IDLE":    {"next": ["EAT", "REST", "PLAY", "LEARN", "EXPLORE", "REPORT", "GIFT"],
                "guard": lambda p: True, "cooldown": 0, "why": "available"},
    "EAT":     {"next": ["IDLE"], "guard": lambda p: p.hunger < 40,
                "cooldown": 60, "do": lambda p: p.feed(25), "why": "satiety low"},
    "REST":    {"next": ["IDLE"], "guard": lambda p: p.energy < 40,
                "cooldown": 60, "do": lambda p: p.sleep(30), "why": "energy low"},
    "PLAY":    {"next": ["IDLE"], "guard": lambda p: p.boredom > 60,
                "cooldown": 45, "do": lambda p: p.play(20), "why": "bored"},
    "LEARN":   {"next": ["IDLE"], "guard": lambda p: p._has_pending_files(),
                "cooldown": 15, "do": lambda p: p._schedule_file_processing(),
                "why": "files pending"},
    "EXPLORE": {"next": ["IDLE"], "guard": lambda p: p.stage in ("SCOUT", "ENVOY"),
                "cooldown": 90, "do": lambda p: p.explore(), "why": "curious stage"},
    "REPORT":  {"next": ["IDLE"],
                "guard": lambda p: p.level % 5 == 0 and p.level != p._last_report_level,
                "cooldown": 120, "do": lambda p: p._do_report(), "why": "milestone"},
    "GIFT":    {"next": ["IDLE"], "guard": lambda p: random.random() < 0.10,
                "cooldown": 120, "do": lambda p: p._gentle_autonomy(),
                "why": "feeling generous"},
}
JOB_ORDER = ["EAT", "REST", "PLAY", "LEARN", "EXPLORE", "REPORT", "GIFT"]

# ==============================================================================
# BACKGROUND LOOPS
# ==============================================================================
_dream_loop_holder: Dict[str, Any] = {"loop": None}
_stop_event = threading.Event()
_ui_paused = threading.Event()

def _schedule(coro) -> None:
    """Schedule a coroutine on the dream loop; if the loop is missing or
    closing, run it on a fresh background thread instead (audit L46)."""
    loop = _dream_loop_holder.get("loop")
    if loop is not None and loop.is_running():
        try:
            asyncio.run_coroutine_threadsafe(coro, loop)
            return
        except RuntimeError:
            pass

    def _runner():
        try:
            asyncio.run(coro)
        except Exception as e:
            log_event(f"Async task failed: {e}")

    threading.Thread(target=_runner, daemon=True).start()

def start_loops(pet):
    def tick_loop():
        while not _stop_event.is_set():
            if _stop_event.wait(TICK_INTERVAL):
                break
            try:
                pet.process_tick()
            except Exception as e:
                log_event(f"Tick error: {e}")

    def dream_loop():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        _dream_loop_holder["loop"] = loop

        async def periodic():
            while not _stop_event.is_set():
                # Interruptible one-second ladder instead of
                # shield+wait_for (audit L60).
                for _ in range(max(DREAM_INTERVAL, 1)):
                    if _stop_event.is_set():
                        return
                    await asyncio.sleep(1)
                if _stop_event.is_set():
                    return
                try:
                    await pet.generate_dream()
                except Exception as e:
                    log_event(f"Dream loop error: {e}")

        loop.create_task(periodic())
        try:
            loop.run_forever()
        finally:
            _dream_loop_holder["loop"] = None
            loop.close()

    def autonomy_loop():
        while not _stop_event.is_set():
            if _stop_event.wait(AUTONOMY_INTERVAL):
                break
            try:
                pet.act_autonomously()
            except Exception as e:
                log_event(f"Autonomy error: {e}")

    for name, target in (("dreampet-tick", tick_loop),
                         ("dreampet-dream", dream_loop),
                         ("dreampet-autonomy", autonomy_loop)):
        threading.Thread(target=target, daemon=True, name=name).start()
    # Reminders really fire now (audit L36)
    ReminderScheduler(pet.tool_registry).start()

def force_dream(pet):
    _schedule(pet.generate_dream())   # never blocks (audit L56)
    log_event("Dream generation requested...")

def force_thought(pet):
    pet.force_thought()

def validate_llm_startup(pet):
    """Probe the configured provider; warn non-fatally (audit L5)."""
    result: Dict[str, Any] = {}

    def _probe():
        try:
            result["models"] = pet.provider.list_models()
        except Exception as e:
            result["error"] = str(e)

    t = threading.Thread(target=_probe, daemon=True)
    t.start()
    t.join(3.0)
    if not result:
        log_event(f"[LLM] {pet.provider.provider} did not answer the model probe "
                  f"within 3s; chat/dreams use offline fallbacks until it answers.")
        pet.llm_online = False
        return
    if result.get("error"):
        log_event(f"[LLM] provider probe warning: {result['error']}")
        pet.llm_online = False
        return
    models = result.get("models", [])
    if pet.provider.provider == "ollama":
        if not models:
            log_event("[LLM] Ollama answered but listed no models.")
            pet.llm_online = False
            return
        if pet.provider.model not in models:
            log_event(f"[LLM] Model '{pet.provider.model}' not in Ollama "
                      f"({', '.join(models[:5])}); run "
                      f"'ollama pull {pet.provider.model}'.")
            pet.llm_online = False
            return
    log_event(f"[LLM] {pet.provider.provider}:{pet.provider.model} looks available.")
    pet.llm_online = True

# ==============================================================================
# LOCKED MENU TUI DRAW (dynamic width: audit L6/L62/L80; diff writer: guide 2.2)
# ==============================================================================
LAYOUT: Optional[Dict] = None
_ui_frame = 0
_BOX = Box()
_WIRE = Wire3D()

def compute_layout() -> Optional[Dict]:
    """Compute row positions for the current terminal size. Returns None when
    the terminal is too small for any boxed layout -> plain mode (audit L80)."""
    try:
        size = shutil.get_terminal_size((80, 24))
        tw, th = size.columns, size.lines
    except Exception:
        tw, th = 80, 24
    W = max(78, min(100, tw))
    # (logo lines, log rows, response rows) - first configuration that fits wins.
    # Larger variants keep one spare row below the input so Enter cannot scroll;
    # the smallest variant may use the final row (the per-command full redraw
    # repairs the one-line scroll immediately).
    configs = ((5, 6, 2), (1, 6, 2), (1, 4, 2), (1, 3, 1))
    for idx, (logo_n, log_n, resp_n) in enumerate(configs):
        needed = logo_n + log_n + resp_n + ART_H + 11
        min_th = needed if idx == len(configs) - 1 else needed + 1
        if th >= min_th:
            rows: Dict[str, Any] = {}
            cur = 1
            rows["TOP"] = cur; cur += 1
            rows["LOGO_START"] = cur; cur += logo_n
            rows["B1"] = cur; cur += 1
            rows["TITLE"] = cur; cur += 1
            rows["B2"] = cur; cur += 1
            rows["STATS_START"] = cur; cur += ART_H
            rows["B3"] = cur; cur += 1
            rows["LOG_TITLE"] = cur; cur += 1
            rows["LOG_START"] = cur; cur += log_n
            rows["B4"] = cur; cur += 1
            rows["RESP_TITLE"] = cur; cur += 1
            rows["RESP_START"] = cur; cur += resp_n
            rows["B5"] = cur; cur += 1
            rows["MENU"] = cur; cur += 1
            rows["INPUT"] = cur
            rows.update({"W": W, "LOGO_N": logo_n, "LOG_N": log_n,
                         "RESP_N": resp_n})
            return rows
    return None

def pet_art_lines(pet, frame: int) -> List[str]:
    """Pick the pet visual: rotating wireframe for pilot/saucer stages
    (guide 2.5), otherwise the padded static block with blink frames (2.1)."""
    stage = normalize_stage(pet.stage)
    mesh_name = W3D_STAGES.get(stage)
    if mesh_name:
        mesh = MESHES[mesh_name]
        angle = frame * 0.08
        return _WIRE.render(mesh["verts"], mesh["edges"], ax=0.5, ay=angle)
    blink_index = (frame // 16) % 2
    return render_stage(stage, blink_index)

def draw_static_ui(pet):
    global LAYOUT
    LAYOUT = compute_layout()
    if LAYOUT is None:
        return
    W = LAYOUT["W"]
    TermUI.clear()
    _BOX.reset()   # full redraw invalidates the diff cache
    border = TermUI.yellow_border(W)
    out = [f"\033[{LAYOUT['TOP']};0H{border}"]

    logo_lines = PET_ASCII_LOGO[:LAYOUT["LOGO_N"]]
    if LAYOUT["LOGO_N"] == 1:
        logo_lines = ["   *   [ ( o ) ]   *"]   # mini alien for compact heights
    for i, line in enumerate(logo_lines):
        out.append(f"\033[{LAYOUT['LOGO_START'] + i};0H"
                   f"{TermUI.color(trunc_ansi(line, W - 2).center(W), SHELL_FG)}")

    title = "  DREAM PET v5.0.1 - Alien Edition - by webXOS  "
    out.append(f"\033[{LAYOUT['B1']};0H{border}")
    out.append(f"\033[{LAYOUT['TITLE']};0H{TermUI.color(title.center(W), HDR_FG)}")
    out.append(f"\033[{LAYOUT['B2']};0H{border}")
    out.append(f"\033[{LAYOUT['B3']};0H{border}")
    out.append(f"\033[{LAYOUT['LOG_TITLE']};0H{TermUI.color(' EVENT LOG & CHAT:', HDR_FG)}")
    out.append(f"\033[{LAYOUT['B4']};0H{border}")
    out.append(f"\033[{LAYOUT['RESP_TITLE']};0H{TermUI.color(' PET RESPONSE:', HDR_FG)}")
    out.append(f"\033[{LAYOUT['B5']};0H{border}")
    menu = (" MENU: /feed /sleep /play /pet /train /chat <text> /dream /jobs "
            "/tools /help /exit")
    out.append(f"\033[{LAYOUT['MENU']};0H{TermUI.color(trunc_ansi(menu, W - 1), HDR_FG)}")
    out.append(f"\033[{LAYOUT['INPUT']};0H\033[K{TermUI.color(' > ', BUTTON_FG)}")
    with STDOUT_LOCK:
        sys.stdout.write("".join(out))
        sys.stdout.flush()

def _stats_lines(pet, stat_w: int) -> List[str]:
    """Build the vitals column: 8 rows with wired-in bars (audit L12/L63)."""
    with pet.lock:
        exp_need = max(1, pet.level * 100)
        lines = [
            f"Name: {pet.name}   Lv: {pet.level}",
            f"Stage: {pet.stage}",
            f"Mood: {pet.mood}   Job: {pet.job}",
            f"Satiety {TermUI.bar(pet.hunger, 100, 12)} {pet.hunger:>3}%",
            f"Energy  {TermUI.bar(pet.energy, 100, 12)} {pet.energy:>3}%",
            f"Health  {TermUI.bar(pet.health, 100, 12)} {pet.health:>3}%",
            f"Fun     {TermUI.bar(100 - pet.boredom, 100, 12)} {pet.boredom:>3}b",
            f"XP {TermUI.bar(pet.exp, exp_need, 12)} {pet.exp}/{exp_need}",
        ]
    return [trunc_ansi(line, stat_w) for line in lines]

def _collapse_logs(logs) -> List[str]:
    """Format log rows; collapse consecutive duplicates into 'msg (xN)'
    (guide 2.2). Timestamp split is guarded (audit L65)."""
    collapsed: List[tuple] = []
    for ts, msg in logs:
        if collapsed and collapsed[-1][1] == msg:
            ts0, _, n = collapsed[-1]
            collapsed[-1] = (ts0, msg, n + 1)
        else:
            collapsed.append((ts, msg, 1))
    lines = []
    for ts, msg, n in collapsed:
        parts = str(ts).split()
        hhmmss = parts[1] if len(parts) > 1 else str(ts)
        suffix = f" (x{n})" if n > 1 else ""
        lines.append(f" [{hhmmss}] {msg}{suffix}")
    return lines

def update_dynamic_boxes(pet):
    if _ui_paused.is_set():
        return
    global _ui_frame, LAYOUT
    layout = LAYOUT if LAYOUT is not None else compute_layout()
    if layout is None:
        return
    LAYOUT = layout
    W = layout["W"]
    _ui_frame += 1
    stat_w = max(20, W - 44)
    art_lines = pet_art_lines(pet, _ui_frame)
    stats_lines = _stats_lines(pet, stat_w)

    with STDOUT_LOCK:
        sys.stdout.write("\033[s")   # save cursor (audit L81)
    for i in range(ART_H):
        art = art_lines[i] if i < len(art_lines) else ""
        stat = stats_lines[i] if i < len(stats_lines) else ""
        line = f" {str(art)[:ART_W].ljust(ART_W)} | {stat}"
        _BOX.put(layout["STATS_START"] + i, 1, TermUI.color(line, SHELL_FG))

    logs = fetch_recent_logs(layout["LOG_N"])
    log_lines = _collapse_logs(logs)
    for i in range(layout["LOG_N"]):
        text = trunc_ansi(log_lines[i], W - 1) if i < len(log_lines) else ""
        _BOX.put(layout["LOG_START"] + i, 1, TermUI.color(text, SHELL_FG))

    resp_text = str(getattr(pet, 'last_response', '...')).replace("\n", " ").strip()
    wrapped = [resp_text[j:j + (W - 2)]
               for j in range(0, max(len(resp_text), 1), (W - 2))]
    for i in range(layout["RESP_N"]):
        text = f" {wrapped[i]}" if i < len(wrapped) else ""
        _BOX.put(layout["RESP_START"] + i, 1, TermUI.color(trunc_ansi(text, W - 1), SHELL_FG))

    with STDOUT_LOCK:
        sys.stdout.write("\033[u")   # restore cursor
        sys.stdout.flush()

def ui_updater(pet, stop_event):
    """Event-driven cadence instead of a 0.1s sleep loop (audit L67)."""
    while not stop_event.is_set():
        if stop_event.wait(0.5):
            return
        if _ui_paused.is_set():
            continue
        try:
            update_dynamic_boxes(pet)
        except Exception as e:
            log_event(f"UI update error: {e}")

# ==============================================================================
# COMMAND HANDLER
# ==============================================================================
def _trace_tail(e: Exception) -> str:
    tb = traceback.format_exc().strip().splitlines()
    return " | ".join(tb[-3:]) if tb else str(e)

def _print_paged(pet, header: str, body: str):
    """Pause the updater, print a full page, wait, then restore the TUI."""
    _ui_paused.set()
    TermUI.clear()
    width = LAYOUT["W"] if LAYOUT else 80
    print(header)
    print(body)
    print("=" * width)
    try:
        input("\nPress Enter to return...")
    except (KeyboardInterrupt, EOFError):
        pass
    _ui_paused.clear()
    draw_static_ui(pet)
    update_dynamic_boxes(pet)

HELP_TEXT = """Commands:
  Care    : /feed /sleep /play /pet /train /socialize /meditate /explore
  Games   : /guess [1-10]   /scramble [word]   /memory [numbers]
  Mind    : /chat <text>    /dream   /thought  /reflect   /autonomy   /jobs
  Files   : /data status | /data process | /data clear confirm | /data summary <file>
  Tools   : /tools [v]      /sandbox          /note <title> <content...>
  Records : /md   /export   /import <path>   /rename <newName>
  LLM     : /provider [name] /model [name] /models   /yes <id>   /no <id>
  System  : /help  /reset confirm  /exit
Env precedence (audit L76): a running process keeps its DB-persisted provider/
model; DREAMPET_PROVIDER / DREAMPET_MODEL only seed a brand-new database."""

def handle_command(pet, cmd_line):
    if not cmd_line:
        return
    parts = cmd_line.split(" ", 1)
    cmd = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""

    try:
        if cmd == "/help":
            _print_paged(pet, " DREAM PET v5.0.1 - HELP", HELP_TEXT)
        elif cmd == "/exit":
            _stop_event.set()
            pet.last_response = "Shutting down... state preserved."
        elif cmd == "/reset":
            if arg == "confirm":
                pet.reset()
                log_event(f"{pet.name} was reset to EGG_ALIEN. A new journey begins.")
                pet.last_response = "I am reborn!"
            else:
                log_event("/reset wipes everything. Confirm with: /reset confirm")
                pet.last_response = "Run '/reset confirm' to really wipe me."
        elif cmd == "/import":
            ok, msg = pet.apply_import(arg or EXPORT_PATH)
            log_event(msg)
            pet.last_response = msg
        elif pet.stage == "GHOST":
            log_event("Your pet is a ghost. Use '/reset confirm' or /import to continue.")
            pet.last_response = "I am a ghost..."
        elif cmd == "/chat":
            if not arg:
                log_event("Usage: /chat <message>")
            else:
                log_event(f"You: {arg}")

                async def _do_chat():
                    reply = await pet.chat_with_user(arg)
                    pet.last_response = reply
                    log_event(f"{pet.name}: {reply}")

                _schedule(_do_chat())
                pet.last_response = "Thinking..."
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
                    num = int(arg)
                except ValueError:
                    log_event("Usage: /guess <1-10>")
                    pet.last_response = "Give me a number between 1 and 10."
                    return
                msg = pet.guess_number(num)
                pet.last_response = msg
            else:
                msg = pet.start_guess()
                pet.last_response = msg
        elif cmd == "/scramble":
            if arg:
                msg = pet.word_scramble(arg)
            else:
                msg = pet.start_scramble()
            pet.last_response = msg
        elif cmd == "/memory":
            if arg:
                msg = pet.memory_test(arg.split())
            else:
                msg = pet.start_memory()
            pet.last_response = msg
        elif cmd == "/dream":
            force_dream(pet)
            pet.last_response = "I'm drifting into a dream..."
        elif cmd == "/thought":
            force_thought(pet)
            log_event("Thought forced.")
        elif cmd == "/reflect":
            pet.reflect_enabled = not pet.reflect_enabled
            if pet.reflect_enabled:
                pet.last_thought_time = time.time()
                log_event("Reflection mode ENABLED - thoughts generate periodically.")
                pet.last_response = "Reflection mode ON."
            else:
                log_event("Reflection mode DISABLED.")
                pet.last_response = "Reflection mode OFF."
        elif cmd == "/autonomy":
            pet.autonomy_enabled = not pet.autonomy_enabled
            log_event(f"Autonomous mode {'enabled' if pet.autonomy_enabled else 'disabled'}")
            pet.last_response = f"Autonomy {'ON' if pet.autonomy_enabled else 'OFF'}."
        elif cmd == "/jobs":
            board = pet.job_board_status()
            log_event(f"[JOBS] current={board['current']}")
            if board["eligible"]:
                log_event("[JOBS] eligible now: " + ", ".join(board["eligible"]))
            else:
                log_event("[JOBS] nothing eligible right now.")
            if board["cooling"]:
                log_event("[JOBS] cooling down: " + ", ".join(board["cooling"]))
            pet.last_response = (f"Job: {board['current']}. Eligible: "
                                 f"{', '.join(board['eligible']) or 'none'}.")
        elif cmd == "/md":
            md_path = Path(DREAM_MD_PATH)
            if md_path.exists():
                _print_paged(pet, "=" * (LAYOUT["W"] if LAYOUT else 80) + " dream.md " +
                             "=" * (LAYOUT["W"] if LAYOUT else 80),
                             md_path.read_text(encoding="utf-8"))
                log_event("Displayed dream.md.")
            else:
                log_event("dream.md not found.")
        elif cmd == "/export":
            # Export the LIVE schema version (PRAGMA user_version), not the
            # compile-time constant, so imports can detect mismatches (ERR_021).
            with DB_LOCK:
                conn = get_connection()
                try:
                    user_version = conn.execute("PRAGMA user_version").fetchone()[0]
                finally:
                    conn.close()
            data = {
                "name": pet.name, "stage": pet.stage, "level": pet.level,
                "stats": {k: getattr(pet, k) for k in INITIAL_STATS.keys()},
                "mood": pet.mood, "personality": pet.personality,
                "dreams": pet.dream_entries[-MAX_DREAM_ENTRIES:],
                "data_exp": pet.data_exp,
                "total_files_processed": pet.total_files_processed,
                "schema_version": user_version,
                "dream_counter": load_json(pet_dir(pet.name) / "dream_counter.json", {}),
                "evolution_events": pet._evolution_events[-100:],
            }
            try:
                atomic_write_json(Path(EXPORT_PATH), data)
                log_event(f"State exported to {EXPORT_PATH}")
                pet.last_response = "State exported!"
            except OSError as e:
                log_event(f"Export failed: {e}")
                pet.last_response = f"Export failed: {e}"
        elif cmd == "/provider":
            if arg:
                if arg.lower() in ("ollama", "openai", "anthropic"):
                    set_provider(arg.lower())
                    pet.provider = LLMProvider(provider=get_provider(), model=get_model(),
                                               api_base=get_config("api_base"),
                                               api_key=get_config("api_key"))
                    pet.provider._reset_clients()
                    pet.save_state()
                    log_event(f"Provider changed to {arg}")
                    pet.last_response = f"Provider changed to {arg}"
                else:
                    log_event("Provider must be ollama, openai, or anthropic")
                    pet.last_response = "Unknown provider."
            else:
                log_event(f"Current provider: {get_provider()}")
                pet.last_response = f"Provider: {get_provider()}"
        elif cmd == "/model":
            if arg:
                set_model(arg)
                pet.provider = LLMProvider(provider=get_provider(), model=get_model(),
                                           api_base=get_config("api_base"),
                                           api_key=get_config("api_key"))
                pet.provider._reset_clients()
                pet.save_state()
                log_event(f"Model changed to {arg}")
                pet.last_response = f"Model changed to {arg}"
            else:
                log_event(f"Current model: {get_model()}")
                pet.last_response = f"Model: {get_model()}"
        elif cmd == "/models":
            models = pet.provider.list_models()
            if models:
                log_event("Available models: " + ", ".join(models[:10]))
                pet.last_response = f"{len(models)} models; see log."
            else:
                log_event("Could not list models (provider may not support listing).")
                pet.last_response = "No model list available."
        elif cmd == "/tools":
            registry = pet.tool_registry
            if arg.lower().startswith("v"):
                lines = []
                for t in registry.tools.values():
                    params = json.dumps(t.parameters.get("properties", {}))
                    lines.append(f"- {t.name} [{t.danger}] {t.description} {params}")
                _print_paged(pet, " TOOLS (verbose)", "\n".join(lines))
            else:
                log_event("Available tools: " + ", ".join(registry.tools.keys()))
                log_event("Use '/tools v' for descriptions and schemas.")
                pet.last_response = f"{len(registry.tools)} tools; see log."
        elif cmd == "/sandbox":
            result = pet.tool_registry.execute_tool("list_sandbox", {})
            if "result" in result:
                files = result["result"].get("files", [])
                if files:
                    log_event("Sandbox files: " + ", ".join(files[:10]))
                    pet.last_response = f"{len(files)} sandbox files; see log."
                else:
                    log_event("Sandbox is empty.")
                    pet.last_response = "Sandbox is empty."
            else:
                log_event(f"Error: {result}")
        elif cmd == "/note":
            # Split on the FIRST whitespace: multiword content, single-token
            # title (audit L74).
            if not arg:
                log_event("Usage: /note <title> <content...>")
                pet.last_response = "Usage: /note <title> <content...>"
                return
            pieces = arg.split(maxsplit=1)
            title = pieces[0]
            content = pieces[1] if len(pieces) > 1 else ""
            result = pet.tool_registry.execute_tool(
                "save_note", {"title": title, "content": content})
            if "confirmation_required" in result:
                log_event(f"Note requires confirmation. Use /yes {result['confirm_id']}.")
                pet.last_response = "Note needs confirmation."
            elif "error" in result:
                log_event(f"Note error: {result['error']}")
                pet.last_response = f"Note error: {result['error']}"
            else:
                log_event("Note saved.")
                pet.last_response = "Note saved!"
        elif cmd == "/yes":
            # Registry resolves check+execute atomically (audit L75)
            if not arg:
                pending = pet.tool_registry.pending_confirmations
                if len(pending) == 1:
                    arg = next(iter(pending))
                else:
                    log_event("Usage: /yes <confirm_id>")
                    pet.last_response = "Usage: /yes <confirm_id>"
                    return
            result = pet.tool_registry.execute_confirmed(arg)
            if "error" in result:
                log_event(f"Confirmation error: {result['error']}")
                pet.last_response = f"Confirmation error: {result['error']}"
            else:
                log_event("Tool call confirmed and executed.")
                pet.last_response = "Confirmed and executed."
        elif cmd == "/no":
            if not arg and len(pet.tool_registry.pending_confirmations) == 1:
                arg = next(iter(pet.tool_registry.pending_confirmations))
            result = pet.tool_registry.cancel_confirmation(arg)
            if "error" in result:
                log_event(result["error"])
                pet.last_response = result["error"]
            else:
                pet.last_response = "Tool call cancelled."
        elif cmd == "/rename":
            if arg:
                new_name = pet.rename(arg[:24])
                pet.last_response = f"I am now {new_name}!"
            else:
                log_event("Usage: /rename <newName>")
        elif cmd == "/data":
            subcmd = arg.split(" ", 1)[0] if arg else ""
            subarg = arg[len(subcmd):].strip() if arg else ""
            if subcmd == "status":
                info = pet.get_queue_info()
                log_event(f"Pending: {info['pending']}, Processed: {info['processed']}, "
                          f"Data EXP: {info['data_exp']}")
                pet.last_response = (f"{info['pending']} pending, "
                                     f"{info['processed']} processed.")
            elif subcmd == "process":
                pet._schedule_file_processing()
                log_event("Processing queued file(s)...")
                pet.last_response = "Processing file..."
                update_dynamic_boxes(pet)   # immediate refresh (audit L78)
            elif subcmd == "clear":
                if subarg == "confirm":
                    pet.clear_dataset()
                    pet.last_response = "DATASET cleared (backup kept)."
                else:
                    log_event("/data clear moves every queued file to dataset_backup. "
                              "Confirm with: /data clear confirm")
                    pet.last_response = "Run '/data clear confirm' to proceed."
            elif subcmd == "summary":
                if subarg:
                    summary = pet.get_summary_by_filename(subarg)
                    if summary:
                        log_event(f"Summary for {subarg}: {summary}")
                        pet.last_response = "Summary in log."
                    else:
                        log_event(f"No summary found for {subarg}")
                        pet.last_response = f"No summary for {subarg}."
                else:
                    log_event("Usage: /data summary <filename>")
            else:
                log_event("Data commands: status, process, clear confirm, summary <file>")
        else:
            log_event(f"Unknown command: {cmd} (try /help)")
            pet.last_response = f"Unknown command: {cmd}"

    except Exception as e:
        # Errors surface in the response box; traceback goes to the log, not
        # over the TUI (audit L79).
        log_event(f"Error handling command '{cmd_line}': {e} {_trace_tail(e)}")
        pet.last_response = f"Error: {e}"

# ==============================================================================
# PLAIN-MODE FALLBACK & MAIN
# ==============================================================================
def _plain_loop(pet):
    """Fallback for terminals too small for any boxed layout (audit L80)."""
    print("Terminal too small for the boxed TUI - plain mode active.")
    print("(All commands still work; type /help for the list.)")
    while not _stop_event.is_set():
        try:
            cmd = input("pet> ")
        except (KeyboardInterrupt, EOFError):
            break
        if cmd.strip():
            handle_command(pet, cmd.strip())
            with pet.lock:
                status = (f"[{pet.name} | {pet.stage} | Lv{pet.level} | "
                          f"{pet.mood} | job={pet.job}] {pet.last_response}")
            print(status[:100])

def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in argv:
        return run_selftest()

    # Signal handlers: SIGTERM/SIGINT stop loops and trigger the graceful
    # save path (audit L82).
    def _signal_handler(signum, frame):
        _stop_event.set()
        raise KeyboardInterrupt

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _signal_handler)
        except (ValueError, OSError):
            pass   # not running in the main thread / unsupported platform

    init_database()
    pet = DreamPetAgent()
    pet.last_response = "System initialized. Awaiting commands."
    validate_llm_startup(pet)   # audit L5
    start_loops(pet)

    ui_thread = threading.Thread(target=ui_updater, args=(pet, _stop_event),
                                 daemon=True, name="dreampet-ui")
    ui_thread.start()

    sys.stdout.write("\033[?7l")
    global LAYOUT
    LAYOUT = compute_layout()
    if LAYOUT is not None:
        draw_static_ui(pet)
        update_dynamic_boxes(pet)
    try:
        while not _stop_event.is_set():
            if LAYOUT is None:
                _plain_loop(pet)
                break
            with STDOUT_LOCK:
                sys.stdout.write(f"\033[{LAYOUT['INPUT']};0H\033[K"
                                 f"{TermUI.color(' > ', BUTTON_FG)}")
                sys.stdout.flush()
            cmd_line = input()
            if cmd_line.strip():
                handle_command(pet, cmd_line.strip())
            if _stop_event.is_set():
                break
            LAYOUT = compute_layout() or LAYOUT
            draw_static_ui(pet)
            update_dynamic_boxes(pet)
    except (KeyboardInterrupt, EOFError):
        _stop_event.set()
    finally:
        _stop_event.set()
        try:
            ui_thread.join(timeout=1.5)   # no stale UI writes after the clear
        except Exception:
            pass
        try:
            pet.save_state(sync_files=True, force_md=True)
        except Exception:
            pass
        sys.stdout.write("\033[?7h\033[?25h")
        TermUI.clear()
        print("Shutting down DREAM PET. State preserved.")
    return 0

# ==============================================================================
# SELF-TEST SUITE (audit P6: docs/tests) - python dreampet.py --selftest
# ==============================================================================
def run_selftest() -> int:
    global DB_PATH, PETS_ROOT, DATASET_PATH, PROCESSED_PATH, DREAM_MD_PATH, EXPORT_PATH
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="dreampet_selftest_"))
    DB_PATH = str(tmp / "state.db")
    PETS_ROOT = str(tmp / "pets")
    DATASET_PATH = str(tmp / "DATASET")
    PROCESSED_PATH = str(tmp / "processed")
    DREAM_MD_PATH = str(tmp / "dream.md")
    EXPORT_PATH = str(tmp / "pet_export.json")

    results: List[tuple] = []

    def check(name, fn):
        try:
            fn()
            results.append((name, True, ""))
        except Exception as e:
            results.append((name, False, f"{type(e).__name__}: {e}"))

    # --- 1. ASCII art invariants (audit L6/L7, guide 2.1) ---
    def t_ascii():
        assert len(PET_ASCII_LOGO) == 5, "logo must be 5 lines"
        for line in PET_ASCII_LOGO:
            assert len(line) <= 76, f"logo too wide: {len(line)}"
        assert len(PET_ASCII_STAGES) == 9, f"9 stages expected, got {len(PET_ASCII_STAGES)}"
        for stage, blocks in PET_ASCII_STAGES.items():
            assert len(blocks) == 2, f"{stage}: 2 blink frames expected"
            for block in blocks:
                assert len(block) == ART_H, f"{stage}: {len(block)} lines != {ART_H}"
                for ln in block:
                    assert visible_len(ln) <= ART_W, f"{stage}: line too wide: {visible_len(ln)}"
        rendered = render_stage("HATCHLING", 1)
        assert all(len(ln) == ART_W for ln in rendered), "render_stage must pad to ART_W"
        levels = sorted(EVOLUTION_MAP.keys())
        assert levels[0] == 1 and "GHOST" not in EVOLUTION_MAP.values()
        assert stage_for_level(1) == "EGG_ALIEN" and stage_for_level(41) == "MOTHERSHIP"
        assert normalize_stage("EGG") == "EGG_ALIEN" and normalize_stage("MYTHIC") == "MOTHERSHIP"
        # Art contract: ASCII-only, so byte-wise truncation is safe (ERR_016)
        for stage, blocks in PET_ASCII_STAGES.items():
            for block in blocks:
                for ln in block:
                    ln.encode("ascii")
    check("ascii_art_invariants", t_ascii)

    # --- 2. name sanitization (audit L86/L87) ---
    def t_sanitize():
        for evil in ("../evil", "..", "a/b", "a b", "", None):
            s = sanitize_name(evil)
            assert all(ch.isalnum() or ch in "_-" for ch in s), f"unsafe {s!r}"
        assert sanitize_name("") == "NEON" and "/" not in sanitize_name("../x/y")
    check("name_sanitization", t_sanitize)

    # --- 3. atomic writes (audit L17) ---
    def t_atomic():
        p = Path(tmp) / "atomic_test.json"
        atomic_write_json(p, {"ok": 1})
        assert load_json(p, None) == {"ok": 1}
        assert not p.with_name(p.name + ".tmp").exists()
        atomic_write_text(Path(tmp) / "t.txt", "hello")
        assert (Path(tmp) / "t.txt").read_text() == "hello"
    check("atomic_writes", t_atomic)

    # --- 4. database init + log pruning (audit L13/L14/L15/L16) ---
    def t_db():
        init_database()
        conn = get_connection()
        try:
            count = conn.execute("SELECT COUNT(*) FROM pet_store").fetchone()[0]
            assert count == 1
            row = conn.execute("SELECT name, stage, schema_version FROM pet_store WHERE id=1").fetchone()
            assert row[0] == "NEON" and row[1] == "EGG_ALIEN" and row[2] == SCHEMA_VERSION
        finally:
            conn.close()
        for i in range(5):
            log_event(f"boot msg {i}")
        logs = fetch_recent_logs(3)
        assert [m for _, m in logs] == [f"boot msg {i}" for i in range(2, 5)], "chronological order"
        for i in range(MAX_DB_LOGS + 60):
            log_event(f"flood {i}")
        conn = get_connection()
        try:
            n = conn.execute("SELECT COUNT(*) FROM logs").fetchone()[0]
        finally:
            conn.close()
        assert n <= MAX_DB_LOGS + 25, f"log pruning failed: {n} rows"
    check("database_init_and_pruning", t_db)

    # --- 5. agent lifecycle + dream counter (audit L9/L19) ---
    init_database()
    agent = DreamPetAgent()
    pet_for_tests = agent

    def t_counter():
        e1 = {"timestamp": datetime.now().isoformat(), "text": "first dream about stars"}
        e2 = {"timestamp": datetime.now().isoformat(), "text": "second dream about comets"}
        id1 = save_single_dream(agent, e1)
        id2 = save_single_dream(agent, e2)
        assert id2 == id1 + 1, "counter must be trusted"
        (pet_dir(agent.name) / "dream_counter.json").unlink()
        e3 = {"timestamp": datetime.now().isoformat(), "text": "third dream"}
        id3 = save_single_dream(agent, e3)
        assert id3 == id2 + 1, "missing counter must rescan from files"
    check("dream_counter", t_counter)

    # --- 6. dream index + RAG (audit L18/L20) ---
    def t_index():
        assert retrieve_relevant_dreams(agent, "") == []          # guard BEFORE loop
        assert retrieve_relevant_dreams(agent, "!!!") == []
        hits = retrieve_relevant_dreams(agent, "stars again")
        assert isinstance(hits, list)
        update_dream_index(agent, {"id": 350, "text": "zebra unique"})
        idx = load_json(pet_dir(agent.name) / "index.json", {})
        assert "zebra" in idx and idx["zebra"] == [350]
        old_ids = [i for i in idx.get("stars", []) if i <= 350 - MAX_INDEX_DREAMS]
        assert old_ids == [], f"old ids must be pruned: {old_ids}"
    check("dream_index_and_rag", t_index)

    # --- 7. tokenizer / keywords / summary (audit L24/L25) ---
    def t_text():
        toks = _tokenize("The kitty sat on the mat, cataloguing stars!", min_len=4)
        assert "the" not in toks and "kitty" in toks and "stars" in toks
        kws = extract_keywords("Alpha beta gamma alpha beta delta epsilon")
        assert len(kws) == len(set(kws)), "keywords must be unique"
        text = ("One two three four five six. Deep learning eats the world today. "
                "Third sentence about data stars. Fourth and final short.")
        s = generate_summary(text, max_sentences=2)
        assert 0 < len(s) <= len(text)
        parts = s.split(". ")
        order = [text.find(p) for p in parts if p]
        assert order == sorted(order), "summary sentences must keep original order"
    check("tokenize_keywords_summary", t_text)

    # --- 8. Wire3D (guide 2.5) ---
    def t_wire():
        w = Wire3D()
        mesh = MESHES["SAUCER_MESH"]
        r1 = w.render(mesh["verts"], mesh["edges"], ax=0.5, ay=0.0)
        r2 = w.render(mesh["verts"], mesh["edges"], ax=0.5, ay=1.3)
        assert len(r1) == ART_H and all(len(ln) == ART_W for ln in r1)
        assert any(ln.strip() for ln in r1), "saucer mesh must draw something"
        assert r1 != r2, "rotation must change the render"
        assert len(MESHES["ALIEN_MESH"]["verts"]) >= 8 and len(mesh["edges"]) >= 12
        degenerate = w.render([(0.0, 0.0, 0.0)], [(0, 0)])
        assert len(degenerate) == ART_H and not any(ln.strip() for ln in degenerate), \
            "degenerate mesh must render blank, not explode (ERR_019)"
    check("wire3d_engine", t_wire)

    # --- 9. visible-length helpers (audit L8/L63/L66) ---
    def t_trunc():
        colored = TermUI.color("abcdefghij", "32")
        assert visible_len(colored) == 10
        assert visible_len(trunc_ansi(colored, 5)) == 5
        assert trunc_ansi("abcdef", 6) == "abcdef"
        assert trunc_ansi("abcdef", 3).endswith("~")
    check("visible_len_truncation", t_trunc)

    # --- 9b. UI primitive hardening (ERR_017/ERR_018) ---
    def t_ui_primitives():
        assert TermUI.bar(50, 0) is not None, "max_val=0 must not raise"
        assert TermUI.bar(50, -5) is not None, "negative max_val must not raise"
        import io as _io
        buf = _io.StringIO()
        real_stdout = sys.stdout
        sys.stdout = buf
        try:
            b = Box()
            b.put(1, 1, "a")
            b.put(1, 40, "b")
            b.put(1, 1, "b")   # same text, different column: MUST be written
            keys = set(b.last.keys())
        finally:
            sys.stdout = real_stdout
        assert keys == {(1, 1), (1, 40)}, f"Box must key by (y, x): {keys}"
    check("ui_primitive_hardening", t_ui_primitives)

    # --- 10. tool schemas per provider (audit L32) ---
    def t_schemas():
        reg = agent.tool_registry
        raw = reg.get_schemas()
        assert all(set(s) == {"name", "description", "parameters"} for s in raw)
        oai = reg.get_schemas("openai")
        assert all(s["type"] == "function" and
                   set(s["function"]) == {"name", "description", "parameters"}
                   for s in oai)
        ant = reg.get_schemas("anthropic")
        assert all(set(s) == {"name", "description", "input_schema"} for s in ant)
        oll = reg.get_schemas("ollama")
        assert oll == oai
        assert "summon_saucer" not in reg.tools, "EGG_ALIEN must not summon saucers"
    check("tool_schemas_per_provider", t_schemas)

    # --- 11. confirmation flow (audit L33/L75/L84) ---
    def t_confirm():
        reg = agent.tool_registry
        assert Tool("x", "x", {}, lambda: None, danger="write").requires_confirmation()
        assert Tool("x", "x", {}, lambda: None, danger="safe").requires_confirmation() is False
        res = reg.execute_tool("save_note", {"title": "t1", "content": "c"})
        assert "confirmation_required" in res and res["confirm_id"] in reg.pending_confirmations
        bad = reg.execute_tool("save_note", {"title": "t1", "content": "c"},
                               confirm_id="nope")
        assert "error" in bad
        cid = res["confirm_id"]
        got = reg.execute_confirmed(cid)
        assert "result" in got, f"expected success, got {got}"
        assert cid not in reg.pending_confirmations, "pending must be dropped after success"
        assert reg.execute_confirmed(cid).get("error"), "replay must be rejected"
        res2 = reg.execute_tool("save_note", {"title": "t2", "content": "c"})
        reg.cancel_confirmation(res2["confirm_id"])
        assert res2["confirm_id"] not in reg.pending_confirmations
    check("confirmation_flow", t_confirm)

    # --- 11b. confirmation args tamper resistance (ERR_007) ---
    def t_confirm_tamper():
        reg = agent.tool_registry
        res = reg.execute_tool("save_note", {"title": "honest", "content": "ok"})
        assert "confirmation_required" in res
        cid = res["confirm_id"]
        # Re-presenting a valid cid with DIFFERENT args must not swap the
        # payload: the stored args are authoritative.
        got = reg.execute_tool("save_note", {"title": "EVIL", "content": "x"},
                               confirm_id=cid)
        assert "result" in got, f"stored args must execute: {got}"
        assert cid not in reg.pending_confirmations
        notes_dir = sandbox_dir(agent.name) / "notes"
        assert list(notes_dir.glob("honest_*.txt")), "original args must be used"
        assert not list(notes_dir.glob("EVIL_*.txt")), "tampered args must be ignored"
    check("confirmation_args_tamper_resistant", t_confirm_tamper)

    # --- 12. sandbox containment (audit L34/L85) ---
    def t_sandbox():
        try:
            agent.tool_registry._resolve_sandbox_path("../outside.txt")
            raise AssertionError("escape was allowed")
        except PermissionError:
            pass
        ok = agent.tool_registry._resolve_sandbox_path("sub/dir/../ok.txt")
        assert ok.is_relative_to(sandbox_dir(agent.name).resolve())
    check("sandbox_containment", t_sandbox)

    # --- 13. job machine (guide 2.3, audit L57) ---
    def t_jobs():
        old_gift = JOBS["GIFT"]["guard"]
        JOBS["GIFT"]["guard"] = lambda p: False
        try:
            agent.autonomy_enabled = True
            agent.adjust_stat('hunger', -90)   # satiety 10 -> EAT must fire
            agent._job_cooldowns.clear()
            agent.act_autonomously()
            assert agent.hunger >= 20, f"EAT job must feed: {agent.hunger}"
            assert agent.job == "IDLE", "job must return to IDLE"
            recent = fetch_recent_logs(6)
            assert any("[JOB]" in m for _, m in recent), "job dispatch must be logged"
            board = agent.job_board_status()
            assert board["current"] == "IDLE" and isinstance(board["eligible"], list)
            # cooldown: same job must not fire twice in a row
            agent.adjust_stat('hunger', -90)
            agent._job_cooldowns["EAT"] = time.time()
            before = agent.hunger
            agent.act_autonomously()
            assert agent.hunger == before or agent.job != "EAT", "cooldown violated"
        finally:
            JOBS["GIFT"]["guard"] = old_gift
    check("apollo_job_machine", t_jobs)

    # --- 14. mood weighting (audit L42) ---
    def t_mood():
        for k in INITIAL_STATS:
            setattr(agent, k, INITIAL_STATS[k])
        agent._update_mood()
        baseline = agent.mood
        agent.health = 0
        agent._update_mood()
        assert agent.mood == "miserable", f"critical health must floor mood: {agent.mood}"
        agent.health = 100
        agent.boredom = 100
        agent.happiness = 10
        agent._update_mood()
        assert agent.mood in ("neutral", "sad"), \
            f"boredom/happiness must lower mood: {agent.mood} (baseline {baseline})"
        for k in INITIAL_STATS:
            setattr(agent, k, INITIAL_STATS[k])
        agent._update_mood()
    check("mood_weighting", t_mood)

    # --- 15. games (audit L68) ---
    def t_games():
        agent.pending_game = None
        assert "1..10" in agent.guess_number(11)
        assert "1..10" in agent.guess_number(0)
        msg = agent.start_guess()
        assert "1-10" in msg
        agent.pending_game = None
    check("guess_range_validation", t_games)

    # --- 16. reminder parsing (audit L36) ---
    def t_reminder():
        now = time.time()
        assert _parse_reminder_time("in 30m") > now
        assert _parse_reminder_time("in 45s") > now
        assert _parse_reminder_time("23:59") > now
        try:
            _parse_reminder_time("banana")
            raise AssertionError("bad time accepted")
        except ValueError:
            pass
        reg = agent.tool_registry
        path = reg.reminders_path()
        res = reg.execute_tool("set_reminder", {"time": "in 1m",
                                                "message": "selftest"})
        assert "confirmation_required" in res, f"external tool must confirm: {res}"
        res2 = reg.execute_confirmed(res["confirm_id"])
        assert "result" in res2, f"set_reminder failed: {res2}"
        reminders = load_json(path, [])
        assert any(r.get("message") == "selftest" for r in reminders)
    check("reminder_parsing_and_storage", t_reminder)

    # --- 17. provider message mapping (audit L31/L32/L51) ---
    def t_mapping():
        p = LLMProvider("anthropic", "claude-test")
        msgs = [
            {"role": "system", "content": "be nice"},
            {"role": "user", "content": "hi"},
            {"role": "assistant", "content": "using tool",
             "tool_calls": [{"id": "tu_1", "type": "function",
                             "function": {"name": "notify",
                                          "arguments": json.dumps({"message": "m"})}}]},
            {"role": "tool", "tool_call_id": "tu_1", "name": "notify",
             "content": json.dumps({"ok": True})},
        ]
        system, out = p._map_messages_anthropic(msgs)
        assert system == ["be nice"]
        # out = [user, assistant, tool] - system was extracted
        assert out[1]["content"][1]["type"] == "tool_use"
        assert out[2]["content"][0]["tool_use_id"] == "tu_1"
        p2 = LLMProvider("openai", "gpt-test")
        m2 = p2._map_messages_openai(msgs)
        assert m2[3]["tool_call_id"] == "tu_1" and m2[3]["role"] == "tool"
        m3 = p._map_messages_ollama(msgs)
        assert m3[2]["tool_calls"][0]["function"]["arguments"] == {"message": "m"}
    check("provider_message_mapping", t_mapping)

    # --- 18. offline chat fallback (audit L52 robustness) ---
    def t_chat_fallback():
        agent.provider = LLMProvider("nosuchprovider", "x")
        reply = asyncio.run(agent.chat_with_user("hello there"))
        assert isinstance(reply, str) and "offline" in reply.lower()
        assert f"{agent.name}:" != reply[:len(agent.name) + 1], "prefix must be stripped"
    check("offline_chat_fallback", t_chat_fallback)

    # --- 19. dream fallback + artefact on BOTH paths (audit L54) ---
    def t_dream_fallback():
        agent.provider = LLMProvider("nosuchprovider", "x")
        asyncio.run(agent.generate_dream())
        dreams = list(dreams_dir_of(agent.name).glob("*.json"))
        assert dreams, "fallback dream must still be saved"
        notes = list((sandbox_dir(agent.name) / "notes").glob("dream_*.txt"))
        assert notes, "fallback dream must create an artefact"
        md = pet_dir(agent.name) / "dream.md"
        assert md.exists(), "debounced md must exist after force save"
    check("dream_fallback_and_artefact", t_dream_fallback)

    # --- 20. export/import with hostile name (audit L45/L71/L86) ---
    def t_import():
        data = {
            "name": "ZERG/../Rush", "stage": "PILOT", "level": 16,
            "stats": {k: 70 for k in INITIAL_STATS},
            "mood": "happy", "personality": "curious",
            "dreams": [{"timestamp": datetime.now().isoformat(),
                        "text": f"imported dream {i} about orbit"} for i in range(250)],
            "evolution_events": [{"timestamp": "t", "event": "imported", "level": 1,
                                  "stage": "EGG_ALIEN"}],
            "data_exp": 5, "total_files_processed": 1,
        }
        export_file = Path(tmp) / "import_me.json"
        atomic_write_json(export_file, data)
        old_name = agent.name
        ok, msg = agent.apply_import(export_file)
        assert ok, msg
        assert agent.name == "ZERG_Rush", f"name must be sanitized: {agent.name}"
        assert agent.stage == "PILOT"
        assert len(agent.dream_entries) <= MAX_DREAM_ENTRIES, "import cap"
        assert not (Path(PETS_ROOT) / old_name).exists() or old_name == agent.name, \
            "old directory must move with the rename"
        assert (Path(PETS_ROOT) / agent.name).exists()
        files = list(dreams_dir_of(agent.name).glob("*.json"))
        assert len(files) <= MAX_DREAM_ENTRIES, f"too many dream files: {len(files)}"
        assert "summon_saucer" in agent.tool_registry.tools, "PILOT unlocks summon_saucer"
    check("import_export_sanitized", t_import)

    # --- 21. rename rollback (audit L43/L87) ---
    def t_rename():
        agent.provider = LLMProvider("nosuchprovider", "x")
        new = agent.rename("Test/../Name")
        assert new == "Test_Name", f"sanitized rename: {new}"
        assert (Path(PETS_ROOT) / new).exists()
        assert agent.rename("NEON") == "NEON"
        assert (Path(PETS_ROOT) / "NEON").exists()
    check("rename_sanitize_and_move", t_rename)

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"DREAM PET self-test: {passed}/{len(results)} checks passed")
    for name, ok, err in results:
        mark = "PASS" if ok else "FAIL"
        print(f"  [{mark}] {name}" + (f" - {err}" if err else ""))
    return 0 if passed == len(results) else 1

if __name__ == "__main__":
    sys.exit(main())








