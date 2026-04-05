import sqlite3
import json
import os

DB_PATH = os.path.join("data", "bac_app.db")

def init_db():
    """Initialize the database with the schema."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Enable foreign keys
    c.execute("PRAGMA foreign_keys = ON")

    # Units Table (e.g., La Poésie, Le Théâtre)
    c.execute('''
        CREATE TABLE IF NOT EXISTS units (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT
        )
    ''')

    # Lessons Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            unit_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            type TEXT DEFAULT 'lesson', -- 'lesson' or 'summary'
            FOREIGN KEY (unit_id) REFERENCES units (id) ON DELETE CASCADE
        )
    ''')
    
    # QCM Questions Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            unit_id INTEGER NOT NULL,
            question_text TEXT NOT NULL,
            options_json TEXT NOT NULL, -- JSON list of options
            correct_answer TEXT NOT NULL,
            explanation TEXT,
            FOREIGN KEY (unit_id) REFERENCES units (id) ON DELETE CASCADE
        )
    ''')

    # Resources Table (PDFs)
    c.execute('''
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            unit_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            file_path TEXT NOT NULL,
            resource_type TEXT DEFAULT 'other', -- 'exam', 'practice', 'summary'
            FOREIGN KEY (unit_id) REFERENCES units (id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()

def get_connection():
    return sqlite3.connect(DB_PATH)

# --- CRUD Operations ---

# Units
def add_unit(name, description):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO units (name, description) VALUES (?, ?)", (name, description))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_all_units():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM units")
    units = [{"id": row[0], "name": row[1], "description": row[2]} for row in c.fetchall()]
    conn.close()
    return units

def delete_unit(unit_id):
    conn = get_connection()
    conn.execute("DELETE FROM units WHERE id = ?", (unit_id,))
    conn.commit()
    conn.close()

# Lessons
def add_lesson(unit_id, title, content, type='lesson'):
    conn = get_connection()
    conn.execute("INSERT INTO lessons (unit_id, title, content, type) VALUES (?, ?, ?, ?)", 
                 (unit_id, title, content, type))
    conn.commit()
    conn.close()

def get_lessons_by_unit(unit_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM lessons WHERE unit_id = ?", (unit_id,))
    lessons = [{"id": row[0], "unit_id": row[1], "title": row[2], "content": row[3], "type": row[4]} for row in c.fetchall()]
    conn.close()
    return lessons

def delete_lesson(lesson_id):
    conn = get_connection()
    conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
    conn.commit()
    conn.close()

# QCM
def add_question(unit_id, question_text, options_list, correct_answer, explanation):
    conn = get_connection()
    options_json = json.dumps(options_list)
    conn.execute("INSERT INTO questions (unit_id, question_text, options_json, correct_answer, explanation) VALUES (?, ?, ?, ?, ?)", 
                 (unit_id, question_text, options_json, correct_answer, explanation))
    conn.commit()
    conn.close()

def get_questions_by_unit(unit_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM questions WHERE unit_id = ?", (unit_id,))
    questions = []
    for row in c.fetchall():
        questions.append({
            "id": row[0],
            "unit_id": row[1],
            "question_text": row[2],
            "options": json.loads(row[3]),
            "correct_answer": row[4],
            "explanation": row[5]
        })
    conn.close()
    return questions

def delete_question(question_id):
    conn = get_connection()
    conn.execute("DELETE FROM questions WHERE id = ?", (question_id,))
    conn.commit()
    conn.close()

# Resources (PDFs)
def add_resource(unit_id, title, file_path, resource_type):
    conn = get_connection()
    conn.execute("INSERT INTO resources (unit_id, title, file_path, resource_type) VALUES (?, ?, ?, ?)", 
                 (unit_id, title, file_path, resource_type))
    conn.commit()
    conn.close()

def get_resources_by_unit(unit_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM resources WHERE unit_id = ?", (unit_id,))
    resources = [{"id": row[0], "unit_id": row[1], "title": row[2], "file_path": row[3], "type": row[4]} for row in c.fetchall()]
    conn.close()
    return resources

def delete_resource(resource_id):
    conn = get_connection()
    conn.execute("DELETE FROM resources WHERE id = ?", (resource_id,))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
