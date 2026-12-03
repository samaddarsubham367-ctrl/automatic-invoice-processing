import os
import shutil
from datetime import datetime
from decimal import Decimal
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, session, send_file)
from database import get_conn, init_db, DB_PATH
from billing import calculate_invoice, money
from auth import check_login, login_required
from pdf_invoice import build_invoice_pdf

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
SUPPLIER_STATE = "West Bengal"  # your client's own state

init_db()


def party_balance(conn, party_id):
    billed = sum(Decimal(r["total"]) for r in conn.execute(
        "SELECT total FROM invoices WHERE party_id = ?", (party_id,)))
    paid = sum(Decimal(r["amount"]) for r in conn.execute(
        "SELECT amount FROM payments WHERE party_id = ?", (party_id,)))
    return money(billed - paid)


# ---------- Login ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if check_login(request.form["username"], request.form["password"]):
            session["logged_in"] = True
            return redirect(url_for("index"))
        flash("Wrong username or password")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- Dashboard ----------
@app.route("/")
@login_required
def index():
    conn = get_conn()
    parties = conn.execute("SELECT * FROM parties").fetchall()
    to_receive = sum(max(party_balance(conn, p["id"]), Decimal(0)) for p in parties)
    sales = sum(Decimal(r["total"]) for r in conn.execute("SELECT total FROM invoices"))
    low_stock = conn.execute("SELECT * FROM products WHERE stock <= 5").fetchall()
    conn.close()
    return render_template("index.html", to_receive=money(to_receive),
                           sales=money(sales), low_stock=low_stock)


# ---------- Parties and ledger ----------
@app.route("/parties", methods=["GET", "POST"])
@login_required
def parties():
    conn = get_conn()
    if request.method == "POST":
        conn.execute(
            "INSERT INTO parties (name, phone, state, gstin, party_type) VALUES (?,?,?,?,?)",
            (request.form["name"], request.form["phone"], request.form["state"],
             request.form["gstin"], request.form["party_type"]))
        conn.commit()
        return redirect(url_for("parties"))
    rows = conn.execute("SELECT * FROM parties ORDER BY name").fetchall()
    data = [(p, party_balance(conn, p["id"])) for p in rows]
    conn.close()
    return render_template("parties.html", data=data)


@app.route("/ledger/<int:party_id>", methods=["GET", "POST"])
@login_required
def ledger(party_id):
    conn = get_conn()
    if request.method == "POST":
        conn.execute("INSERT INTO payments (party_id, amount, note) VALUES (?,?,?)",
                     (party_id, str(money(request.form["amount"])), request.form["note"]))
        conn.commit()
        return redirect(url_for("ledger", party_id=party_id))
    party = conn.execute("SELECT * FROM parties WHERE id=?", (party_id,)).fetchone()
    invoices = conn.execute(
        "SELECT invoice_date AS d, invoice_no AS ref, total AS debit, '0' AS credit "
        "FROM invoices WHERE party_id=?", (party_id,)).fetchall()
    payments = conn.execute(
        "SELECT pay_date AS d, COALESCE(note,'Payment') AS ref, '0' AS debit, amount AS credit "
        "FROM payments WHERE party_id=?", (party_id,)).fetchall()
    entries = sorted(list(invoices) + list(payments), key=lambda r: r["d"])
    running, rows = Decimal("0"), []
    for e in entries:
        running += Decimal(e["debit"]) - Decimal(e["credit"])
        rows.append((e, money(running)))
    conn.close()
    return render_template("ledger.html", party=party, rows=rows, balance=money(running))


# ---------- Products and stock ----------
@app.route("/products", methods=["GET", "POST"])
@login_required
def products():
    conn = get_conn()
    if request.method == "POST":
        conn.execute(
            "INSERT INTO products (name, hsn_code, price, gst_rate, stock) VALUES (?,?,?,?,?)",
            (request.form["name"], request.form["hsn_code"], str(money(request.form["price"])),
             request.form["gst_rate"], int(request.form["stock"])))
        conn.commit()
        return redirect(url_for("products"))
    rows = conn.execute("SELECT * FROM products ORDER BY name").fetchall()
    conn.close()
    return render_template("products.html", products=rows)


# ---------- GST invoices ----------
@app.route("/invoice/new", methods=["GET", "POST"])
@login_required
def invoice_new():
    conn = get_conn()
    if request.method == "POST":
        party = conn.execute("SELECT * FROM parties WHERE id=?",
                             (request.form["party_id"],)).fetchone()
        items = []
        for pid, qty in zip(request.form.getlist("product_id"), request.form.getlist("quantity")):
            if pid and qty and int(qty) > 0:
                p = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
                items.append({"product_id": p["id"], "name": p["name"], "quantity": qty,
                              "price": p["price"], "gst_rate": p["gst_rate"]})
        if not items:
            flash("Add at least one item")
            return redirect(url_for("invoice_new"))
        try:
            result = calculate_invoice(items, SUPPLIER_STATE, party["state"])
        except ValueError as e:
            flash(str(e))
            return redirect(url_for("invoice_new"))

        count = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0] + 1
        invoice_no = f"INV-{count:04d}"
        cur = conn.execute(
            "INSERT INTO invoices (invoice_no, party_id, supplier_state, subtotal, cgst, sgst, igst, total...