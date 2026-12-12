# database.py
# Author: Berk Enul
# Course: CIS 117 - Fall 2026
# Assignment: Final Project - Vocabulary Quest
#
# Database functions (sqlite)

import sqlite3

DB_NAME = "vocab_quest.db"


def create_tables():
    """creates the tables"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # sessions table
    cur.execute("""CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    language TEXT,
                    topic TEXT,
                    date TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # words table
    cur.execute("""CREATE TABLE IF NOT EXISTS words (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    word TEXT,
                    translation TEXT,
                    sentence TEXT,
                    sentence_translation TEXT)""")

    # scores table
    cur.execute("""CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    score INTEGER,
                    total INTEGER,
                    date TEXT DEFAULT CURRENT_TIMESTAMP)""")

    conn.commit()
    conn.close()


def save_session(language, topic, words):
    """saves language, topic and words, returns the session id"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("INSERT INTO sessions (language, topic) VALUES (?, ?)",
                (language, topic))
    session_id = cur.lastrowid

    for w in words:
        cur.execute("""INSERT INTO words
                       (session_id, word, translation, sentence, sentence_translation)
                       VALUES (?, ?, ?, ?, ?)""",
                    (session_id, w["word"], w["translation"],
                     w["sentence"], w["sentence_translation"]))

    conn.commit()
    conn.close()
    return session_id


def save_score(session_id, score, total):
    """saves the score"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO scores (session_id, score, total) VALUES (?, ?, ?)",
                (session_id, score, total))
    conn.commit()
    conn.close()


def get_history():
    """gets all the old sessions"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    history = []
    cur.execute("SELECT id, language, topic, date FROM sessions ORDER BY id DESC")
    sessions = cur.fetchall()

    for s in sessions:
        session_id = s[0]

        cur.execute("SELECT word, translation FROM words WHERE session_id = ?",
                    (session_id,))
        words = cur.fetchall()

        cur.execute("SELECT score, total FROM scores WHERE session_id = ?",
                    (session_id,))
        scores = cur.fetchall()

        history.append({"language": s[1],
                        "topic": s[2],
                        "date": s[3],
                        "words": words,
                        "scores": scores})

    conn.close()
    return history
