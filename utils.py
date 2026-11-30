"""Shared helpers used by every module."""
import csv
import os

# Folder that holds the CSV files (the 'data' folder next to this file).
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load_csv(filename):
    """Read a CSV file from the data folder and return a list of dictionaries.

    Each row becomes a dict whose keys are the column headers, e.g.
    {'Location A': 'Main Gate', 'Location B': 'Administration', 'Distance (m)': '150'}
    'utf-8-sig' removes the invisible marker Excel adds at the start of the file.
    """
    path = os.path.join(DATA_DIR, filename)
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def split_list(text):
    """Turn 'CS104, CS103' into ['CS104', 'CS103'] and 'None' or '' into []."""
    text = text.strip()
    if text == "" or text.lower() == "none":
        return []
    return [item.strip() for item in text.split(",")]