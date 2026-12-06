import re

from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    ValidationError,
)

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,32}$")


def validate_username_format(_form, field):
    if not USERNAME_RE.match(field.data or ""):
        raise ValidationError(
            "Username must be 3–32 characters and use only letters, numbers, or underscores."
        )


class RegisterForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=32), validate_username_format],
    )
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=8, max=128, message="Password must be at least 8 characters."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=64)])
    password = PasswordField("Password", validators=[DataRequired(), Length(max=128)])
    submit = SubmitField("Sign in")


class ItemForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=3, max=120)])
    description = TextAreaField(
        "Description",
        validators=[DataRequired(), Length(min=10, max=2000)],
    )
    category = SelectField(
        "Category",
        choices=[("lost", "Lost"), ("found", "Found")],
        validators=[DataRequired()],
    )
    location = StringField("Location", validators=[DataRequired(), Length(min=2, max=120)])
    status = SelectField(
        "Status",
        choices=[
            ("open", "Open"),
            ("claimed", "Claimed"),
            ("closed", "Closed"),
        ],
        validators=[Optional()],
    )
    submit = SubmitField("Save listing")


class SearchForm(FlaskForm):
    q = StringField("Search", validators=[Optional(), Length(max=100)])
    category = SelectField(
        "Category",
        choices=[("", "All"), ("lost", "Lost"), ("found", "Found")],
        validators=[Optional()],
    )
    status = SelectField(
        "Status",
        choices=[
            ("", "All"),
            ("open", "Open"),
            ("claimed", "Claimed"),
            ("closed", "Closed"),
        ],
        validators=[Optional()],
    )
    submit = SubmitField("Filter")
