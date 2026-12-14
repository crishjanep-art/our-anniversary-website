
import os
import json
import uuid

from flask import (
    Flask, render_template, abort, request,
    redirect, url_for, flash, send_from_directory
)
from werkzeug.utils import secure_filename


app = Flask(__name__)

app.secret_key = "our-love-story-local-secret-key"

# UPLOAD SETTINGS
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
PHOTO_FOLDER = os.path.join(UPLOAD_FOLDER, "photos")
VIDEO_FOLDER = os.path.join(UPLOAD_FOLDER, "videos")

DATA_FILE = os.path.join(BASE_DIR, "memories.json")

ALLOWED_PHOTOS = {"jpg", "jpeg", "png", "webp", "gif"}
ALLOWED_VIDEOS = {"mp4", "mov", "webm"}

app.config["MAX_CONTENT_LENGTH"] = 300 * 1024 * 1024

os.makedirs(PHOTO_FOLDER, exist_ok=True)
os.makedirs(VIDEO_FOLDER, exist_ok=True)


# CHAPTER DATA
chapters = {
    "beginning": {
        "number": "01",
        "title": "Our Beginning",
        "subtitle": "Every beautiful story has a beginning.",
        "description": "Let's go back to where our story started in 2022.",
        "icon": "♡"
    },
    "memories": {
        "number": "02",
        "title": "Memory Lane",
        "subtitle": "Little moments, forever memories.",
        "description": "A collection of moments I never want to forget.",
        "icon": "📷"
    },
    "reasons": {
        "number": "03",
        "title": "1,461 Reasons",
        "subtitle": "There are countless reasons to love you.",
        "description": "Here are some of the reasons I keep choosing you.  And even after all these days, I know there will always be more.",
        "icon": "♥"
    },
    "letters": {
        "number": "04",
        "title": "Open When Letters",
        "subtitle": "For every feeling and every kind of day.",
        "description": "A little piece of my heart whenever you need it.",
        "icon": "✉"
    },
    "future": {
        "number": "05",
        "title": "Our Future",
        "subtitle": "My favorite plans always include you.",
        "description": "The dreams, promises, and adventures waiting for us.",
        "icon": "∞"
    },
    "final": {
        "number": "06",
        "title": "The Final Surprise",
        "subtitle": "And this is my favorite chapter.",
        "description": "play Our Song to Unlock the New Surprise♡",
        "icon": "🎁"
    },
    "letters": {
    "number": "04",
    "title": "Open When Letters",
    "subtitle": "For every feeling and every kind of day.",
    "description": "A little piece of my heart whenever you need it.",
    "icon": "♡"
},
}


# JSON STORAGE
def load_memories():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_memories(memories):
    temp_file = DATA_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(memories, file, indent=4, ensure_ascii=False)

    os.replace(temp_file, DATA_FILE)


# FILE VALIDATION
def allowed_file(filename):
    if "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    return extension in ALLOWED_PHOTOS or extension in ALLOWED_VIDEOS


def upload_memory_file(file):
    if not file or not file.filename:
        return None

    original_name = secure_filename(file.filename)

    if not original_name or not allowed_file(original_name):
        raise ValueError("Unsupported file type.")

    extension = original_name.rsplit(".", 1)[1].lower()

    if extension in ALLOWED_PHOTOS:
        folder = PHOTO_FOLDER
        media_type = "photo"
        subfolder = "photos"
    else:
        folder = VIDEO_FOLDER
        media_type = "video"
        subfolder = "videos"

    filename = f"{uuid.uuid4().hex}.{extension}"

    file.save(os.path.join(folder, filename))

    return {
        "filename": filename,
        "media_type": media_type,
        "folder": subfolder
    }


def delete_uploaded_file(memory):
    filename = memory.get("filename")
    folder = memory.get("folder")

    if not filename or folder not in {"photos", "videos"}:
        return

    path = os.path.join(UPLOAD_FOLDER, folder, filename)

    if os.path.isfile(path):
        os.remove(path)


# HOMEPAGE
@app.route("/")
def home():
    return render_template("index.html")


# CHAPTERS PAGE
@app.route("/chapters")
def chapters_page():
    return render_template(
        "chapters.html",
        chapters=chapters
    )


# INDIVIDUAL CHAPTER PAGE
@app.route("/chapter/<slug>")
def chapter(slug):

    if slug not in chapters:
        abort(404)

    all_memories = load_memories()

    chapter_memories = [
        memory for memory in all_memories
        if memory.get("chapter_slug") == slug
    ]

    # Newest memories first
    chapter_memories.reverse()

    return render_template(
        "chapter.html",
        chapter=chapters[slug],
        slug=slug,
        memories=chapter_memories
    )


# ADD MEMORY
@app.route("/chapter/<slug>/add", methods=["POST"])
def add_memory(slug):

    if slug not in chapters:
        abort(404)

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    uploaded_file = request.files.get("media")

    if not title or not uploaded_file or not uploaded_file.filename:
        flash("Please provide a title and upload a photo or video.", "error")
        return redirect(url_for("chapter", slug=slug))

    try:
        file_data = upload_memory_file(uploaded_file)

        if not file_data:
            raise ValueError("Please select a file.")

        memories = load_memories()

        memory = {
            "id": uuid.uuid4().hex,
            "chapter_slug": slug,
            "title": title,
            "description": description,
            **file_data
        }

        memories.append(memory)
        save_memories(memories)

        flash("Your memory has been added successfully! ♡", "success")

    except ValueError as error:
        flash(str(error), "error")

    return redirect(url_for("chapter", slug=slug))


# EDIT MEMORY
@app.route("/chapter/<slug>/edit/<memory_id>", methods=["POST"])
def edit_memory(slug, memory_id):

    if slug not in chapters:
        abort(404)

    memories = load_memories()

    memory = next(
        (
            item for item in memories
            if item.get("id") == memory_id
            and item.get("chapter_slug") == slug
        ),
        None
    )

    if not memory:
        abort(404)

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    new_file = request.files.get("media")

    if not title:
        flash("Memory title cannot be empty.", "error")
        return redirect(url_for("chapter", slug=slug))

    memory["title"] = title
    memory["description"] = description

    try:
        if new_file and new_file.filename:
            new_file_data = upload_memory_file(new_file)

            if not new_file_data:
                raise ValueError("Invalid uploaded file.")

            old_memory = memory.copy()

            memory.update(new_file_data)

            delete_uploaded_file(old_memory)

        save_memories(memories)

        flash("Memory updated successfully! ♡", "success")

    except ValueError as error:
        flash(str(error), "error")

    return redirect(url_for("chapter", slug=slug))


# DELETE MEMORY
@app.route("/chapter/<slug>/delete/<memory_id>", methods=["POST"])
def delete_memory(slug, memory_id):

    if slug not in chapters:
        abort(404)

    memories = load_memories()

    memory = next(
        (
            item for item in memories
            if item.get("id") == memory_id
            and item.get("chapter_slug") == slug
        ),
        None
    )

    if not memory:
        abort(404)

    memories.remove(memory)
    save_memories(memories)

    delete_uploaded_file(memory)

    flash("Memory deleted successfully.", "success")

    return redirect(url_for("chapter", slug=slug))


# MUSIC PAGE
@app.route("/music")
def music_page():
    return render_template("music.html")


# ERROR HANDLING
@app.errorhandler(413)
def file_too_large(error):
    return "File is too large. Maximum upload size is 300 MB.", 413


if __name__ == "__main__":
    app.run(debug=True)
