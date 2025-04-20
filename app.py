from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from flask_migrate import Migrate

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.secret_key = "mySuperSecretKey123!@#"

db = SQLAlchemy(app)
migrate = Migrate(app, db)

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Customer Model
class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    password = db.Column(db.String(100), nullable=False)

# Shopkeeper Model
class Shopkeeper(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15))  
    address = db.Column(db.String(255))
    aadhar_number = db.Column(db.String(12), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)  
    services = db.relationship('Service', back_populates='shopkeeper', lazy=True , overlaps="services,shopkeeper")
    #shopkeeper_id = db.Column(db.Integer, db.ForeignKey('shopkeeper.id'), nullable=False)

# Service Model
class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    price = db.Column(db.Float, nullable=False)
    shopkeeper_id = db.Column(db.Integer, db.ForeignKey('shopkeeper.id'), nullable=False)
    shopkeeper = db.relationship('Shopkeeper', back_populates='services')
    
# Good Model
class Good(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    price = db.Column(db.Float, nullable=False)
    shopkeeper_id = db.Column(db.Integer, db.ForeignKey('shopkeeper.id'), nullable=False)

#ServiceRequest Model
class ServiceRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, db.ForeignKey('service.id'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    status = db.Column(db.String(20), default='Pending')  # Status can be 'Pending', 'Accepted', 'Rejected'
    comment = db.Column(db.String(255), nullable=True)
    service = db.relationship('Service', backref='requests')
    customer = db.relationship('Customer', backref='requests')

# Admin Credentials
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = generate_password_hash("admin123")

@app.route('/')
def home():
    return render_template('index.html')

# Admin Verification Route
@app.route('/admin/verify_shopkeeper/<int:shopkeeper_id>', methods=['POST'])
def verify_shopkeeper(shopkeeper_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    shopkeeper = Shopkeeper.query.get(shopkeeper_id)
    if shopkeeper:
        shopkeeper.is_verified = True
        db.session.commit()
        flash('Shopkeeper verified successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# Customer Registration
@app.route('/customer_register', methods=['GET', 'POST'])
def customer_register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address', '')
        password = generate_password_hash(request.form.get('password'))

        if not all([name, email, phone, password]):  
            flash("All fields are required!", "danger")
            return redirect(url_for('customer_register'))

        new_customer = Customer(name=name, email=email, phone=phone, address=address, password=password)
        db.session.add(new_customer)
        try:
            db.session.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for('customer_login'))
        except IntegrityError:
            db.session.rollback()
            flash("Email already exists! Try another.", "danger")
    return render_template('customer_register.html')

# Shopkeeper Registration 
@app.route('/shopkeeper_register', methods=['GET', 'POST'])
def shopkeeper_register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        address = request.form['address']
        aadhar_number = request.form['aadhar_number']
        password = generate_password_hash(request.form['password'])

        new_shopkeeper = Shopkeeper(
            name=name, email=email, phone=phone, address=address, 
            aadhar_number=aadhar_number, password=password
        )

        try:
            db.session.add(new_shopkeeper)
            db.session.commit()
            flash('Registration successful! Await admin approval.', 'success')
            return redirect(url_for('shopkeeper_login'))

        except IntegrityError as e:
            db.session.rollback()

            if "shopkeeper.aadhar_number" in str(e.orig):  
                flash('Aadhar number already registered!', 'danger')
            elif "shopkeeper.email" in str(e.orig):
                flash('Email already registered!', 'danger')
            else:
                flash('An error occurred! Please try again.', 'danger')

            return redirect(url_for('shopkeeper_register'))

        except Exception as e:
            db.session.rollback()
            flash(f'Unexpected error: {str(e)}', 'danger')
            return redirect(url_for('shopkeeper_register')) 
    return render_template('shopkeeper_register.html')

# Customer Login
@app.route('/customer_login', methods=['GET', 'POST'])
def customer_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = Customer.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id  
            session['user_name'] = user.name  
            flash("Login successful!", "success")  
            return redirect(url_for('customer_dashboard'))  
        else:
            flash("Invalid email or password.", "danger")  
    
    return render_template('customer_login.html')  

@app.route('/shopkeeper_login', methods=['GET', 'POST'])
def shopkeeper_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        shopkeeper = Shopkeeper.query.filter_by(email=email).first()
        
        if shopkeeper and check_password_hash(shopkeeper.password, password):
            if shopkeeper.is_verified:
                session['shopkeeper'] = shopkeeper.name
                session['shopkeeper_id'] = shopkeeper.id  
                flash("Login successful!", "success")  
                return redirect(url_for('shopkeeper_dashboard'))  
            flash('Account not verified yet. Await admin approval.', 'warning')  
        else:
            flash('Invalid credentials!', 'danger')
    
    return render_template('shopkeeper_login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin123":
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))

        flash("Invalid credentials", "danger") 

    return render_template('admin_login.html')


@app.route('/admin_dashboard')
def admin_dashboard():
    if not session.get('admin'):
        flash("Unauthorized access!", "danger")
        return redirect(url_for('admin_login'))

    try:
        shopkeepers = Shopkeeper.query.filter_by(is_verified=False).all()
        return render_template('admin_dashboard.html', shopkeepers=shopkeepers)
    except Exception as e:
        print(f"Error fetching shopkeepers: {e}")
        flash("An error occurred while fetching shopkeepers. Please try again later.", "danger")
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/approve_shopkeeper/<int:shopkeeper_id>', methods=['POST'])
def approve_shopkeeper(shopkeeper_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    shopkeeper = Shopkeeper.query.get(shopkeeper_id)
    if shopkeeper:
        shopkeeper.is_verified = True
        db.session.commit()
        flash('Shopkeeper approved successfully!', 'success')
    else:
        flash('Shopkeeper not found!', 'danger')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject_shopkeeper/<int:shopkeeper_id>', methods=['POST'])
def reject_shopkeeper(shopkeeper_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    shopkeeper = Shopkeeper.query.get(shopkeeper_id)
    if shopkeeper:
        db.session.delete(shopkeeper)
        db.session.commit()
        flash('Shopkeeper rejected successfully!', 'success')
    else:
        flash('Shopkeeper not found!', 'danger')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/customer_dashboard', methods=['GET'])
def customer_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('customer_login'))  
    
    services = Service.query.all()  
    requests = ServiceRequest.query.filter_by(customer_id=session['user_id']).all()  
    
    return render_template('customer_dashboard.html', services=services, requests=requests, user=session.get('user_name'))

@app.route('/shopkeeper_dashboard', methods=['GET', 'POST'])
def shopkeeper_dashboard():
    if 'shopkeeper' not in session:
        return redirect(url_for('shopkeeper_login'))

    shopkeeper = Shopkeeper.query.filter_by(name=session['shopkeeper']).first()
    if not shopkeeper:
        flash("Shopkeeper not found!", "danger")
        return redirect(url_for('shopkeeper_login'))

    shopkeeper_id = shopkeeper.id

    if request.method == 'POST':
        try:
            if 'add_service' in request.form:
                service_name = request.form['service_name']
                service_description = request.form['service_description']
                service_price = request.form['service_price']
                new_service = Service(name=service_name, description=service_description, price=service_price, shopkeeper_id=shopkeeper_id)
                db.session.add(new_service)
                db.session.commit()
                flash('Service added successfully!', 'success')

            if 'add_good' in request.form:
                good_name = request.form['good_name']
                good_description = request.form['good_description']
                good_price = request.form['good_price']
                new_good = Good(name=good_name, description=good_description, price=good_price, shopkeeper_id=shopkeeper_id)
                db.session.add(new_good)
                db.session.commit()
                flash('Good added successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f"An error occurred: {str(e)}", "danger")

    services = Service.query.filter_by(shopkeeper_id=shopkeeper_id).all()
    goods = Good.query.filter_by(shopkeeper_id=shopkeeper_id).all()
    requests = ServiceRequest.query.join(Service).filter(Service.shopkeeper_id == shopkeeper_id).all()
    
    return render_template('shopkeeper_dashboard.html', services=services, goods=goods, requests=requests)

@app.route('/send_request/<int:service_id>', methods=['POST'])
def send_request(service_id):
    if 'user_id' not in session:
        return redirect(url_for('customer_login'))  

    service = Service.query.get(service_id)
    if service:
        
        existing_request = ServiceRequest.query.filter_by(service_id=service.id, customer_id=session['user_id']).first()
        if existing_request:
            flash('You have already sent a request for this service!', 'warning')
        else:
            try:
                new_request = ServiceRequest(service_id=service.id, customer_id=session['user_id'])
                db.session.add(new_request)
                db.session.commit()
                flash('Request sent successfully!', 'success')
            except Exception as e:
                db.session.rollback()  
                flash(f'An error occurred while sending the request: {str(e)}', 'danger')
    else:
        flash('Service not found!', 'danger')

    return redirect(url_for('customer_dashboard'))

@app.route('/respond_request/<int:request_id>', methods=['POST'])
def respond_request(request_id):
    service_request = ServiceRequest.query.get(request_id)  
    if service_request:
        action = request.form.get('action')
        comment = request.form.get('comment')

        if action in ['accept', 'reject']:
            service_request.status = 'Accepted' if action == 'accept' else 'Rejected'
            service_request.comment = comment  
            
            try:
                db.session.commit()
                flash(f'Request {action}ed successfully!', 'success')
            except Exception as e:
                db.session.rollback()  
                flash(f'An error occurred while responding to the request: {str(e)}', 'danger')
        else:
            flash('Invalid action!', 'danger')
    else:
        flash('Request not found!', 'danger')

    return redirect(url_for('shopkeeper_dashboard'))

@app.route('/add_service', methods=['POST'])
def add_service():
    if 'shopkeeper' not in session:
        return redirect(url_for('shopkeeper_login'))

    if 'shopkeeper_id' not in session:
        flash('Shopkeeper ID not found in session.', 'danger')
        return redirect(url_for('shopkeeper_dashboard'))

    shopkeeper_id = session['shopkeeper_id']
    service_name = request.form['service_name']
    service_description = request.form['service_description']
    service_price = request.form['service_price']

    new_service = Service(name=service_name, description=service_description, price=service_price, shopkeeper_id=shopkeeper_id)
    db.session.add(new_service)
    db.session.commit()
    flash('Service added successfully!', 'success')
    return redirect(url_for('shopkeeper_dashboard'))

@app.route('/delete_service/<int:service_id>', methods=['POST'])
def delete_service(service_id):
    app.logger.info(f"Attempting to delete service with ID: {service_id}")
    
    service = Service.query.get(service_id)
    
    if service:
        try:
            db.session.delete(service)
            db.session.commit()
            flash('Service deleted successfully!', 'success')
        except Exception as e:
            app.logger.error(f"Error deleting service: {e}")
            flash('An error occurred while deleting the service.', 'danger')
            db.session.rollback()  
    else:
        flash('Service not found!', 'danger')
    
    return redirect(url_for('shopkeeper_dashboard'))


@app.route('/logout')
def logout():
    session.pop('admin', None)
    session.pop('shopkeeper', None)
    session.pop('user_id', None)
    session.pop('user_name', None)
    flash("Logged out successfully!", "info")
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)