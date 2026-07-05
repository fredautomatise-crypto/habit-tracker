import os
from datetime import date

from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import (
    LoginManager, login_user, logout_user, login_required, current_user
)

from models import db, User, Habit, HabitLog, Availability, DAYS_OF_WEEK

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-moi-en-prod")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------- AUTH ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("Nom d'utilisateur et mot de passe requis.")
            return redirect(url_for("register"))
        if User.query.filter_by(username=username).first():
            flash("Ce nom d'utilisateur existe déjà.")
            return redirect(url_for("register"))
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return redirect(url_for("index"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("index"))
        flash("Identifiants invalides.")
        return redirect(url_for("login"))
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# ---------- DASHBOARD ----------

@app.route("/")
@login_required
def index():
    habits = Habit.query.filter_by(user_id=current_user.id).order_by(Habit.created_at).all()
    availabilities = Availability.query.filter_by(user_id=current_user.id).all()
    avail_by_day = {day: [] for day in DAYS_OF_WEEK}
    for a in availabilities:
        avail_by_day[a.day_of_week].append(a)
    return render_template(
        "index.html",
        habits=habits,
        days=DAYS_OF_WEEK,
        avail_by_day=avail_by_day,
        today=date.today(),
    )


# ---------- HABITS ----------

@app.route("/habit/add", methods=["POST"])
@login_required
def add_habit():
    name = request.form.get("name", "").strip()
    if name:
        habit = Habit(user_id=current_user.id, name=name)
        db.session.add(habit)
        db.session.commit()
    return redirect(url_for("index"))


@app.route("/habit/delete/<int:habit_id>", methods=["POST"])
@login_required
def delete_habit(habit_id):
    habit = Habit.query.filter_by(id=habit_id, user_id=current_user.id).first_or_404()
    db.session.delete(habit)
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/habit/toggle/<int:habit_id>", methods=["POST"])
@login_required
def toggle_habit(habit_id):
    habit = Habit.query.filter_by(id=habit_id, user_id=current_user.id).first_or_404()
    today = date.today()
    log = HabitLog.query.filter_by(habit_id=habit.id, date=today).first()
    if log:
        db.session.delete(log)
    else:
        db.session.add(HabitLog(habit_id=habit.id, date=today))
    db.session.commit()

    # Si la requête vient de HTMX, on renvoie juste la ligne mise à jour
    if request.headers.get("HX-Request"):
        return render_template("_habit_row.html", habit=habit)
    return redirect(url_for("index"))


# ---------- AVAILABILITY ----------

@app.route("/availability/add", methods=["POST"])
@login_required
def add_availability():
    day = request.form.get("day_of_week")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    if day in DAYS_OF_WEEK and start_time and end_time:
        db.session.add(Availability(
            user_id=current_user.id,
            day_of_week=day,
            start_time=start_time,
            end_time=end_time,
        ))
        db.session.commit()
    return redirect(url_for("index"))


@app.route("/availability/delete/<int:availability_id>", methods=["POST"])
@login_required
def delete_availability(availability_id):
    a = Availability.query.filter_by(id=availability_id, user_id=current_user.id).first_or_404()
    db.session.delete(a)
    db.session.commit()
    return redirect(url_for("index"))


def create_tables():
    with app.app_context():
        db.create_all()


if __name__ == "__main__":
    create_tables()
    app.run(debug=True, port=5000)
