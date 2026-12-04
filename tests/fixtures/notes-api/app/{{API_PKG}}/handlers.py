from app.{{API_PKG}}.{{HELPER}} import clean_title

NOTES = {}


def create_note(note_id, title):
    NOTES[note_id] = {"title": clean_title(title)}
    return NOTES[note_id]


def get_note(note_id):
    return NOTES.get(note_id)
