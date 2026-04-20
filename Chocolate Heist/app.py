from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import random
import string
import os

app = Flask(__name__)
app.secret_key = 'super_secret_ctf_key'
CTF_FLAG = os.environ.get('FLAG', 'flag{local_test_flag}')
DB_FILE = "ctf.db"

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT, 
                        username TEXT UNIQUE, 
                        password TEXT, 
                        role INTEGER, 
                        balance INTEGER)''')
        conn.execute('''CREATE TABLE IF NOT EXISTS gifts (
                        code TEXT PRIMARY KEY, 
                        amount INTEGER, 
                        used INTEGER)''')

if not os.path.exists(DB_FILE):
    init_db()

@app.route('/')
def index():
    return redirect(url_for('home'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        # VULNERABILITY: Role is taken from user input, default is 1 (User). 0 is Admin.
        role = request.form.get('is_user', 1, type=int) 
        
        try:
            with get_db() as conn:
                conn.execute("INSERT INTO users (username, password, role, balance) VALUES (?, ?, ?, ?)", 
                             (username, password, role, 0))
            flash("Registration successful. Please login.")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Username already exists!")
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        with get_db() as conn:
            user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password)).fetchone()
            
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('home'))
        else:
            flash("Invalid credentials.")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    with get_db() as conn:
        user = conn.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],)).fetchone()
        
    return render_template('profile.html', balance=user['balance'])

@app.route('/buy', methods=['POST'])
def buy():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if session.get('role') == 0:
        flash("Admins cannot buy items.")
        return redirect(url_for('home'))
        
    item = request.form.get('item')
    location = request.form.get('location', '')
    
    prices = {'apple': 10, 'banana': 20, 'chocolate': 100}
    
    if item not in prices:
        flash("Invalid item")
        return redirect(url_for('home'))
        
    with get_db() as conn:
        user = conn.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],)).fetchone()
        if user['balance'] < prices[item]:
            flash("Insufficient balance!")
            return redirect(url_for('home'))
            
        conn.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (prices[item], session['user_id']))
        flash("Order Booked")
        
        if item == 'chocolate' and location.lower() == '312, srinivasa ramanujan, nit':
            flash("FLAG{g1ft3d_ch0c0l4t3_t0_own3r}")
            
    return redirect(url_for('home'))

@app.route('/gen', methods=['GET', 'POST'])
def gen():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if session.get('role') != 0:
        return "403 Forbidden: Authorized Personnel Only (Admins)", 403
        
    if request.method == 'POST':
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
        amount = 150 # Enough to buy chocolate
        with get_db() as conn:
            conn.execute("INSERT INTO gifts (code, amount, used) VALUES (?, ?, 0)", (code, amount))
        flash(f"Generated new gift code: {code} for ${amount}")
        
    return render_template('generate.html')

@app.route('/redeem', methods=['POST'])
def redeem():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    code = request.form.get('code')
    
    with get_db() as conn:
        gift = conn.execute("SELECT amount, used FROM gifts WHERE code = ?", (code,)).fetchone()
        if gift and gift['used'] == 0:
            conn.execute("UPDATE gifts SET used = 1 WHERE code = ?", (code,))
            conn.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (gift['amount'], session['user_id']))
            flash(f"Gift code redeemed successfully! ${gift['amount']} added to your balance.")
        else:
            flash("Invalid or already used gift code.")
            
    return redirect(url_for('profile'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
