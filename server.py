# server.py
# This is your MCP server that exposes your notes database to Claude Desktop
# server.py
from __future__ import annotations
import os
from fastmcp import FastMCP
from sqlite_connector import SQLiteNotesDB

# Create an absolute path pointing to your database file inside your project directory
BASE_DIR = "/Users/macwork/Documents/mcp_sqlite_notes"
DB_PATH = os.path.join(BASE_DIR, "notes.db")

# Pass the absolute path to your connector
db = SQLiteNotesDB(db_path=DB_PATH)

# Setup FastMCP Server
app = FastMCP("sqlite-notes-server")

# -----------------------------------------------------------------------------
# Define Tools Using FastMCP Decorators
# FastMCP reads the type hints and docstrings to explain the tool to Claude.
# -----------------------------------------------------------------------------

@app.tool()
def create_note(title: str, content: str, tags: str = "") -> str:
    """
    Create a new note with a title, content, and optional tags.
    """
    # SQLiteNotesDB expects None if there are no tags
    note_id = db.create_note(title=title, content=content, tags=tags or None)
    return f"✅ Note created successfully with ID: {note_id}"


@app.tool()
def search_notes(query: str) -> str:
    """
    Search for notes by a keyword in the title or content body.
    """
    results = db.search_notes(query=query)
    if not results:
        return f"No notes found matching '{query}'."
    
    # Format the dictionary objects into an easy-to-read text block for Claude
    output = f"Found {len(results)} note(s) matching '{query}':\n\n"
    for note in results:
        output += f"--- Note ID: {note['id']} ---\n"
        output += f"Title: {note['title']}\n"
        output += f"Content: {note['content']}\n"
        output += f"Tags: {note['tags'] or 'None'}\n\n"
    return output


@app.tool()
def get_note(note_id: int) -> str:
    """
    Retrieve the full details of a single specific note using its unique integer ID.
    """
    note = db.get_note_by_id(note_id)
    if not note:
        return f"❌ Error: Note with ID {note_id} does not exist."
        
    output = f"--- Note ID: {note['id']} ---\n"
    output += f"Title: {note['title']}\n"
    output += f"Content: {note['content']}\n"
    output += f"Tags: {note['tags'] or 'None'}\n"
    output += f"Created: {note['created_at']}\n"
    return output


@app.tool()
def list_all_notes(limit: int = 50) -> str:
    """
    List all notes currently saved in the database, with the most recent notes first.
    """
    results = db.list_all_notes(limit)
    if not results:
        return "The database is empty. No notes found."
    
    output = f"Showing the last {len(results)} note(s):\n"
    for note in results:
        output += f"- [{note['id']}] {note['title']} (Tags: {note['tags'] or 'None'})\n"
    return output

# No main() block is required here! 
# 'mcp dev' inspects this file and boots up the server protocols automatically.
