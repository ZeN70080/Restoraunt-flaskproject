from flask_wtf import FlaskForm
from datetime import datetime
import wtforms

class SignUpForm(FlaskForm):
    username = wtforms.StringField(
        label="Username",
        validators=[wtforms.validators.DataRequired(), wtforms.validators.Length(min=4, max=25)]
    )
    password = wtforms.PasswordField(
        label="Password",
        validators=[wtforms.validators.DataRequired(), wtforms.validators.Length(min=8, max=25)]
    )
    fullname = wtforms.StringField(label="Fullname",)
    email = wtforms.StringField(label="Email")
    submit = wtforms.SubmitField(label="Sign Up")

class SignInForms(FlaskForm):
    username = wtforms.StringField(
        label="Username",
        validators=[wtforms.validators.DataRequired(), wtforms.validators.Length(min=4, max=25)]
    )
    password = wtforms.PasswordField(
        label="Password",
        validators=[wtforms.validators.DataRequired(), wtforms.validators.Length(min=8, max=25)]
    )

    submit = wtforms.SubmitField(label="Log in")

class ReservationForm(FlaskForm):
    datetime = wtforms.DateTimeField(
        label="Reservation Date and Time",
        validators=[wtforms.validators.DataRequired()],
        default=datetime.now,
        format='%Y-%m-%d %H:%M'
    )
    table = wtforms.StringField(
        label="Table Number",
        validators=[wtforms.validators.DataRequired()]
    )
    guests = wtforms.IntegerField(
        label="Number of Guests",
        validators=[wtforms.validators.DataRequired()],
        default=2
    )
    submit = wtforms.SubmitField(label="Make Reservation")

class OrderForm(FlaskForm):
    notes = wtforms.TextAreaField(label="Order Notes")
    submit = wtforms.SubmitField(label="Place Order")
