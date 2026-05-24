# sqlite_connector.py
# This module handles all database operations for our notes system

import sqlite3
from typing import List, Dict, Optional
from datetime import datetime

class SQLiteNotesDB:
    """
    A simple notes database using SQLite.
    
    This class manages:
    - Creating/reading/searching notes
    - All SQL operations
    - Database connection lifecycle
    """
    
    def __init__(self, db_path: str = "notes.db"):
        """
        Initialize the database connection.
        
        Args:
            db_path: Path to the SQLite database file (default: "notes.db")
                     If the file doesn't exist, SQLite creates it automatically.
        """
        # Connect to the database (or create it if it doesn't exist)
        self.connection = sqlite3.connect(db_path, check_same_thread=False)
        
        # A cursor is like a "pointer" that executes SQL commands
        self.cursor = self.connection.cursor()
        
        # Ensure the notes table exists (safe to run multiple times)
        self._create_notes_table()
    
    def _create_notes_table(self):
        """
        Create the notes table if it doesn't already exist.
        
        Table structure:
        - id: Auto-incrementing primary key
        - title: Note title (text)
        - content: Note body (text)
        - tags: Comma-separated tags (text, optional)
        - created_at: When the note was created (timestamp)
        - updated_at: When the note was last modified (timestamp)
        """
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            tags TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        self.cursor.execute(create_table_sql)
        self.connection.commit()  # Save changes to disk
    
    def create_note(self, title: str, content: str, tags: Optional[str] = None) -> int:
        """
        Create a new note in the database.
        
        Args:
            title: The note's title
            content: The note's body/content
            tags: Optional comma-separated tags (e.g., "python, tutorial")
        
        Returns:
            The ID of the newly created note
        """
        insert_sql = """
        INSERT INTO notes (title, content, tags)
        VALUES (?, ?, ?)
        """
        # The ? placeholders prevent SQL injection attacks
        self.cursor.execute(insert_sql, (title, content, tags))
        self.connection.commit()
        
        # Get the ID of the note we just created
        note_id = self.cursor.lastrowid
        return note_id
    
    def search_notes(self, query: str) -> List[Dict]:
        """
        Search for notes by keyword in title or content.
        
        Args:
            query: Search term (e.g., "python")
        
        Returns:
            List of matching notes as dictionaries
        """
        search_sql = """
        SELECT id, title, content, tags, created_at, updated_at
        FROM notes
        WHERE title LIKE ? OR content LIKE ?
        ORDER BY updated_at DESC
        """
        # % is a wildcard: "python" becomes "%python%" (matches anywhere)
        search_term = f"%{query}%"
        self.cursor.execute(search_sql, (search_term, search_term))
        
        # Convert database rows into Python dictionaries
        results = []
        for row in self.cursor.fetchall():
            results.append({
                'id': row[0],
                'title': row[1],
                'content': row[2],
                'tags': row[3],
                'created_at': row[4],
                'updated_at': row[5]
            })
        return results
    
    def get_note_by_id(self, note_id: int) -> Optional[Dict]:
        """
        Retrieve a specific note by its ID.
        
        Args:
            note_id: The note's ID number
        
        Returns:
            The note as a dictionary, or None if not found
        """
        select_sql = """
        SELECT id, title, content, tags, created_at, updated_at
        FROM notes
        WHERE id = ?
        """
        self.cursor.execute(select_sql, (note_id,))
        row = self.cursor.fetchone()
        
        if row:
            return {
                'id': row[0],
                'title': row[1],
                'content': row[2],
                'tags': row[3],
                'created_at': row[4],
                'updated_at': row[5]
            }
        return None
    
    def list_all_notes(self, limit: int = 50) -> List[Dict]:
        """
        List all notes, most recent first.
        
        Args:
            limit: Maximum number of notes to return (default 50)
        
        Returns:
            List of notes as dictionaries
        """
        list_sql = """
        SELECT id, title, content, tags, created_at, updated_at
        FROM notes
        ORDER BY updated_at DESC
        LIMIT ?
        """
        self.cursor.execute(list_sql, (limit,))
        
        results = []
        for row in self.cursor.fetchall():
            results.append({
                'id': row[0],
                'title': row[1],
                'content': row[2],
                'tags': row[3],
                'created_at': row[4],
                'updated_at': row[5]
            })
        return results
    
    def close(self):
        """
        Close the database connection.
        Always call this when you're done to free up resources.
        """
        self.cursor.close()
        self.connection.close()


# Example usage (for testing purposes)
if __name__ == "__main__":
    # This code only runs if you execute this file directly
    # (not when it's imported by other files)
    
    print("Testing SQLite Notes Database...")
    
    # Create a database instance
    db = SQLiteNotesDB()
    
    # Create a test note
    note_id = db.create_note(
        title="My First Note",
        content="This is a test note created from Python!",
        tags="test, demo"
    )
    print(f"✅ Created note with ID: {note_id}")
    
    # Search for notes
    results = db.search_notes("test")
    print(f"🔍 Found {len(results)} note(s) matching 'test':")
    for note in results:
        print(f"   - {note['title']} (ID: {note['id']})")
    
    # Get a specific note
    note = db.get_note_by_id(note_id)
    if note:
        print(f"📄 Retrieved note: {note['title']}")
        print(f"   Content: {note['content']}")
    
    # List all notes
    all_notes = db.list_all_notes()
    print(f"📋 Total notes in database: {len(all_notes)}")
    
    # Clean up
    db.close()
    print("✅ Database connection closed")