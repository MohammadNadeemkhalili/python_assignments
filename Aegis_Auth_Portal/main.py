
import http.server
import socketserver
import webbrowser
import threading
import sqlite3
import json
from datetime import datetime

PORT = 8095
DB_FILE = "pulse_budget.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS txns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            kind TEXT NOT NULL,
            amount REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    c.execute("SELECT COUNT(*) FROM txns")
    if c.fetchone()[0] == 0:
        today = datetime.now().strftime("%Y-%m-%d")
        samples = [
            ("Monthly Salary", "Income", "income", 2400.00, today),
            ("Cloud & AI Tools", "Tech", "expense", 140.00, today),
            ("Groceries & Coffee", "Food", "expense", 210.00, today),
            ("Fiber Internet & Power", "Bills", "expense", 115.00, today),
        ]
        c.executemany("INSERT INTO txns (title, category, kind, amount, created_at) VALUES (?, ?, ?, ?, ?)", samples)
    conn.commit()
    conn.close()


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>PULSE // Personal Finance Studio</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }
  body {
    min-height: 100vh;
    background: radial-gradient(circle at top right, #1e1b4b, #090d16 65%);
    color: #f8fafc;
    padding: 30px 16px;
    display: flex;
    justify-content: center;
  }
  .wrap { width: 100%; max-width: 960px; }
  .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
  .header h1 { font-size: 24px; letter-spacing: 1px; }
  .header span { color: #38bdf8; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; margin-bottom: 24px; }
  .card {
    background: rgba(30, 41, 59, 0.72);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 16px;
    padding: 20px;
  }
  .card small { color: #94a3b8; font-size: 11px; font-weight: 700; letter-spacing: 0.8px; text-transform: uppercase; }
  .card h2 { font-size: 28px; margin-top: 6px; }
  .grid { display: grid; grid-template-columns: 1fr 1.4fr; gap: 20px; }
  @media (max-width: 760px) { .grid { grid-template-columns: 1fr; } }
  input, select {
    width: 100%; padding: 11px 12px; margin-top: 6px; margin-bottom: 14px;
    background: #0f172a; border: 1px solid #334155; border-radius: 10px; color: #fff; font-size: 14px;
  }
  label { font-size: 11px; font-weight: 700; color: #94a3b8; }
  .btn {
    width: 100%; padding: 12px; border: none; border-radius: 10px;
    background: linear-gradient(135deg, #38bdf8, #6366f1);
    color: #090d16; font-weight: 800; cursor: pointer; font-size: 14px;
  }
  .btn:hover { opacity: 0.92; }
  .tx-list { max-height: 360px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; margin-top: 12px; }
  .tx {
    display: flex; justify-content: space-between; align-items: center;
    background: rgba(15, 23, 42, 0.85); padding: 12px 14px; border-radius: 12px;
    border-left: 4px solid #38bdf8;
  }
  .tx.income { border-left-color: #10b981; }
  .tx.expense { border-left-color: #f43f5e; }
  .del { background: none; border: none; color: #64748b; cursor: pointer; font-weight: bold; margin-left: 10px; }
  .del:hover { color: #f43f5e; }
  .bar-bg { height: 10px; background: #0f172a; border-radius: 99px; overflow: hidden; margin-top: 10px; }
  .bar-fill { height: 100%; background: linear-gradient(90deg, #10b981, #38bdf8); transition: width 0.4s ease; }
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <h1>PULSE <span>FINANCE STUDIO</span></h1>
    <div style="font-size:12px; color:#94a3b8;">SQLite Live Engine</div>
  </div>

  <div class="cards">
    <div class="card"><small>Net Balance</small><h2 id="balVal" style="color:#38bdf8;">$0</h2></div>
    <div class="card"><small>Total Income</small><h2 id="incVal" style="color:#10b981;">$0</h2></div>
    <div class="card"><small>Total Expenses</small><h2 id="expVal" style="color:#f43f5e;">$0</h2></div>
    <div class="card">
      <small>Savings Rate (<span id="rateTxt">0%</span>)</small>
      <div class="bar-bg"><div class="bar-fill" id="rateBar" style="width:0%"></div></div>
    </div>
  </div>

  <div class="grid">
    <div class="card">
      <h3 style="margin-bottom:14px; font-size:16px;">Add Transaction</h3>
      <label>DESCRIPTION</label>
      <input type="text" id="title" placeholder="e.g. Freelance Project">
      <label>TYPE</label>
      <select id="kind">
        <option value="expense">Expense (-)</option>
        <option value="income">Income (+)</option>
      </select>
      <label>CATEGORY</label>
      <select id="category">
        <option>Food</option>
        <option>Tech</option>
        <option>Bills</option>
        <option>Transport</option>
        <option>Income</option>
      </select>
      <label>AMOUNT ($)</label>
      <input type="number" id="amount" placeholder="0.00" step="0.01">
      <button class="btn" onclick="addTx()">RECORD TRANSACTION</button>
    </div>

    <div class="card">
      <h3 style="font-size:16px;">Recent Ledger</h3>
      <div class="tx-list" id="txList"></div>
    </div>
  </div>
</div>

<script>
  async function loadData() {
    const res = await fetch('/api/txns');
    const items = await res.json();
    let inc = 0, exp = 0;
    const list = document.getElementById('txList');
    list.innerHTML = '';

    items.forEach(t => {
      if (t.kind === 'income') inc += t.amount; else exp += t.amount;
      const sign = t.kind === 'income' ? '+' : '-';
      const color = t.kind === 'income' ? '#10b981' : '#f43f5e';
      list.innerHTML += `
        <div class="tx ${t.kind}">
          <div>
            <strong>${t.title}</strong>
            <div style="font-size:11px; color:#94a3b8;">${t.category} • ${t.created_at}</div>
          </div>
          <div>
            <strong style="color:${color};">${sign}$${t.amount.toFixed(2)}</strong>
            <button class="del" onclick="delTx(${t.id})">✕</button>
          </div>
        </div>`;
    });

    const bal = inc - exp;
    const rate = inc > 0 ? Math.max(0, Math.round(((inc - exp) / inc) * 100)) : 0;
    document.getElementById('balVal').textContent = '$' + bal.toFixed(2);
    document.getElementById('incVal').textContent = '$' + inc.toFixed(2);
    document.getElementById('expVal').textContent = '$' + exp.toFixed(2);
    document.getElementById('rateTxt').textContent = rate + '%';
    document.getElementById('rateBar').style.width = Math.min(100, rate) + '%';
  }

  async function addTx() {
    const title = document.getElementById('title').value.trim();
    const kind = document.getElementById('kind').value;
    const category = document.getElementById('category').value;
    const amount = parseFloat(document.getElementById('amount').value);
    if (!title || isNaN(amount) || amount <= 0) return;

    await fetch('/api/txns', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ title, kind, category, amount })
    });
    document.getElementById('title').value = '';
    document.getElementById('amount').value = '';
    loadData();
  }

  async function delTx(id) {
    await fetch('/api/delete', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ id })
    });
    loadData();
  }

  loadData();
</script>
</body>
</html>
"""


class BudgetHandler(http.server.BaseHTTPRequestHandler):
    def send_json(self, obj):
        raw = json.dumps(obj).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/api/txns":
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            c.execute("SELECT id, title, category, kind, amount, created_at FROM txns ORDER BY id DESC")
            rows = [{"id": r[0], "title": r[1], "category": r[2], "kind": r[3], "amount": r[4], "created_at": r[5]} for r in c.fetchall()]
            conn.close()
            return self.send_json(rows)

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(size).decode("utf-8"))
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        if self.path == "/api/txns":
            today = datetime.now().strftime("%Y-%m-%d")
            c.execute("INSERT INTO txns (title, category, kind, amount, created_at) VALUES (?, ?, ?, ?, ?)",
                      (data["title"], data["category"], data["kind"], data["amount"], today))
        elif self.path == "/api/delete":
            c.execute("DELETE FROM txns WHERE id = ?", (data["id"],))

        conn.commit()
        conn.close()
        self.send_json({"ok": True})

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    init_db()
    url = f"http://127.0.0.1:{PORT}"
    print(f"Pulse Finance Studio running at {url}")
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), BudgetHandler) as httpd:
        httpd.serve_forever()
