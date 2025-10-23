from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///recipes.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "dev"  # for flash messages

db = SQLAlchemy(app)

class Recipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    minutes = db.Column(db.Integer, nullable=False, default=0)
    is_vegan = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())

@app.before_request
def init_db():
    db.create_all()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        minutes_raw = (request.form.get("minutes") or "0").strip()
        is_vegan = bool(request.form.get("is_vegan"))

        errors = False
        if not name:
            flash("Name is required."); errors = True
        try:
            minutes = int(minutes_raw)
        except ValueError:
            flash("Minutes must be an integer."); errors = True

        if not errors:
            db.session.add(Recipe(name=name, minutes=minutes, is_vegan=is_vegan))
            db.session.commit()
            flash("Recipe created!")
            return redirect(url_for("index"))

    recipes = Recipe.query.order_by(Recipe.created_at.desc()).all()
    return render_template("index.html", recipes=recipes)

@app.route("/update/<int:id>", methods=["GET", "POST"])
def update(id):
    r = Recipe.query.get_or_404(id)
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        minutes_raw = (request.form.get("minutes") or "0").strip()
        is_vegan = bool(request.form.get("is_vegan"))

        errors = False
        if not name:
            flash("Name is required."); errors = True
        try:
            minutes = int(minutes_raw)
        except ValueError:
            flash("Minutes must be an integer."); errors = True

        if not errors:
            r.name = name
            r.minutes = minutes
            r.is_vegan = is_vegan
            db.session.commit()
            flash("Recipe updated.")
            return redirect(url_for("index"))

    return render_template("edit.html", r=r)

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    r = Recipe.query.get_or_404(id)
    db.session.delete(r)
    db.session.commit()
    flash("Recipe deleted.")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
