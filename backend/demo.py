"""Short-lived, process-local demo databases. Never copy the real database."""
import secrets
import sqlite3
from threading import Lock, Timer
from pathlib import Path

import pandas as pd
from fastapi import HTTPException

from database import (demo_uri, initialize_database, create_admin,
                      register_student_account, save_student_assessment)
from ml.predict_student import predict_student
from ml.counselling_recommendations import generate_recommendations

TTL = 1800
_lock = Lock()
_sessions = {}
_template = None


def _seed():
    create_admin("Demo Administrator", "admin@example.com", "disabled")
    names = ("Aanya Shah", "Kabir Sen", "Nisha Rai", "Ravi Jain", "Meera Das",
             "Ishaan Roy", "Naina Kapoor", "Zoya Ali", "Dev Patel", "Arjun Rao",
             "Maya Sethi", "Aditya Gupta", "Sana Khan", "Aditi Bose", "Varun Shah",
             "Neha Joshi", "Kiran Kumar", "Anika Verma", "Rohan Iyer", "Tara Singh",
             "Riya Nair", "Sahil Rao", "Diya Mehta", "Anil Jain", "Isha Das")
    courses = ("Computer Science", "Economics", "Mathematics", "Physics")
    for i, name in enumerate(names, 1):
        register_student_account(name, f"DEMO{i:03}", courses[(i-1) % 4],
                                 f"student{i}@example.com", "disabled")
    path = Path(__file__).parent / "dataset/processed/early_warning_dataset.csv"
    rows = pd.read_csv(path, nrows=12).drop(columns="Target")
    for i, data in enumerate(rows.to_dict("records"), 1):
        result = predict_student(data)
        save_student_assessment(i, result["predicted_outcome"],
                                result["class_probabilities"]["Dropout"], result, data,
                                generate_recommendations(data, result))


def _open(key):
    uri = f"file:{key}?mode=memory&cache=shared"
    return uri, sqlite3.connect(uri, uri=True, check_same_thread=False)


def start():
    global _template
    with _lock:
        if len(_sessions) >= 128:
            raise HTTPException(429, "All demo sessions are busy. Try again later.")
        if _template is None:
            uri, keeper = _open("demo_template")
            token = demo_uri.set(uri)
            try:
                initialize_database()
                _seed()
                _template = keeper
            except Exception:
                keeper.close()
                raise
            finally:
                demo_uri.reset(token)
        key = secrets.token_hex(24)
        uri, keeper = _open(key)
        _template.backup(keeper)
        timer = Timer(TTL, end, args=(key,))
        timer.daemon = True
        _sessions[key] = (uri, keeper, timer)
        timer.start()
        return key


def resolve(key):
    with _lock:
        if key not in _sessions:
            raise HTTPException(401, "Demo expired. Start a new demo.")
        return _sessions[key][0]


def end(key):
    with _lock:
        session = _sessions.pop(key, None)
        if session:
            _, keeper, timer = session
            timer.cancel()
            keeper.close()
