import sqlite3

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from backend.routes import get_db

main_bp = Blueprint("main", __name__)

SAMPLE_HOUSES = {
    1: {
        "id": 1,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Rumah Minimalis Panam",
        "category": "Rumah",
        "location": "Pekanbaru",
        "price": "Rp 28.000.000 / thn",
        "phone": "-",
        "image": "Rumah.png",
        "description": "Hunian keluarga minimalis di kawasan Panam, Pekanbaru.",
    },
    2: {
        "id": 2,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Kost Melati Residence",
        "category": "Kost",
        "location": "Pekanbaru",
        "price": "Rp 850.000 / bln",
        "phone": "-",
        "image": "Kost.png",
        "description": "Kamar bulanan yang nyaman dan bersih di Pekanbaru.",
    },
    3: {
        "id": 3,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Studio Apartemen Sudirman",
        "category": "Apartemen",
        "location": "Jakarta",
        "price": "Rp 3.200.000 / bln",
        "phone": "-",
        "image": "Apartemen.png",
        "description": "Unit studio modern dengan akses mudah di Jakarta.",
    },
    4: {
        "id": 4,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Villa Asri Bukittinggi",
        "category": "Villa",
        "location": "Bukittinggi",
        "price": "Rp 1.450.000 / mlm",
        "phone": "-",
        "image": "Villa.png",
        "description": "Pilihan villa asri untuk liburan dan bersantai di Bukittinggi.",
    },
    5: {
        "id": 5,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Kontrakan Nyaman Sukajadi",
        "category": "Kontrakan",
        "location": "Pekanbaru",
        "price": "Rp 1.650.000 / bln",
        "phone": "-",
        "image": "Kontrakan.png",
        "description": "Rumah kontrakan nyaman di area Sukajadi, Pekanbaru.",
    },
    6: {
        "id": 6,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Ruko Strategis Arengka",
        "category": "Ruko",
        "location": "Pekanbaru",
        "price": "Rp 45.000.000 / thn",
        "phone": "-",
        "image": "Ruko.png",
        "description": "Ruko strategis untuk usaha dan toko di jalan Arengka, Pekanbaru.",
    },
    7: {
        "id": 7,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Tanah Kavling Kubang Raya",
        "category": "Tanah",
        "location": "Pekanbaru",
        "price": "Rp 185.000.000",
        "phone": "-",
        "image": "Tanah.png",
        "description": "Kavling dan lahan potensial di Kubang Raya, Pekanbaru.",
    },
    8: {
        "id": 8,
        "owner_id": 0,
        "owner_name": "FindHouse",
        "name": "Paviliun Tenang Marpoyan",
        "category": "Lainnya",
        "location": "Pekanbaru",
        "price": "Rp 1.100.000 / bln",
        "phone": "-",
        "image": "Lainnya.png",
        "description": "Pilihan paviliun tenang di daerah Marpoyan, Pekanbaru.",
    },
}


@main_bp.route("/")
def index():
    houses = get_db().execute("SELECT * FROM houses ORDER BY id DESC").fetchall()
    return render_template("index.html", houses=houses)


@main_bp.route("/detail/<int:house_id>")
def detail(house_id):
    house = get_db().execute(
        "SELECT houses.*, users.username AS owner_name FROM houses "
        "JOIN users ON users.id = houses.owner_id WHERE houses.id = ?",
        (house_id,),
    ).fetchone()
    if house is None:
        house = SAMPLE_HOUSES.get(house_id)
    if house is None:
        abort(404)
    return render_template("detail.html", house=house)


@main_bp.route("/auth", methods=["GET", "POST"])
def auth():
    if request.method == "POST":
        db = get_db()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if request.form.get("action") == "register":
            username = request.form.get("username", "").strip()
            if not username or not email or len(password) < 8:
                flash("Lengkapi data. Password minimal 8 karakter.")
                return redirect(url_for("main.auth"))
            try:
                db.execute(
                    "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                    (username, email, generate_password_hash(password)),
                )
                db.commit()
                flash("Akun berhasil dibuat, silakan masuk.")
            except sqlite3.IntegrityError:
                flash("Email sudah terdaftar.")
            return redirect(url_for("main.auth"))

        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("main.index"))
        flash("Email atau password salah.")
        return redirect(url_for("main.auth"))

    return render_template("auth.html")


@main_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("main.auth"))