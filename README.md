# Local MCP SQLite Notes Server

An autonomous, stateful tool suite that securely bridges a Large Language Model (Claude Desktop) with an isolated, local SQLite data store utilizing Anthropic’s **Model Context Protocol (MCP)**. 

Instead of operating as a standard sandboxed chatbot, this architecture transforms the LLM into a stateful agent capable of executing secure CRUD operations directly on your local machine over standard I/O (STDIO).

---

## 🏗️ Architecture Overview

The application is built using a clean, decoupled three-tier system:

┌──────────────────┐       MCP Protocol       ┌─────────────────┐       Python API       ┌────────────────────┐│  Claude Desktop  │ ───────────────────────> │    server.py    │ ─────────────────────> │ sqlite_connector.py││     (Client)     │ <─────────────────────── │ (FastMCP Server)│ <───────────────────── │ (Database Engine)  │└──────────────────┘     JSON-RPC over STDIO  └─────────────────┘       Native Methods   └────────────────────┘
. **The Client (Claude Desktop):** The runtime environment that acts as the user interface and orchestration brain. It interprets natural language prompts and automatically parses available tool schemas.
2. **The MCP Server (`server.py`):** Built with the high-level **FastMCP SDK**. This layer leverages Python reflection (type hints and docstrings) to dynamically auto-generate the JSON-RPC schemas required by the protocol, serving as a translation layer.
3. **The Storage Engine (`sqlite_connector.py`):** A serverless, thread-optimized SQLite relational database module handling parameterized queries to protect against data mutation risks.

---

## 🛠️ Features & Tools Exposed to AI

The MCP server exposes a rich set of database primitives directly to Claude:
* 📥 `create_note(title, content, tags)` - Inserts and commits a new record into the relational schema.
* 🔍 `search_notes(query)` - Leverages SQL wildcard filters (`LIKE`) to execute text queries across note bodies and titles.
* 📄 `get_note(note_id)` - Pulls detailed historical metadata for a single specific index record.
* 📋 `list_all_notes(limit)` - Streams the latest database indices sorted chronologically.

---

## ⚡ Technical Challenges Overcame

* **Cross-Thread Synchronization:** FastMCP acts as an asynchronous network runner operating across multi-threaded workers. This initially caused execution collisions with SQLite's default single-thread safety locks. Resolved by introducing thread-concurrency flags (`check_same_thread=False`) to safely enable cross-thread data streaming.
* **Environment Isolation & Path Resolution:** Desktop wrapper applications do not inherit active terminal shell configurations (`.zshrc` / `pyenv` shims). Mitigated by abstracting system execution paths and anchoring configuration dependencies exclusively inside an isolated environment.

---

## Getting Started

### Prerequisites
* macOS / Windows / Linux
* **Python 3.10+**
* [Claude Desktop App](https://claude.ai)

### 1. Project Setup
Clone this repository locally, navigate inside, and construct a virtual environment workspace using `uv` (or your preferred environment manager):

```bash
# Create local virtual environment
uv venv

# Install necessary MCP and runtime frameworks
uv pip install mcp fastmcp
```

### 2. Configure Claude Desktop
To permanently hook your database up to Claude Desktop, open your local environment configuration file:

* **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
* **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

Populate the configuration with the explicit path setup mapping directly to your username and project directories:

```json
{
  "mcpServers": {
    "sqlite-notes": {
      "command": "/Users/YOUR_MAC_USERNAME/Documents/mcp_sqlite_notes/.venv/bin/fastmcp",
      "args": [
        "run",
        "/Users/YOUR_MAC_USERNAME/Documents/mcp_sqlite_notes/server.py"
      ],
      "env": {
        "PATH": "/Users/YOUR_MAC_USERNAME/.pyenv/shims:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
        "PYTHONPATH": "/Users/YOUR_MAC_USERNAME/Documents/mcp_sqlite_notes"
      }
    }
  }
}
```
*(Make sure to perform a hard restart on Claude Desktop using `Cmd + Q` after saving).*

---

## 🔮 Use Cases & Application Scope
* **Contextual Memory Retrieval:** Ask Claude to analyze a multi-page document, distill key actions, and record them directly to disk.
* **Semantic Search Base:** Query the AI months later to process and trace concepts across disparate logged items safely stored on local hardware.
