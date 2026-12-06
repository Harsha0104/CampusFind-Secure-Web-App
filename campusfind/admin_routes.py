from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import login_required

from campusfind.extensions import db
from campusfind.models import Item, User
from campusfind.security import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@login_required
@admin_required
def panel():
    users = User.query.order_by(User.created_at.desc()).all()
    items = Item.query.order_by(Item.created_at.desc()).all()
    stats = {
        "users": User.query.count(),
        "listings": Item.query.count(),
        "open": Item.query.filter_by(status="open").count(),
        "claimed": Item.query.filter_by(status="claimed").count(),
    }
    return render_template("admin/panel.html", users=users, items=items, stats=stats)


@admin_bp.route("/items/<int:item_id>/status/<status>", methods=["POST"])
@login_required
@admin_required
def set_status(item_id: int, status: str):
    if status not in {"open", "claimed", "closed"}:
        flash("Invalid status.", "danger")
        return redirect(url_for("admin.panel"))

    item = db.session.get(Item, item_id)
    if item is None:
        flash("Item not found.", "danger")
        return redirect(url_for("admin.panel"))

    item.status = status
    db.session.commit()
    flash(f"Status for “{item.title}” set to {status}.", "success")
    return redirect(url_for("admin.panel"))
