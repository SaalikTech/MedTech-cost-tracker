"""MedTech Cost Tracker - a small Flask app for tracking medical technology costs."""
from datetime import date
from decimal import Decimal, InvalidOperation
import os
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-key-change-before-deployment"),
    SQLALCHEMY_DATABASE_URI="sqlite:///medtech_costs.db",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
)
db = SQLAlchemy(app)

DEFAULT_CATEGORIES = [
    "Medical Equipment", "Clinical Consumables", "Maintenance & Repairs",
    "Calibration & Testing", "Software & Licences", "Training", "Other",
]

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), nullable=False, unique=True)
    records = db.relationship("CostRecord", backref="category", lazy=True)

class CostRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    supplier = db.Column(db.String(120), nullable=False, default="Not specified")
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    recorded_on = db.Column(db.Date, nullable=False, default=date.today)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)

    @property
    def formatted_amount(self):
        return f"£{self.amount:,.2f}"


def seed_categories():
    if Category.query.count() == 0:
        db.session.add_all(Category(name=name) for name in DEFAULT_CATEGORIES)
        db.session.commit()

@app.route("/")
def dashboard():
    records = CostRecord.query.order_by(CostRecord.recorded_on.desc(), CostRecord.id.desc()).limit(5).all()
    total = db.session.query(db.func.coalesce(db.func.sum(CostRecord.amount), 0)).scalar()
    category_totals = (db.session.query(Category.name, db.func.coalesce(db.func.sum(CostRecord.amount), 0))
                       .outerjoin(CostRecord).group_by(Category.id).order_by(db.desc(db.func.sum(CostRecord.amount))).all())
    return render_template("dashboard.html", records=records, total=total,
                           record_count=CostRecord.query.count(), category_totals=category_totals)

@app.route("/records")
def records():
    query = request.args.get("q", "").strip()
    items = CostRecord.query.join(Category)
    if query:
        like = f"%{query}%"
        items = items.filter(db.or_(CostRecord.description.ilike(like), CostRecord.supplier.ilike(like), Category.name.ilike(like)))
    items = items.order_by(CostRecord.recorded_on.desc(), CostRecord.id.desc()).all()
    return render_template("records.html", records=items, query=query)

@app.route("/records/new", methods=["GET", "POST"])
def add_record():
    categories = Category.query.order_by(Category.name).all()
    if request.method == "POST":
        description = request.form.get("description", "").strip()
        supplier = request.form.get("supplier", "").strip() or "Not specified"
        try:
            amount = Decimal(request.form.get("amount", "").strip())
            category_id = int(request.form.get("category_id", ""))
            category = db.session.get(Category, category_id)
            recorded_on = date.fromisoformat(request.form.get("recorded_on", ""))
            if amount <= 0 or amount > Decimal("99999999.99"):
                raise InvalidOperation
            if category is None:
                raise ValueError
        except (InvalidOperation, ValueError):
            flash("Enter a valid positive amount, date and category.", "error")
            return render_template("record_form.html", record=None, categories=categories)
        if not description:
            flash("A description is required.", "error")
            return render_template("record_form.html", record=None, categories=categories)
        db.session.add(CostRecord(description=description, supplier=supplier, amount=amount,
                                  recorded_on=recorded_on, category_id=category_id))
        db.session.commit()
        flash("Cost record added.", "success")
        return redirect(url_for("records"))
    return render_template("record_form.html", record=None, categories=categories)

@app.route("/records/<int:record_id>/edit", methods=["GET", "POST"])
def edit_record(record_id):
    record = db.get_or_404(CostRecord, record_id)
    categories = Category.query.order_by(Category.name).all()
    if request.method == "POST":
        description = request.form.get("description", "").strip()
        supplier = request.form.get("supplier", "").strip() or "Not specified"
        try:
            amount = Decimal(request.form.get("amount", "").strip())
            category_id = int(request.form.get("category_id", ""))
            recorded_on = date.fromisoformat(request.form.get("recorded_on", ""))
            if amount <= 0 or amount > Decimal("99999999.99") or db.session.get(Category, category_id) is None:
                raise ValueError
            if not description:
                raise ValueError
        except (InvalidOperation, ValueError):
            flash("Check the description, amount, date and category.", "error")
            return render_template("record_form.html", record=record, categories=categories)
        record.description, record.supplier, record.amount = description, supplier, amount
        record.category_id, record.recorded_on = category_id, recorded_on
        db.session.commit()
        flash("Cost record updated.", "success")
        return redirect(url_for("records"))
    return render_template("record_form.html", record=record, categories=categories)

@app.post("/records/<int:record_id>/delete")
def delete_record(record_id):
    record = db.get_or_404(CostRecord, record_id)
    db.session.delete(record)
    db.session.commit()
    flash("Cost record deleted.", "success")
    return redirect(url_for("records"))

@app.route("/categories", methods=["GET", "POST"])
def categories():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Enter a category name.", "error")
        elif Category.query.filter(db.func.lower(Category.name) == name.lower()).first():
            flash("That category already exists.", "error")
        else:
            db.session.add(Category(name=name[:60]))
            db.session.commit()
            flash("Category added.", "success")
        return redirect(url_for("categories"))
    return render_template("categories.html", categories=Category.query.order_by(Category.name).all())

@app.route("/summary")
def summary():
    rows = (db.session.query(Category.name, db.func.count(CostRecord.id), db.func.coalesce(db.func.sum(CostRecord.amount), 0))
            .outerjoin(CostRecord).group_by(Category.id).order_by(db.desc(db.func.sum(CostRecord.amount))).all())
    total = db.session.query(db.func.coalesce(db.func.sum(CostRecord.amount), 0)).scalar()
    return render_template("summary.html", rows=rows, total=total)

with app.app_context():
    db.create_all()
    seed_categories()

if __name__ == "__main__":
    app.run(debug=True)
