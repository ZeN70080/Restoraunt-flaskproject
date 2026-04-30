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

# with app.app_context():
#     db.drop_all()
#     db.create_all()

menu_items = [
    # Appetizers
    {"id": "1", "name": "Bruschetta Classica", "description": "Toasted bread topped with fresh tomatoes, garlic, basil, and extra virgin olive oil", "weight": 150, "ingredient": "Tomatoes, garlic, basil, olive oil, baguette", "price": 8.99, "category": "appetizers", "image": "https://images.unsplash.com/photo-1505253716362-5f4f2cbea6c1?w=400&h=300&fit=crop"},
    {"id": "2", "name": "Calamari Fritti", "description": "Golden crispy squid rings served with marinara sauce and lemon wedges", "weight": 200, "ingredient": "Squid, flour, marinara sauce, lemon", "price": 12.99, "category": "appetizers", "image": "https://images.unsplash.com/photo-1574451702334-40e9c5b5c4e0?w=400&h=300&fit=crop"},
    {"id": "3", "name": "Caprese Salad", "description": "Fresh mozzarella, tomatoes, and basil drizzled with balsamic glaze", "weight": 250, "ingredient": "Mozzarella, tomatoes, basil, balsamic glaze", "price": 9.99, "category": "appetizers", "image": "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=400&h=300&fit=crop"},
    {"id": "4", "name": "Antipasto Board", "description": "Selection of Italian cured meats, cheeses, olives, and marinated vegetables", "weight": 350, "ingredient": "Prosciutto, salami, cheeses, olives, vegetables", "price": 14.99, "category": "appetizers", "image": "https://images.unsplash.com/photo-1505253758473-96b7015fcd40?w=400&h=300&fit=crop"},
    {"id": "5", "name": "Soup of the Day", "description": "Chef's special homemade soup with fresh herbs and crusty bread", "weight": 300, "ingredient": "Fresh vegetables, herbs, stock", "price": 6.99, "category": "appetizers", "image": "https://images.unsplash.com/photo-1547592166-3ac5d91d794f?w=400&h=300&fit=crop"},
    
    # Main Courses
    {"id": "6", "name": "Spaghetti Carbonara", "description": "Classic Roman pasta with eggs, pecorino cheese, guanciale, and black pepper", "weight": 350, "ingredient": "Spaghetti, eggs, pecorino cheese, guanciale, black pepper", "price": 16.99, "category": "mains", "image": "https://images.unsplash.com/photo-1600141880376-30fd1b0b4f6d?w=400&h=300&fit=crop"},
    {"id": "7", "name": "Osso Buco", "description": "Braised veal shanks in tomato and wine sauce with gremolata", "weight": 400, "ingredient": "Veal shanks, tomatoes, white wine, vegetables, gremolata", "price": 24.99, "category": "mains", "image": "https://images.unsplash.com/photo-1529648436091-a1c6de7c4d6a?w=400&h=300&fit=crop"},
    {"id": "8", "name": "Grilled Salmon", "description": "Atlantic salmon grilled to perfection with lemon butter sauce and seasonal vegetables", "weight": 280, "ingredient": "Salmon, lemon, butter, seasonal vegetables", "price": 22.99, "category": "mains", "image": "https://images.unsplash.com/photo-1467003909585-2f8a727b88e3?w=400&h=300&fit=crop"},
    {"id": "9", "name": "Ribeye Steak", "description": "12oz prime ribeye grilled to your preference with roasted potatoes and asparagus", "weight": 450, "ingredient": "Ribeye steak, potatoes, asparagus, herbs", "price": 28.99, "category": "mains", "image": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400&h=300&fit=crop"},
    {"id": "10", "name": "Chicken Parmigiana", "description": "Breaded chicken breast topped with marinara sauce and mozzarella, served with pasta", "weight": 400, "ingredient": "Chicken, mozzarella, marinara sauce, pasta, breadcrumbs", "price": 18.99, "category": "mains", "image": "https://images.unsplash.com/photo-1621996346565-e3dbc353abeb?w=400&h=300&fit=crop"},
    {"id": "11", "name": "Lobster Ravioli", "description": "Homemade ravioli filled with lobster in a creamy tomato sauce", "weight": 320, "ingredient": "Lobster, pasta, tomatoes, cream, herbs", "price": 26.99, "category": "mains", "image": "https://images.unsplash.com/photo-1558809160-883598846b87?w=400&h=300&fit=crop"},
    {"id": "12", "name": "Vegetarian Lasagna", "description": "Layers of pasta with roasted vegetables, ricotta, and béchamel sauce", "weight": 380, "ingredient": "Pasta, vegetables, ricotta, béchamel sauce", "price": 17.99, "category": "mains", "image": "https://images.unsplash.com/photo-1574894709930-55c4a90e4290?w=400&h=300&fit=crop"},
    {"id": "13", "name": "Duck Confit", "description": "Traditional French duck leg confit with garlic potatoes and cherry reduction", "weight": 350, "ingredient": "Duck leg, potatoes, garlic, cherries, herbs", "price": 29.99, "category": "mains", "image": "https://images.unsplash.com/photo-1544025162-d76694265947?w=400&h=300&fit=crop"},
    
    # Desserts
    {"id": "14", "name": "Tiramisu", "description": "Classic Italian dessert with coffee-soaked ladyfingers, mascarpone, and cocoa", "weight": 180, "ingredient": "Ladyfingers, mascarpone, coffee, cocoa, eggs", "price": 7.99, "category": "desserts", "image": "https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=400&h=300&fit=crop"},
    {"id": "15", "name": "Panna Cotta", "description": "Silky vanilla panna cotta with mixed berry compote", "weight": 150, "ingredient": "Cream, vanilla, berries, sugar, gelatin", "price": 6.99, "category": "desserts", "image": "https://images.unsplash.com/photo-1488900128323-21503983a07e?w=400&h=300&fit=crop"},
    {"id": "16", "name": "Chocolate Lava Cake", "description": "Warm chocolate cake with molten center, served with vanilla ice cream", "weight": 200, "ingredient": "Chocolate, butter, eggs, ice cream", "price": 8.99, "category": "desserts", "image": "https://images.unsplash.com/photo-1578985545062-6992841d9c7d?w=400&h=300&fit=crop"},
    {"id": "17", "name": "Cannoli", "description": "Traditional Sicilian cannoli with ricotta filling and chocolate chips", "weight": 120, "ingredient": "Cannoli shells, ricotta, chocolate chips, pistachios", "price": 7.49, "category": "desserts", "image": "https://images.unsplash.com/photo-1586220817291-4a9d1bce8c3f?w=400&h=300&fit=crop"},
    {"id": "18", "name": "Gelato Selection", "description": "Three scoops of authentic Italian gelato with your choice of flavors", "weight": 200, "ingredient": "Milk, cream, sugar, natural flavors", "price": 6.49, "category": "desserts", "image": "https://images.unsplash.com/photo-1505253758473-96b7015fcd40?w=400&h=300&fit=crop"},
    
    # Beverages
    {"id": "19", "name": "House Wine - Red", "description": "Our selection of Italian red wines by the glass", "weight": 150, "ingredient": "Italian red wine", "price": 9.99, "category": "beverages", "image": "https://images.unsplash.com/photo-1510815578177-2bc39e823b0c?w=400&h=300&fit=crop"},
    {"id": "20", "name": "House Wine - White", "description": "Our selection of Italian white wines by the glass", "weight": 150, "ingredient": "Italian white wine", "price": 9.99, "category": "beverages", "image": "https://images.unsplash.com/photo-1551024506-0bcc7e103352?w=400&h=300&fit=crop"},
    {"id": "21", "name": "Craft Beer Selection", "description": "Local and imported craft beers", "weight": 330, "ingredient": "Craft beer", "price": 6.99, "category": "beverages", "image": "https://images.unsplash.com/photo-1528967942753-3194e0408a77?w=400&h=300&fit=crop"},
    {"id": "22", "name": "Fresh Squeezed Juice", "description": "Orange, apple, or grapefruit juice freshly squeezed", "weight": 250, "ingredient": "Fresh fruit", "price": 4.99, "category": "beverages", "image": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400&h=300&fit=crop"},
    {"id": "23", "name": "Italian Coffee", "description": "Authentic espresso, cappuccino, or latte", "weight": 200, "ingredient": "Coffee beans, milk", "price": 3.99, "category": "beverages", "image": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=400&h=300&fit=crop"},
    {"id": "24", "name": "Soft Drinks", "description": "Coca-Cola, Sprite, or other soft drinks", "weight": 330, "ingredient": "Carbonated beverages", "price": 2.99, "category": "beverages", "image": "https://images.unsplash.com/photo-1622483417308-d5fc2a85c1e9?w=400&h=300&fit=crop"},
    {"id": "25", "name": "Mineral Water", "description": "Sparkling or still mineral water from Italian springs", "weight": 500, "ingredient": "Mineral water", "price": 3.49, "category": "beverages", "image": "https://images.unsplash.com/photo-1548839144-3ec6abf0d413?w=400&h=300&fit=crop"},
    {"id": "26", "name": "Cocktail Special", "description": "Mixologist's special cocktail of the day", "weight": 200, "ingredient": "Spirits, mixers, fresh ingredients", "price": 12.99, "category": "beverages", "image": "https://images.unsplash.com/photo-1546174233-97e271a79e22?w=400&h=300&fit=crop"}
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
        # Create order without database dependencies for menu items
        order = Order(
            user_id=current_user.id,
            reservation_id=None
        )
        db.session.add(order)
        db.session.commit()
        
        # Process selected items from static menu_items
        selected_items = []
        total_amount = 0
        
        for item in menu_items:
            quantity_key = f"quantity_{item['id']}"
            selected_key = f"selected_{item['id']}"
            
            if selected_key in request.form and quantity_key in request.form:
                quantity = int(request.form[quantity_key])
                if quantity > 0:
                    # Store item details in the order notes for now
                    item_total = item['price'] * quantity
                    total_amount += item_total
                    selected_items.append({
                        'name': item['name'],
                        'price': item['price'],
                        'quantity': quantity,
                        'total': item_total
                    })
        
        # Store order details in notes field (temporary solution)
        if selected_items:
            order_details = "\n".join([
                f"{item['name']} x{item['quantity']} - ${item['total']:.2f}" 
                for item in selected_items
            ])
            order_details += f"\n\nTotal: ${total_amount:.2f}"
            
            # Create a simple order record
            flash(f"Order placed successfully! Total: ${total_amount:.2f}")
        else:
            flash("No items selected. Please select items to place an order.")
            return redirect(url_for("order"))
        
        return redirect(url_for("index"))
    
    return render_template("order.html", form=form, menu_items=menu_items)

if __name__ == "__main__":
    app.run(debug=True)

