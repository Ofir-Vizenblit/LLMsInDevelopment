from pathlib import Path
import json
from datetime import date, timedelta
from langchain_core.tools import tool

DATA_DIR = Path(__file__).parent / "data"
COURSES_FILE = DATA_DIR / "courses.json"
ASSIGNMENTS_FILE = DATA_DIR / "assignments.json"
NOTES_FILE = DATA_DIR / "notes.json"

def _load_json(path: Path) -> list:
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_json(path: Path, data: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@tool
def get_today() -> str:
    '''returns the date today in format like this YYYY-MM-DD, use when you need the current date for deadlines'''
    return date.today().isoformat()

@tool
def get_courses() -> list:
    '''returns all courses. use when the user asks what courses exist or before adding an assignment'''
    return _load_json(COURSES_FILE)

@tool
def get_assignments(course_name: str) -> list | str:
    '''returns all assignments for a specific course, use when the user asks about tasks in a specific course'''
    courses = _load_json(COURSES_FILE)
    course_exists = False
    for c in courses:
        if c["name"] == course_name:
            course_exists = True
            break

    if not course_exists:
        return f"Course '{course_name}' does not exist"

    assignments = _load_json(ASSIGNMENTS_FILE)
    result = []
    for a in assignments:
        if a["course"] == course_name:
            result.append(a)

    if not result:
        return f"No assignments found for course {course_name}"
    return result

@tool
def get_upcoming_deadlines(days: int) -> list | str:
    '''gets upcoming assignments for the next X days, use when the user asks about close deadlines'''
    if days < 0:
        return "Error: days must be a non negative number"
    today = date.today()
    end_date = today + timedelta(days=days)
    assignments = _load_json(ASSIGNMENTS_FILE)
    upcoming = []
    for a in assignments:
        due = date.fromisoformat(a["due"])
        if today <= due <= end_date:
            upcoming.append(a)
    if not upcoming:
        return f"No upcoming deadlines in the next {days} days"
    return upcoming

@tool
def add_course(name: str, lecturer: str, credits: int) -> str:
    """Adds a new course to the courses file. Use when the user asks to add or register a new course."""
    if credits <= 0:
        return "Error: credits must be a positive number."
    try:
        courses = _load_json(COURSES_FILE)
        if any(c["name"] == name for c in courses):
            return f"Error: Course '{name}' already exists. Duplicate courses are not allowed."

        courses.append({
            "name": name,
            "lecturer": lecturer,
            "credits": credits
        })
        _save_json(COURSES_FILE, courses)
        return f"Course '{name}' added successfully."
    except Exception as e:
        return f"Error adding course: {e}"

@tool
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Adds a new assignment to a course (due_date in YYYY-MM-DD format). Use when the user asks to add a homework or assignment."""
    if weight < 0 or weight > 100:
        return "Error: weight must be between 0 and 100."

    try:
        date.fromisoformat(due_date)
    except ValueError:
        return "Error: date must be in YYYY-MM-DD format."

    try:
        courses = _load_json(COURSES_FILE)
        if not any(c["name"] == course_name for c in courses):
            return f"Error: Course '{course_name}' does not exist (exact name match required). Assignment was not added."

        assignments = _load_json(ASSIGNMENTS_FILE)
        assignments.append({
            "course": course_name,
            "title": title,
            "due": due_date,
            "weight": weight
        })
        _save_json(ASSIGNMENTS_FILE, assignments)
        return f"Assignment '{title}' added to '{course_name}'."
    except Exception as e:
        return f"Error adding assignment: {e}"
@tool
def add_note(course_name: str, note: str) -> str:
    '''adds a note to a course, use when the user wants to save a reminder or comment for a specific course'''
    notes = _load_json(NOTES_FILE)
    notes.append({
        "course": course_name,
        "note": note
    })
    _save_json(NOTES_FILE, notes)
    return f"Note added to '{course_name}'"

if __name__ == "__main__":
    print("Today:", get_today())
    print("Courses before:", get_courses())
    print("Add course:", add_course("Operating Systems", "Dr. Levi", 4))
    print("Courses after:", get_courses())
    print("Assignments (non-existent):", get_assignments("NoSuchCourse"))
    print("Upcoming (14 days):", get_upcoming_deadlines(14))
    print("Add course (invalid credits):", add_course("Test", "Dr. X", -1))
    print("Add assignment (invalid weight):", add_assignment("Test", "HW1", "2027-01-10", 150))
    print("Add assignment (bad date):", add_assignment("Test", "HW1", "10-01-2027", 20))
    print("Add note:", add_note("Test", "Remember to review before the exam"))