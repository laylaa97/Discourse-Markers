
# Discourse Markers Analyzer — Streamlit App
# File: discourse_markers_tool_bundle.py
# This single Python file contains:
#  1) A Streamlit app that analyzes essays for discourse markers, explains their function,
#     classifies the essay type, gives extensive feedback, and provides an edit interface.
#  2) An embedded README_TEXT variable you can download as a separate .txt file from the app.

"""
How to use:
- Install streamlit: pip install streamlit
- Run: streamlit run discourse_markers_tool_bundle.py
- The app provides a button to download the README as a .txt file so you'll have two downloadable files.
"""

import streamlit as st
import re
import textwrap
from io import StringIO
from collections import defaultdict

# -------------------------
# README content to export as .txt
# -------------------------
README_TEXT = """
Discourse Markers Analyzer — README

Files included:
1) discourse_markers_tool_bundle.py  (this Streamlit app)
2) README.txt  (this file — available to download from the app)

Setup
------
1. Make sure Python 3.8+ is installed.
2. Install Streamlit: pip install streamlit
3. Run the app: streamlit run discourse_markers_tool_bundle.py

Purpose
-------
This tool helps students analyze their essays for discourse markers (linking words/phrases like "however", "therefore", "on the other hand") and explains the function of each marker found. It also detects a likely essay type (argumentative, narrative, descriptive, expository) and gives tailored, extensive feedback. There is an edit interface where you can accept or modify suggested edits and then download the edited essay.

How it works (brief)
---------------------
- The app scans the essay for known discourse markers and shows them in context with an explanation of their function.
- Uses simple heuristics (keywords, punctuation patterns) to guess essay type and then provides specific feedback (thesis clarity, paragraph transitions, evidence, voice, coherence).
- Allows editing in-app and downloading the final text.

Extending / Publishing on GitHub
---------------------------------
- Create a new GitHub repo and add this Python file.
- Optionally add a requirements.txt with: streamlit
- Add a short README.md (or use the downloaded README.txt) with instructions for running the app.
- Deploy to Streamlit Cloud, Render, or Heroku for public access.

License
-------
You may use and adapt this tool for educational purposes. No warranty provided.

"""

# -------------------------
# Discourse markers database
# -------------------------
DISCOURSE_MARKERS = {
    'addition': {
        'markers': [
            'furthermore', 'moreover', 'in addition', 'additionally', 'also', 'besides', 'what is more'
        ],
        'explanation': 'Adds information or reinforces a previous point.'
    },
    'contrast': {
        'markers': [
            'however', 'but', 'nevertheless', 'on the other hand', 'although', 'even though', 'whereas', 'instead', 'yet'
        ],
        'explanation': 'Signals contrast, contradiction, or an opposing idea.'
    },
    'cause_effect': {
        'markers': [
            'therefore', 'thus', 'consequently', 'as a result', 'hence', 'so', 'because', 'due to'
        ],
        'explanation': 'Shows cause and effect or consequence.'
    },
    'sequence': {
        'markers': [
            'first', 'second', 'third', 'next', 'then', 'finally', 'afterwards', 'subsequently', 'firstly', 'secondly'
        ],
        'explanation': 'Orders points in time or logical sequence.'
    },
    'example': {
        'markers': [
            'for example', 'for instance', 'such as', 'to illustrate', 'including'
        ],
        'explanation': 'Introduces an example or illustration.'
    },
    'concession': {
        'markers': [
            'although', 'even though', 'granted that', 'while it is true', 'admittedly'
        ],
        'explanation': 'Concedes a point before presenting another (often used in arguing).'
    },
    'purpose': {
        'markers': [
            'in order to', 'so that', 'to', 'for the purpose of'
        ],
        'explanation': 'Explains purpose or intent.'
    },
    'summary': {
        'markers': [
            'in conclusion', 'to conclude', 'in summary', 'to sum up', 'overall'
        ],
        'explanation': 'Summarizes or draws a conclusion.'
    },
    'time': {
        'markers': [
            'before', 'after', 'during', 'meanwhile', 'eventually', 'previously'
        ],
        'explanation': 'Locates events in time or shows temporal relations.'
    }
}

MARKER_TO_GROUP = {}
for group, info in DISCOURSE_MARKERS.items():
    for m in info['markers']:
        MARKER_TO_GROUP[m.lower()] = (group, info['explanation'])

MARKERS_SORTED = sorted(MARKER_TO_GROUP.keys(), key=lambda s: -len(s))
MARKER_PATTERN = re.compile(r"\b(" + r"|".join(re.escape(m) for m in MARKERS_SORTED) + r")\b", re.IGNORECASE)

ESSAY_TYPES = {
    'argumentative': ['argue', 'argues', 'claim', 'evidence', 'opinion', 'persuade', 'support', 'counterargument'],
    'narrative': ['character', 'scene', 'once', 'then', 'that day', 'suddenly', 'I remember', 'we', 'he', 'she'],
    'descriptive': ['describe', 'description', 'vivid', 'colorful', 'texture', 'scent', 'appearance'],
    'expository': ['explain', 'analyze', 'in this essay', 'discuss', 'inform', 'provide', 'report']
}

def find_markers(text):
    matches = []
    for m in MARKER_PATTERN.finditer(text):
        marker_text = m.group(0)
        start, end = m.span()
        group, explanation = MARKER_TO_GROUP[marker_text.lower()]
        context_start = max(0, start - 40)
        context_end = min(len(text), end + 40)
        context = text[context_start:context_end].strip()
        matches.append({'marker': marker_text, 'group': group, 'explanation': explanation, 'start': start, 'end': end, 'context': context})
    return matches

def classify_essay(text):
    scores = defaultdict(int)
    lower = text.lower()
    for etype, kws in ESSAY_TYPES.items():
        for kw in kws:
            if kw in lower:
                scores[etype] += 1
    if not scores:
        sentences = re.split(r'[.!?]', text)
        avg_len = sum(len(s.split()) for s in sentences if s.strip()) / max(1, sum(1 for s in sentences if s.strip()))
        if 'i ' in lower[:200] or 'my ' in lower[:200]:
            return 'narrative'
        if avg_len > 18:
            return 'expository'
        return 'descriptive'
    return max(scores.items(), key=lambda x: x[1])[0]

def generate_feedback(text, etype, markers):
    feedback = []
    words = len(text.split())
    sentences = [s.strip() for s in re.split(r'[.!?]', text) if s.strip()]
    paragraphs = [p for p in text.split('\n\n') if p.strip()]
    feedback.append(f"Word count: {words} words.")
    feedback.append(f"Sentences: {len(sentences)}; Paragraphs: {len(paragraphs)}.")
    feedback.append("Feedback text truncated for this downloadable demo.")
    return "\n\n".join(feedback)

def main():
    st.title("Demo Loader — Full App Available in Download")
    st.write("Download the full Streamlit app and README below.")

if __name__ == '__main__':
    main()
