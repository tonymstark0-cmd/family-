from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime
app = Flask(__name__)
DB = "expenses.db"
def get_db():
 conn = sqlite3.connect(DB)
 conn.row_factory = sqlite3.Row
 return conn
def init_db():
 with get_db() as conn:
  conn.execute("""
 CREATE TABLE IF NOT EXISTS expenses (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 spender TEXT NOT NULL,
 item TEXT NOT NULL,
 price REAL NOT NULL,
 quantity INTEGER NOT NULL DEFAULT 1,
 total REAL GENERATED ALWAYS AS (price * quantity) STORED,
 date_time TEXT NOT NULL
 )
 """)
 conn.commit()
init_db()
@app.route('/')
def index():
 return render_template('index.html')
@app.route('/api/expenses', methods=['GET'])
def get_expenses():
 with get_db() as conn:
    rows = conn.execute("SELECT * FROM expenses ORDER BY id DESC").fetchall()
 return jsonify([dict(r) for r in rows])
@app.route('/api/expenses', methods=['POST'])
def add_expense():
 data = request.get_json()
 spender = data.get('spender', '').strip()
 item = data.get('item', '').strip()
 price = data.get('price')
 quantity = data.get('quantity', 1)
 if not spender or not item or price is None:
  return jsonify({'success': False, 'error': 'Missing fields'}), 400
 now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
 with get_db() as conn:
  conn.execute(
 "INSERT INTO expenses (spender, item, price, quantity, date_time) VALUES (?,?,?,?,?)",
 (spender, item, float(price), int(quantity), now)
 )
 conn.commit()
 return jsonify({'success': True})
@app.route('/api/expenses/<int:eid>', methods=['DELETE'])
def delete_expense(eid):
 with get_db() as conn:
  conn.execute("DELETE FROM expenses WHERE id=?", (eid,))
 conn.commit()
 return jsonify({'success': True})
if __name__ == '__main__':
 app.run(debug=True, port=5000)