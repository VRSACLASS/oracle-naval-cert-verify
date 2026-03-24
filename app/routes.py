import io
import os
import sqlite3
import functools
import qrcode
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file,
    session,
    current_app,
)
from app.database import get_db

main_bp = Blueprint("main", __name__)


def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in to access this page.", "error")
            return redirect(url_for("main.admin_login"))
        return f(*args, **kwargs)

    return decorated_function


@main_bp.route("/")
def index():
    return render_template("verify.html", certificate=None, searched=False)


@main_bp.route("/verify")
def verify():
    cert_number = request.args.get("cert", "").strip()
    if not cert_number:
        return render_template("verify.html", certificate=None, searched=False)

    db = get_db()
    certificate = db.execute(
        "SELECT * FROM certificates WHERE certificate_number = ?", (cert_number,)
    ).fetchone()

    return render_template(
        "verify.html", certificate=certificate, searched=True, cert_number=cert_number
    )


@main_bp.route("/admin", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        password = request.form.get("password", "").strip()
        admin_password = os.environ.get("ADMIN_PASSWORD", "").strip()

        if admin_password and password == admin_password:
            session["admin_logged_in"] = True
            flash("Logged in successfully.", "success")
            return redirect(url_for("main.dashboard"))
        else:
            flash("Invalid password.", "error")

    return render_template("admin_login.html")


@main_bp.route("/admin/logout", methods=["POST"])
@login_required
def admin_logout():
    session.pop("admin_logged_in", None)
    flash("Logged out successfully.", "success")
    return redirect(url_for("main.verify"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    certificates = db.execute(
        "SELECT * FROM certificates ORDER BY created_at DESC"
    ).fetchall()
    return render_template("dashboard.html", certificates=certificates)


@main_bp.route("/add_certificate", methods=["GET", "POST"])
@login_required
def add_certificate():
    if request.method == "POST":
        cert_number = request.form.get("certificate_number", "").strip()
        vessel_name = request.form.get("vessel_name", "").strip()
        imo_number = request.form.get("imo_number", "").strip()
        issue_date = request.form.get("issue_date", "").strip()
        expiry_date = request.form.get("expiry_date", "").strip()
        serial_no = request.form.get("serial_no", "").strip()
        status = request.form.get("status", "Valid").strip()

        if not all([cert_number, vessel_name, imo_number, issue_date, expiry_date]):
            flash("All fields are required.", "error")
            return render_template("add_certificate.html")

        db = get_db()
        try:
            db.execute(
                "INSERT INTO certificates (certificate_number, vessel_name, imo_number, issue_date, expiry_date, serial_no, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    cert_number,
                    vessel_name,
                    imo_number,
                    issue_date,
                    expiry_date,
                    serial_no,
                    status,
                ),
            )
            db.commit()
            flash("Certificate added successfully.", "success")
            return redirect(url_for("main.dashboard"))
        except sqlite3.IntegrityError:
            flash("Certificate number already exists.", "error")

    return render_template("add_certificate.html")


@main_bp.route("/edit_certificate/<int:cert_id>", methods=["GET", "POST"])
@login_required
def edit_certificate(cert_id):
    db = get_db()

    if request.method == "POST":
        cert_number = request.form.get("certificate_number", "").strip()
        vessel_name = request.form.get("vessel_name", "").strip()
        imo_number = request.form.get("imo_number", "").strip()
        issue_date = request.form.get("issue_date", "").strip()
        expiry_date = request.form.get("expiry_date", "").strip()
        serial_no = request.form.get("serial_no", "").strip()
        status = request.form.get("status", "Valid").strip()

        if not all([cert_number, vessel_name, imo_number, issue_date, expiry_date]):
            flash("All fields are required.", "error")
            certificate = db.execute(
                "SELECT * FROM certificates WHERE id = ?", (cert_id,)
            ).fetchone()
            return render_template("edit_certificate.html", certificate=certificate)

        try:
            db.execute(
                "UPDATE certificates SET certificate_number = ?, vessel_name = ?, imo_number = ?, issue_date = ?, expiry_date = ?, serial_no = ?, status = ? WHERE id = ?",
                (
                    cert_number,
                    vessel_name,
                    imo_number,
                    issue_date,
                    expiry_date,
                    serial_no,
                    status,
                    cert_id,
                ),
            )
            db.commit()
            flash("Certificate updated successfully.", "success")
            return redirect(url_for("main.dashboard"))
        except sqlite3.IntegrityError:
            flash("Certificate number already exists.", "error")

    certificate = db.execute(
        "SELECT * FROM certificates WHERE id = ?", (cert_id,)
    ).fetchone()
    if not certificate:
        flash("Certificate not found.", "error")
        return redirect(url_for("main.dashboard"))

    return render_template("edit_certificate.html", certificate=certificate)


@main_bp.route("/qrcode/<cert_number>")
def generate_qr(cert_number):
    verify_url = f"{current_app.config['BASE_URL']}/verify?cert={cert_number}"

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(verify_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    return send_file(buf, mimetype="image/png", download_name=f"qr_{cert_number}.png")


@main_bp.route("/delete_certificate/<int:cert_id>", methods=["POST"])
@login_required
def delete_certificate(cert_id):
    db = get_db()
    db.execute("DELETE FROM certificates WHERE id = ?", (cert_id,))
    db.commit()
    flash("Certificate deleted.", "success")
    return redirect(url_for("main.dashboard"))
