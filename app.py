"""HIMATIKA ARCHIVE - CRUD anggota dengan MySQL + Stream XOR (Flask)."""
import re
import secrets
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import config
import stream_xor

try:
    import MySQLdb as driver          # tersedia di PythonAnywhere
except ImportError:
    import pymysql as driver          # untuk lokal / hosting lain

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS users (
        id INT UNSIGNED NOT NULL AUTO_INCREMENT,
        username VARCHAR(50) NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (id), UNIQUE KEY uq_users_username (username)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS members (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        member_code VARCHAR(30) NOT NULL,
        nim_ciphertext LONGTEXT NOT NULL,
        name_ciphertext LONGTEXT NOT NULL,
        email_ciphertext LONGTEXT NOT NULL,
        encryption_nonce VARCHAR(64) NOT NULL,
        encryption_version VARCHAR(30) NOT NULL,
        study_program VARCHAR(100) NOT NULL DEFAULT 'Informatika',
        entry_year SMALLINT NOT NULL,
        status ENUM('active','inactive') NOT NULL DEFAULT 'active',
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        PRIMARY KEY (id), UNIQUE KEY uq_members_code (member_code)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
]


# ---------------------------------------------------------------- database
def connect():
    try:
        return driver.connect(host=config.DB_HOST, user=config.DB_USER,
                              password=config.DB_PASSWORD, database=config.DB_NAME,
                              charset="utf8mb4")
    except TypeError:  # mysqlclient versi lama
        return driver.connect(host=config.DB_HOST, user=config.DB_USER,
                              passwd=config.DB_PASSWORD, db=config.DB_NAME,
                              charset="utf8mb4")


def get_db():
    if "db" not in g:
        g.db = connect()
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, args=(), one=False):
    cur = get_db().cursor()
    cur.execute(sql, args)
    cols = [c[0] for c in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, args=()):
    db = get_db()
    cur = db.cursor()
    cur.execute(sql, args)
    db.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id


def init_db():
    """Buat tabel (jika belum ada) dan akun admin awal."""
    with app.app_context():
        for statement in SCHEMA:
            execute(statement)
        if not query("SELECT id FROM users WHERE username=%s", (config.ADMIN_USERNAME,), one=True):
            execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (config.ADMIN_USERNAME, generate_password_hash(config.ADMIN_PASSWORD)))


# ---------------------------------------------------------------- keamanan
def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def csrf_protect():
    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("csrf_token", ""), session.get("csrf_token", "-")):
            abort(400, "Token CSRF tidak valid. Muat ulang halaman lalu coba lagi.")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# ---------------------------------------------------------------- logika anggota
def decrypt_member(row):
    key, nonce = config.XOR_KEY, row["encryption_nonce"]
    out = dict(row)
    out["nim"] = stream_xor.decrypt(row["nim_ciphertext"], key, nonce, "nim")
    out["name"] = stream_xor.decrypt(row["name_ciphertext"], key, nonce, "name")
    out["email"] = stream_xor.decrypt(row["email_ciphertext"], key, nonce, "email")
    return out


def all_members():
    rows = query("SELECT * FROM members ORDER BY id DESC")
    return [decrypt_member(r) for r in rows]


def validate(form, member_id=None):
    data = {
        "nim": form.get("nim", "").strip(),
        "name": form.get("name", "").strip(),
        "email": form.get("email", "").strip(),
        "study_program": form.get("study_program", "").strip() or "Informatika",
        "entry_year": form.get("entry_year", "").strip(),
        "status": form.get("status", "active"),
    }
    errors = []
    if not re.fullmatch(r"\d{5,20}", data["nim"]):
        errors.append("NIM harus berupa angka 5–20 digit.")
    if not 2 <= len(data["name"]) <= 100:
        errors.append("Nama harus 2–100 karakter.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
        errors.append("Format email tidak valid.")
    if not (data["entry_year"].isdigit() and 2000 <= int(data["entry_year"]) <= 2100):
        errors.append("Angkatan harus berupa tahun 2000–2100.")
    if data["status"] not in ("active", "inactive"):
        errors.append("Status tidak valid.")
    if not errors:  # NIM terenkripsi dengan nonce acak, jadi keunikan dicek setelah dekripsi
        for m in all_members():
            if m["nim"] == data["nim"] and m["id"] != member_id:
                errors.append("NIM sudah terdaftar.")
                break
    return data, errors


def create_member(data):
    nonce = stream_xor.generate_nonce()
    k = config.XOR_KEY
    new_id = execute(
        """INSERT INTO members (member_code, nim_ciphertext, name_ciphertext, email_ciphertext,
           encryption_nonce, encryption_version, study_program, entry_year, status)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        ("TMP-" + secrets.token_hex(4),
         stream_xor.encrypt(data["nim"], k, nonce, "nim"),
         stream_xor.encrypt(data["name"], k, nonce, "name"),
         stream_xor.encrypt(data["email"], k, nonce, "email"),
         nonce, stream_xor.VERSION, data["study_program"], int(data["entry_year"]), data["status"]))
    execute("UPDATE members SET member_code=%s WHERE id=%s", ("HMA-%04d" % new_id, new_id))
    return new_id


def update_member(member_id, data):
    nonce = stream_xor.generate_nonce()  # nonce baru setiap enkripsi ulang
    k = config.XOR_KEY
    execute(
        """UPDATE members SET nim_ciphertext=%s, name_ciphertext=%s, email_ciphertext=%s,
           encryption_nonce=%s, encryption_version=%s, study_program=%s, entry_year=%s, status=%s
           WHERE id=%s""",
        (stream_xor.encrypt(data["nim"], k, nonce, "nim"),
         stream_xor.encrypt(data["name"], k, nonce, "name"),
         stream_xor.encrypt(data["email"], k, nonce, "email"),
         nonce, stream_xor.VERSION, data["study_program"], int(data["entry_year"]),
         data["status"], member_id))


# ---------------------------------------------------------------- rute
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = query("SELECT * FROM users WHERE username=%s", (request.form.get("username", "").strip(),), one=True)
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session["user"] = user["username"]
            return redirect(url_for("members"))
        flash("Username atau password salah.", "danger")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def index():
    return redirect(url_for("members"))


@app.route("/members")
@login_required
def members():
    q = request.args.get("q", "").strip().lower()
    year = request.args.get("year", "").strip()
    status = request.args.get("status", "").strip()
    rows = all_members()
    stats = {"total": len(rows), "active": sum(r["status"] == "active" for r in rows)}
    years = sorted({r["entry_year"] for r in rows}, reverse=True)
    # pencarian dilakukan di Python karena kolom terenkripsi tidak bisa di-LIKE di SQL
    if q:
        rows = [r for r in rows if q in r["name"].lower() or q in r["nim"] or q in r["email"].lower()]
    if year.isdigit():
        rows = [r for r in rows if r["entry_year"] == int(year)]
    if status in ("active", "inactive"):
        rows = [r for r in rows if r["status"] == status]
    return render_template("members.html", rows=rows, stats=stats, years=years, q=q, year=year, status=status)


@app.route("/members/create", methods=["GET", "POST"])
@login_required
def member_create():
    data = {"nim": "", "name": "", "email": "", "study_program": "Informatika", "entry_year": "", "status": "active"}
    if request.method == "POST":
        data, errors = validate(request.form)
        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            new_id = create_member(data)
            flash("Anggota ditambahkan. Data tersimpan sebagai ciphertext.", "success")
            return redirect(url_for("member_detail", member_id=new_id))
    return render_template("form.html", data=data, mode="create")


@app.route("/members/<int:member_id>")
@login_required
def member_detail(member_id):
    row = query("SELECT * FROM members WHERE id=%s", (member_id,), one=True)
    if not row:
        abort(404)
    return render_template("detail.html", m=decrypt_member(row))


@app.route("/members/<int:member_id>/edit", methods=["GET", "POST"])
@login_required
def member_edit(member_id):
    row = query("SELECT * FROM members WHERE id=%s", (member_id,), one=True)
    if not row:
        abort(404)
    data = decrypt_member(row)
    if request.method == "POST":
        data, errors = validate(request.form, member_id)
        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            update_member(member_id, data)
            flash("Data diperbarui dan dienkripsi ulang dengan nonce baru.", "success")
            return redirect(url_for("member_detail", member_id=member_id))
    return render_template("form.html", data=data, mode="edit", member_id=member_id)


@app.route("/members/<int:member_id>/delete", methods=["POST"])
@login_required
def member_delete(member_id):
    execute("DELETE FROM members WHERE id=%s", (member_id,))
    flash("Anggota dihapus dari database.", "success")
    return redirect(url_for("members"))


@app.route("/members/seed", methods=["POST"])
@login_required
def seed_demo():
    samples = [
        ("2022310001", "Aulia Rahma", "aulia@example.com", 2022),
        ("2022310002", "Bima Pratama", "bima@example.com", 2022),
        ("2023310014", "Citra Lestari", "citra@example.com", 2023),
        ("2023310027", "Dimas Saputra", "dimas@example.com", 2023),
        ("2024310009", "Eka Wulandari", "eka@example.com", 2024),
    ]
    existing = {m["nim"] for m in all_members()}
    added = 0
    for nim, name, email, year in samples:
        if nim not in existing:
            create_member({"nim": nim, "name": name, "email": email, "study_program": "Informatika",
                           "entry_year": str(year), "status": "active"})
            added += 1
    flash("%d data contoh ditambahkan." % added, "success")
    return redirect(url_for("members"))


@app.route("/demo-xor", methods=["GET", "POST"])
@login_required
def demo_xor():
    text, result, nonce = "", None, ""
    if request.method == "POST":
        text = request.form.get("text", "")[:200]
        nonce = request.form.get("nonce", "").strip().lower()
        if not re.fullmatch(r"[0-9a-f]{32}", nonce):
            nonce = stream_xor.generate_nonce()
        if text:
            result = stream_xor.explain(text, config.XOR_KEY, nonce)
    return render_template("demo.html", text=text, result=result, nonce=nonce)


try:
    init_db()
except Exception as exc:  # jangan matikan aplikasi; tampilkan di error log
    print("init_db gagal:", exc)

if __name__ == "__main__":
    app.run(debug=True)
