import sqlite3
from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)
DB_NAME = 'expenses.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            payer_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (payer_id) REFERENCES users (id)
        );

        CREATE TABLE IF NOT EXISTS split_details (
            expense_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (expense_id) REFERENCES expenses (id),
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/users', methods=['GET', 'POST'])
def handle_users():
    conn = get_db_connection()
    if request.method == 'POST':
        data = request.json
        try:
            conn.execute('INSERT INTO users (name) VALUES (?)', (data['name'],))
            conn.commit()
        except sqlite3.IntegrityError:
            return jsonify({'error': 'User already exists'}), 400
        finally:
            conn.close()
        return jsonify({'message': 'User added successfully'})
    
    users = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    return jsonify([dict(u) for u in users])

@app.route('/api/expenses', methods=['GET', 'POST'])
def handle_expenses():
    conn = get_db_connection()
    if request.method == 'POST':
        data = request.json
        description = data['description']
        amount = float(data['amount'])
        payer_id = data['payer_id']
        split_with = data['split_with'] # List of user IDs

        cursor = conn.cursor()
        cursor.execute('INSERT INTO expenses (description, amount, payer_id) VALUES (?, ?, ?)',
                       (description, amount, payer_id))
        expense_id = cursor.lastrowid

        share = amount / len(split_with)
        for user_id in split_with:
            cursor.execute('INSERT INTO split_details (expense_id, user_id, amount) VALUES (?, ?, ?)',
                           (expense_id, user_id, share))
        
        conn.commit()
        conn.close()
        return jsonify({'message': 'Expense added successfully'})

    expenses = conn.execute('''
        SELECT e.*, u.name as payer_name 
        FROM expenses e 
        JOIN users u ON e.payer_id = u.id
        ORDER BY created_at DESC
    ''').fetchall()
    conn.close()
    return jsonify([dict(e) for e in expenses])

@app.route('/api/settle')
def settle():
    conn = get_db_connection()
    users = conn.execute('SELECT * FROM users').fetchall()
    balances = {u['id']: 0 for u in users}
    user_names = {u['id']: u['name'] for u in users}

    # Add what users paid
    paid = conn.execute('SELECT payer_id, SUM(amount) as total FROM expenses GROUP BY payer_id').fetchall()
    for row in paid:
        balances[row['payer_id']] += row['total']

    # Subtract what users owe
    owed = conn.execute('SELECT user_id, SUM(amount) as total FROM split_details GROUP BY user_id').fetchall()
    for row in owed:
        balances[row['user_id']] -= row['total']

    conn.close()

    # Greedy settlement algorithm
    debtors = [] # (user_id, balance) where balance < 0
    creditors = [] # (user_id, balance) where balance > 0

    for uid, bal in balances.items():
        if bal < -0.01:
            debtors.append([uid, bal])
        elif bal > 0.01:
            creditors.append([uid, bal])

    settlements = []
    
    # Sort to optimize (though not strictly necessary for correctness)
    debtors.sort(key=lambda x: x[1]) # Most negative first
    creditors.sort(key=lambda x: x[1], reverse=True) # Most positive first

    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        debtor_id, d_bal = debtors[i]
        creditor_id, c_bal = creditors[j]

        payment = min(-d_bal, c_bal)
        settlements.append({
            'from': user_names[debtor_id],
            'to': user_names[creditor_id],
            'amount': round(payment, 2)
        })

        debtors[i][1] += payment
        creditors[j][1] -= payment

        if abs(debtors[i][1]) < 0.01: i += 1
        if abs(creditors[j][1]) < 0.01: j += 1

    return jsonify({
        'balances': [{'user': user_names[uid], 'balance': round(bal, 2)} for uid, bal in balances.items()],
        'settlements': settlements
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
