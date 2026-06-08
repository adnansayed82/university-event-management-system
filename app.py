import sqlite3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
DB_NAME = "events.db"

def connect():
    return sqlite3.connect(DB_NAME)

def setup():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            date TEXT NOT NULL,
            venue TEXT NOT NULL,
            description TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER,
            student_name TEXT NOT NULL,
            student_id TEXT NOT NULL,
            email TEXT,
            FOREIGN KEY(event_id) REFERENCES events(id)
        )
    """)
    conn.commit()
    conn.close()

HTML = """
<!DOCTYPE html><html><head><title>University Event Management System</title>
<style>
body{font-family:Arial;background:#f5f7fb;margin:0;padding:30px}.container{max-width:1000px;margin:auto}.card{background:white;padding:20px;margin:15px 0;border-radius:12px;box-shadow:0 6px 18px rgba(0,0,0,.07)}input,textarea,button,select{padding:10px;margin:5px}button{background:#2563eb;color:white;border:0;border-radius:6px;cursor:pointer}table{width:100%;border-collapse:collapse;background:white}td,th{border:1px solid #ddd;padding:10px}
</style></head><body><div class="container"><h1>University Event Management System</h1>
<div class="card"><h2>Add Event</h2><form method="POST" action="/add-event"><input name="title" placeholder="Event Title" required><input name="date" type="date" required><input name="venue" placeholder="Venue" required><textarea name="description" placeholder="Description"></textarea><button>Add Event</button></form></div>
<div class="card"><h2>Register Student</h2><form method="POST" action="/register"><select name="event_id" required>{% for event in events %}<option value="{{ event[0] }}">{{ event[1] }} - {{ event[2] }}</option>{% endfor %}</select><input name="student_name" placeholder="Student Name" required><input name="student_id" placeholder="Student ID" required><input name="email" placeholder="Email"><button>Register</button></form></div>
<div class="card"><h2>Events</h2><table><tr><th>ID</th><th>Title</th><th>Date</th><th>Venue</th><th>Description</th></tr>{% for event in events %}<tr><td>{{ event[0] }}</td><td>{{ event[1] }}</td><td>{{ event[2] }}</td><td>{{ event[3] }}</td><td>{{ event[4] }}</td></tr>{% endfor %}</table></div>
<div class="card"><h2>Registrations</h2><table><tr><th>Event</th><th>Student Name</th><th>Student ID</th><th>Email</th></tr>{% for reg in registrations %}<tr><td>{{ reg[0] }}</td><td>{{ reg[1] }}</td><td>{{ reg[2] }}</td><td>{{ reg[3] }}</td></tr>{% endfor %}</table></div>
</div></body></html>
"""

@app.route("/")
def index():
    conn = connect(); cur = conn.cursor()
    cur.execute("SELECT * FROM events ORDER BY date")
    events = cur.fetchall()
    cur.execute("""
        SELECT events.title, registrations.student_name, registrations.student_id, registrations.email
        FROM registrations JOIN events ON events.id = registrations.event_id
        ORDER BY registrations.id DESC
    """)
    registrations = cur.fetchall(); conn.close()
    return render_template_string(HTML, events=events, registrations=registrations)

@app.route('/add-event', methods=['POST'])
def add_event():
    conn = connect(); cur = conn.cursor()
    cur.execute('INSERT INTO events (title,date,venue,description) VALUES (?,?,?,?)', (request.form['title'], request.form['date'], request.form['venue'], request.form.get('description','')))
    conn.commit(); conn.close(); return redirect('/')

@app.route('/register', methods=['POST'])
def register():
    conn = connect(); cur = conn.cursor()
    cur.execute('INSERT INTO registrations (event_id,student_name,student_id,email) VALUES (?,?,?,?)', (request.form['event_id'], request.form['student_name'], request.form['student_id'], request.form.get('email','')))
    conn.commit(); conn.close(); return redirect('/')

if __name__ == '__main__':
    setup(); app.run(debug=True)
