import os

from flask import Flask, render_template, redirect, request, url_for, flash
from flask_login import current_user, login_user, logout_user, LoginManager, login_required
from models import db, User, Menu, Reservation, OrderItem, Order
from dotenv import load_dotenv
from forms import SignUpForm, SignInForms, ReservationForm, OrderForm

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("SQLALCHEMY_URI")
app.secret_key = os.getenv("SECRET_KEY")
db.init_app(app)
login_manager = LoginManager(app)

with app.app_context():
    db.drop_all()
    db.create_all()

menu_items = [
    {"id": "1", "name": "Classic Burger", "description": "Juicy beef patty with lettuce, tomato, and our special sauce", "weight": 250, "ingredient": "Beef, lettuce, tomato, bun, special sauce", "price": 12.99},
    {"id": "2", "name": "Caesar Salad", "description": "Fresh romaine lettuce with parmesan cheese and croutons", "weight": 200, "ingredient": "Romaine lettuce, parmesan, croutons, caesar dressing", "price": 8.99},
    {"id": "3", "name": "Margherita Pizza", "description": "Classic pizza with tomato sauce, mozzarella, and fresh basil", "weight": 300, "ingredient": "Pizza dough, tomato sauce, mozzarella, basil", "price": 14.99},
    {"id": "4", "name": "Grilled Chicken", "description": "Tender grilled chicken breast with herbs", "weight": 200, "ingredient": "Chicken breast, herbs, olive oil", "price": 16.99},
    {"id": "5", "name": "French Fries", "description": "Crispy golden french fries with sea salt", "weight": 150, "ingredient": "Potatoes, sea salt, oil", "price": 4.99},
    {"id": "6", "name": "Chocolate Cake", "description": "Rich chocolate cake with chocolate frosting", "weight": 100, "ingredient": "Chocolate, flour, sugar, eggs, butter", "price": 6.99}
]

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

@app.route('/sign_up', methods=["GET", "POST"])
def sign_up():
    form = SignUpForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user:
            flash("User already exists")
            return redirect(url_for("sign_up"))
        user = User(
            username=form.username.data,
            password=form.password.data,
            fullname=form.fullname.data or None,
            email=form.email.data or None
        )
        db.session.add(user)
        db.session.commit()
        flash("User created successfully")
        return redirect(url_for("sign_in"))
    return render_template("sign_up.html", form=form)

@app.route('/sign_in', methods=["GET", "POST"])
def sign_in():
    form = SignInForms()
    if form.validate_on_submit():
        user: User = User.query.filter_by(username=form.username.data).first()
        if user and user.is_password_verify(form.password.data) and user.is_active:
            login_user(user)
            flash("Sign in successful")
            return redirect(url_for("index"))
        flash("Invalid username or password")
        return redirect(url_for("sign_in"))
    return render_template("sign_in.html", form=form)

@app.get("/logout")
@login_required
def logout():
    logout_user()
    flash("Logout successful")
    return redirect(url_for("sign_in"))

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/menu")
@login_required
def menu():
    return render_template("menu.html", menu_items=menu_items)

@app.route("/reservation", methods=["GET", "POST"])
@login_required
def reservation():
    form = ReservationForm()
    if form.validate_on_submit():
        reservation = Reservation(
            time_start=form.datetime.data,
            table=form.table.data,
            user_id=current_user.id
        )
        db.session.add(reservation)
        db.session.commit()
        flash("Reservation made successfully!")
        return redirect(url_for("index"))
    return render_template("reservation.html", form=form)

@app.route("/order", methods=["GET", "POST"])
@login_required
def order():
    form = OrderForm()
    
    if form.validate_on_submit():
        order = Order(
            user_id=current_user.id,
            reservation_id=None
        )
        db.session.add(order)
        db.session.commit()
        
        for item in menu_items:
            quantity_key = f"quantity_{item['id']}"
            selected_key = f"selected_{item['id']}"
            
            if selected_key in request.form and quantity_key in request.form:
                quantity = int(request.form[quantity_key])
                if quantity > 0:
                    order_item = OrderItem(
                        menu_id=item['id'],
                        quantity=quantity
                    )
                    order.order_items.append(order_item)
        
        db.session.commit()
        flash("Order placed successfully!")
        return redirect(url_for("index"))
    
    return render_template("order.html", form=form, menu_items=menu_items)

if __name__ == "__main__":
    app.run(debug=True)

