from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)


FLAG = "ctf{p00j4_p4ss3d_m4th_47_n17_s1lch4r_v14_sql1}"

def init_db():
    conn = sqlite3.connect('university.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS grades (id INTEGER PRIMARY KEY, student_name TEXT, subject TEXT, grade TEXT)')

    c.execute('DELETE FROM users')
    c.execute('DELETE FROM grades')

    
    c.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'SuperSecretComplexPassword123!', 'admin')")
    c.execute("INSERT INTO users (username, password, role) VALUES ('pooja', 'pooja_pass', 'student')")
    c.execute("INSERT INTO users (username, password, role) VALUES ('binod', 'binod_pass', 'student')")

    
    c.execute("INSERT INTO grades (student_name, subject, grade) VALUES ('Pooja', 'Math', 'F')")
    c.execute("INSERT INTO grades (student_name, subject, grade) VALUES ('Binod', 'Math', 'A')")

    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect('university.db')
    c = conn.cursor()
    c.execute('SELECT student_name, subject, grade FROM grades')
    results = c.fetchall()
    conn.close()

    
    pooja_passed = False
    for r in results:
        if r[0] == 'Pooja' and r[1] == 'Math' and r[2] != 'F':
            pooja_passed = True

    return render_template('index.html', results=results, flag=FLAG if pooja_passed else None)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        conn = sqlite3.connect('university.db')
        c = conn.cursor()

        
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        
        try:
            c.execute(query)
            user = c.fetchone()
            
            if user:
                session['logged_in'] = True
                session['role'] = user[3]
                session['username'] = user[1]
                return redirect(url_for('dashboard'))
            else:
                error = "Invalid username or password."
        except sqlite3.Error:
            error = "An internal database error occurred."
        finally:
            conn.close()
            
    return render_template('login.html', error=error)

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    
    if not session.get('logged_in') or session.get('role') != 'admin':
        return redirect(url_for('login'))

    if request.method == 'POST':
        student = request.form.get('student_name')
        new_grade = request.form.get('new_grade')
        
        conn = sqlite3.connect('university.db')
        c = conn.cursor()
        
        c.execute("UPDATE grades SET grade = ? WHERE student_name = ? AND subject = 'Math'", (new_grade, student))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    conn = sqlite3.connect('university.db')
    c = conn.cursor()
    c.execute('SELECT student_name, subject, grade FROM grades')
    results = c.fetchall()
    conn.close()

    return render_template('dashboard.html', students=results)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
