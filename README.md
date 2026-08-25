# DREAM PET v4.3.0 - UNDER DEVELOPMENT AND TESTING
```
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
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
```
                                                  
Dream Pet is an advanced, terminal-based virtual pet simulator and autonomous agent framework. It combines classic Tamagotchi-style gameplay with a Self-Recursive Mind, Real-World Agent capabilities, a Knowledge Pipeline, and Natural Language Processing (NLP) tool calling. The application runs entirely in the terminal with a locked, fluid Text User Interface (TUI) that updates in real-time without screen flickering.

---

## Features

*   **Locked Menu TUI**: A fluid, non-flickering terminal interface featuring a locked ASCII logo and real-time pet visualizer.
*   **NLP Tool Calling**: Chat with your pet naturally using `/chat`. The pet can understand requests and autonomously execute tools (like checking the time, saving notes, or fetching the weather) via LLM function calling.
*   **Pet Lifecycle**: Watch your pet grow from an Egg to a Mythic entity through 8 distinct evolution stages, represented by unique ASCII art.
*   **Knowledge Pipeline**: Drop text and PDF files into the `DATASET` folder. The pet will autonomously process them, extract keywords, generate summaries, and use them for Retrieval-Augmented Generation (RAG) in its dreams.
*   **Reflection & Dreams**: The pet continuously generates contextual thoughts and poetic dream entries based on its current stats, mood, and acquired knowledge.
*   **Sandbox Environment**: The pet operates within a secure sandbox directory, capable of reading, writing, and managing its own notes and files.
*   **Multi-Provider LLM Support**: Compatible with Ollama (default), OpenAI, and Anthropic.

---

## Installation

### Prerequisites
*   Python 3.8+
*   An LLM provider running locally or remotely (e.g., [Ollama](https://ollama.com/))

## 1. Download the Dreampet.py file:

Download and place the dreampet.py file in a folder on your system that you want the pet to live in.

## 2. Running the Application:

Execute the main script from your terminal:

```bash
cd /dreampet/ (The folder the dreampet.py file is in)
python3 dreampet.py
```

Upon startup, the application will initialize the SQLite database, load the pet's state, and start the background loops (ticks, dreams, autonomy). The default model is set to `qwen2.5:0.5b` for lightweight local testing via Ollama. `/model [name]`: Checks or sets the LLM model name.

---

## Configuration

Dream Pet can be configured using environment variables. If not set, sensible defaults are used.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `DREAMPET_DB_PATH` | Path to the SQLite database file. | `dreampet_state.db` |
| `DREAMPET_PETS_ROOT` | Root directory for pet save data. | `pets` |
| `DREAMPET_DATASET_PATH` | Directory for files to be processed. | `DATASET` |
| `DREAMPET_PROCESSED_PATH` | Directory for successfully processed files. | `processed` |
| `DREAMPET_PROVIDER` | The LLM provider (`ollama`, `openai`, `anthropic`). | `ollama` |
| `DREAMPET_MODEL` | The model name to use. | `qwen2.5:0.5b` |
| `DREAMPET_API_BASE` | API base URL (for custom OpenAI endpoints). | `""` |
| `DREAMPET_API_KEY` | API key (required for OpenAI/Anthropic). | `""` |
| `DREAMPET_TICK_INTERVAL` | Seconds between stat depletion ticks. | `5` |
| `DREAMPET_DREAM_INTERVAL` | Seconds between dream generation. | `60` |
| `DREAMPET_AUTONOMY_INTERVAL`| Seconds between autonomous actions. | `20` |
| `DREAMPET_REFLECT_INTERVAL` | Seconds between self-reflections. | `10` |
| `DREAMPET_AUTO_PROCESS` | Automatically process dataset files (`true`/`false`).| `true` |
| `DREAMPET_TOOL_CONFIRMATION`| Require user confirmation for destructive tools. | `true` |
| `DREAMPET_ENABLE_NETWORK_TOOLS`| Enable tools that require internet access. | `false` |

---

## Terminal Interface (TUI) Layout

The interface is divided into static, locked sections to prevent flickering:

1.  **ASCII Logo**: A static retro-cyberpunk logo.
2.  **Pet Visualizer & Stats**: Displays the current evolution stage ASCII art alongside Name, Stage, Level, Mood, and core stats (Hunger, Energy).
3.  **Event Log & Chat**: A rolling log of recent events, stat changes, tool calls, and chat history.
4.  **Pet Response**: A dedicated box showing the pet's latest thought, reply, or action result.
5.  **Menu & Input**: A quick reference of commands and the input prompt.

---

## Pet Lifecycle and Stats

The pet evolves through 8 stages based on its Level. If core stats drop to zero, the pet becomes a Ghost.

**Evolution Map:**
*   Level 1: EGG
*   Level 3: BABY
*   Level 6: CHILD
*   Level 10: TEEN
*   Level 15: ADULT
*   Level 22: ELDER
*   Level 30: CYBER
*   Level 40: MYTHIC

**Core Stats:**
*   **Hunger**: Decreases over time. Feed the pet to restore.
*   **Energy**: Decreases over time. Sleep restores it.
*   **Affection**: Decreases over time. Petting restores it.
*   **Boredom**: Increases over time. Playing reduces it.
*   **Health**: Affected by extreme hunger/energy depletion.
*   **Happiness**: Influenced by overall well-being.
*   **Intelligence/Creativity/Social/Discipline**: Skills improved through training, games, and socialization.

---

## Command Reference (/help)

Commands are entered at the input prompt at the bottom of the TUI.

### Core Actions
*   `/feed`: Feeds the pet, restoring Hunger and Happiness.
*   `/sleep`: Puts the pet to sleep, restoring Energy and Health.
*   `/play`: Plays with the pet, reducing Boredom and increasing Happiness.
*   `/pet`: Pets the pet, increasing Affection and Happiness.
*   `/train`: Trains the pet (requires Energy), increasing Intelligence and Discipline.
*   `/socialize`: Interacts with the pet, boosting Social and Happiness.
*   `/meditate`: Meditates, boosting Creativity and Happiness.
*   `/explore`: Explores the environment, yielding random stat changes.

### Mini-Games
*   `/guess [num]`: Start a number guessing game (1-10) or guess a number.
*   `/scramble [word]`: Start a word scramble game or submit an answer.
*   `/memory [seq]`: Start a memory sequence game or submit a sequence.

### Chat & Reflection
*   `/chat <text>`: Talk to your pet using natural language. The pet may use tools to fulfill requests.
*   `/reflect`: Toggles the reflection loop. When enabled, the pet generates periodic thoughts.
*   `/thought`: Force the pet to generate a single thought immediately.
*   `/dream`: Force the pet to generate a dream entry based on its stats and RAG.

### Tool & Sandbox System
*   `/tools`: Lists all available tools the pet can use.
*   `/sandbox`: Lists files currently in the pet's sandbox.
*   `/note <title> <content>`: Creates a note in the pet's sandbox (requires confirmation).
*   `/yes <confirm_id>`: Confirms a pending tool call that required user permission.
*   `/no <confirm_id>`: Cancels a pending tool call.

### Data Pipeline
*   `/data status`: Shows pending files, processed count, and Data EXP.
*   `/data process`: Manually triggers processing of one file from the DATASET folder.
*   `/data clear`: Moves all files from DATASET to a backup folder.
*   `/data summary <filename>`: Retrieves the summary of a previously processed file.

### System & Configuration
*   `/md`: Displays the `dream.md` living chronicle file.
*   `/export`: Exports the pet's state and memory to `pet_export.json`.
*   `/import`: Imports state from `pet_export.json`.
*   `/reset`: Resets the pet to an Egg (Level 1). Cannot be undone.
*   `/rename <newName>`: Renames the pet.
*   `/provider [name]`: Checks or sets the LLM provider (`ollama`, `openai`, `anthropic`).
*   `/model [name]`: Checks or sets the LLM model name.
*   `/models`: Lists available models (if the provider supports listing).
*   `/autonomy`: Toggles autonomous behavior (pet will act to fulfill its own needs).
*   `/help`: Displays the help menu.
*   `/exit`: Shuts down the application and saves state.

---

## Natural Language Processing & Tool Calling

By using the `/chat <text>` command, you bypass the rigid menu commands and speak directly to the pet's LLM core. The pet is aware of its current stats, mood, and stage.

**How it works:**
1.  Your message is wrapped in a system prompt containing the pet's state.
2.  The LLM is provided with a list of available tools (e.g., `get_local_time`, `save_note`, `fetch_weather`).
3.  If the LLM determines a tool is needed to answer your request, it returns a `tool_call` instruction.
4.  The application executes the tool securely. If a tool requires confirmation (like `write_sandbox_file`), it will pause and ask you to use `/yes <id>`.
5.  The pet will then respond naturally based on the tool's output or the conversation context.

**Example Chat Session:**
```text
> /chat What time is it?
[Tool Call] get_local_time({})
Tool result: {'time': '2024-05-20T14:30:00'}
NEON: It is currently 2:30 PM. Time for a snack!
```

---

## Knowledge Pipeline & RAG

Dream Pet features a built-in data processing pipeline to expand its knowledge.

1.  **Ingestion**: Place `.txt`, `.md`, or `.pdf` files into the `DATASET` folder.
2.  **Processing**: The pet periodically (or manually via `/data process`) reads these files. It uses extractive summarization (or an LLM if `USE_LLM_FOR_SUMMARY` is enabled) to generate a summary and extract keywords.
3.  **Storage**: Summaries and keywords are stored in the `pets/<name>/knowledge/` directory.
4.  **RAG (Retrieval-Augmented Generation)**: When the pet generates a `Dream`, it queries its knowledge base using its current mood and stats. Relevant summaries are injected into the dream prompt, allowing the pet to "dream" about the documents it has read.

---

## Autonomy & Reflection

The application runs three primary background loops to simulate a living entity:

1.  **Tick Loop**: Every few seconds, stats naturally deplete. The pet gains EXP. If stats hit zero, it may perish and become a Ghost.
2.  **Autonomy Loop**: If autonomy is enabled (`/autonomy`), the pet evaluates its needs. If a stat is critically low, it will autonomously take action (e.g., feed itself, go to sleep, or play to relieve boredom).
3.  **Dream/Reflection Loop**: The pet periodically generates internal thoughts and dream entries. These are logged, saved to files, and influence future generations via RAG, creating a continuous stream of consciousness.

# LICENSE

MIT 2026
