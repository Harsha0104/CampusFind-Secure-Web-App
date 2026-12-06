from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from campusfind.extensions import db
from campusfind.forms import ItemForm, SearchForm
from campusfind.models import Item
from campusfind.security import can_manage_item

items_bp = Blueprint("items", __name__)


@items_bp.route("/dashboard")
@login_required
def dashboard():
    form = SearchForm(request.args, meta={"csrf": False})
    query = Item.query

    if form.q.data:
        like = f"%{form.q.data.strip()}%"
        query = query.filter(
            or_(Item.title.ilike(like), Item.description.ilike(like), Item.location.ilike(like))
        )
    if form.category.data:
        query = query.filter_by(category=form.category.data)
    if form.status.data:
        query = query.filter_by(status=form.status.data)

    # Students see all open listings + their own; admins see everything.
    if not current_user.is_admin:
        query = query.filter(or_(Item.status == "open", Item.owner_id == current_user.id))

    items = query.order_by(Item.created_at.desc()).all()
    mine = Item.query.filter_by(owner_id=current_user.id).order_by(Item.created_at.desc()).all()
    return render_template(
        "items/dashboard.html",
        items=items,
        mine=mine,
        form=form,
    )


@items_bp.route("/items/new", methods=["GET", "POST"])
@login_required
def create_item():
    form = ItemForm()
    # Students should not freely set closed/claimed on create — default open.
    if not current_user.is_admin:
        form.status.data = "open"

    if form.validate_on_submit():
        item = Item(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            category=form.category.data,
            location=form.location.data.strip(),
            status=form.status.data if current_user.is_admin else "open",
            owner_id=current_user.id,
        )
        db.session.add(item)
        db.session.commit()
        flash("Listing created.", "success")
        return redirect(url_for("items.item_detail", item_id=item.id))

    return render_template("items/form.html", form=form, mode="create")


@items_bp.route("/items/<int:item_id>")
@login_required
def item_detail(item_id: int):
    item = db.session.get(Item, item_id)
    if item is None:
        abort(404)
    if not current_user.is_admin and item.status != "open" and item.owner_id != current_user.id:
        abort(403)
    return render_template(
        "items/detail.html",
        item=item,
        can_manage=can_manage_item(current_user, item),
    )


@items_bp.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_item(item_id: int):
    item = db.session.get(Item, item_id)
    if item is None:
        abort(404)
    if not can_manage_item(current_user, item):
        abort(403)

    form = ItemForm(obj=item)
    if form.validate_on_submit():
        item.title = form.title.data.strip()
        item.description = form.description.data.strip()
        item.category = form.category.data
        item.location = form.location.data.strip()
        if current_user.is_admin or item.owner_id == current_user.id:
            item.status = form.status.data or item.status
        db.session.commit()
        flash("Listing updated.", "success")
        return redirect(url_for("items.item_detail", item_id=item.id))

    return render_template("items/form.html", form=form, mode="edit", item=item)


@items_bp.route("/items/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id: int):
    item = db.session.get(Item, item_id)
    if item is None:
        abort(404)
    if not can_manage_item(current_user, item):
        abort(403)

    db.session.delete(item)
    db.session.commit()
    flash("Listing deleted.", "success")
    return redirect(url_for("items.dashboard"))
