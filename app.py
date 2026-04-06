from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS clients (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT NOT NULL,
                 contact TEXT NOT NULL,
                 service TEXT NOT NULL,
                 status TEXT NOT NULL,
                 fee INTEGER NOT NULL,
                 added TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS invoices (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 inv_id TEXT NOT NULL,
                 client TEXT NOT NULL,
                 description TEXT NOT NULL,
                 amount INTEGER NOT NULL,
                 status TEXT NOT NULL,
                 due_date TEXT,
                 created TEXT NOT NULL)''')
    conn.commit()
    conn.close()

# ── CLIENTS ──────────────────────────────────────────
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/clients', methods=['GET'])
def get_clients():
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute("SELECT * FROM clients")
    rows = [dict(id=r[0], name=r[1], contact=r[2], service=r[3],
                 status=r[4], fee=r[5], added=r[6]) for r in c.fetchall()]
    conn.close()
    return jsonify(rows)

@app.route('/clients', methods=['POST'])
def add_client():
    d = request.json
    from datetime import date
    added = date.today().strftime('%d %b %Y')
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute("INSERT INTO clients (name,contact,service,status,fee,added) VALUES (?,?,?,?,?,?)",
              (d['name'], d['contact'], d['service'], d['status'], d['fee'], added))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Client added successfully!'})

@app.route('/clients/<int:cid>', methods=['DELETE'])
def delete_client(cid):
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute("DELETE FROM clients WHERE id=?", (cid,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Client removed!'})

# ── INVOICES ─────────────────────────────────────────
@app.route('/invoices', methods=['GET'])
def get_invoices():
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute("SELECT * FROM invoices")
    rows = [dict(id=r[0], inv_id=r[1], client=r[2], description=r[3],
                 amount=r[4], status=r[5], due_date=r[6], created=r[7]) for r in c.fetchall()]
    conn.close()
    return jsonify(rows)

@app.route('/invoices', methods=['POST'])
def add_invoice():
    d = request.json
    from datetime import date
    created = date.today().strftime('%d %b %Y')
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM invoices")
    count = c.fetchone()[0] + 1
    inv_id = f"INV-{str(count).zfill(4)}"
    c.execute("INSERT INTO invoices (inv_id,client,description,amount,status,due_date,created) VALUES (?,?,?,?,?,?,?)",
              (inv_id, d['client'], d['description'], d['amount'], d['status'], d.get('due_date','—'), created))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Invoice created successfully!'})

@app.route('/invoices/<int:iid>', methods=['DELETE'])
def delete_invoice(iid):
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute("DELETE FROM invoices WHERE id=?", (iid,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Invoice deleted!'})

@app.route('/invoices/<int:iid>/status', methods=['PATCH'])
def toggle_status(iid):
    conn = sqlite3.connect('agency.db')
    c = conn.cursor()
    c.execute("SELECT status FROM invoices WHERE id=?", (iid,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'Not found'}), 404
    cycle = {'Unpaid': 'Paid', 'Paid': 'Pending', 'Pending': 'Unpaid'}
    new_status = cycle.get(row[0], 'Unpaid')
    c.execute("UPDATE invoices SET status=? WHERE id=?", (new_status, iid))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Status updated!', 'status': new_status})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)