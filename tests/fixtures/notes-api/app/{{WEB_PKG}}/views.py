def render_note(note):
    if note is None:
        return "<p>Note not found</p>"
    return "<h1>" + note["title"] + "</h1>"
