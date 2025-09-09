from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Database initialization
def init_db():
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'staff'
        )
    ''')
    
    # Create products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0
        )
    ''')
    
    # Create transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            date TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products (id),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Create default admin user if not exists
    cursor.execute('SELECT COUNT(*) FROM users WHERE role = "admin"')
    if cursor.fetchone()[0] == 0:
        admin_password = generate_password_hash('admin123')
        cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                      ('admin', admin_password, 'admin'))
        
        # Create default staff user
        staff_password = generate_password_hash('staff123')
        cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                      ('staff', staff_password, 'staff'))
    
    conn.commit()
    conn.close()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, password_hash, role FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[3]
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    
    # Get total products
    cursor.execute('SELECT COUNT(*) FROM products')
    total_products = cursor.fetchone()[0]
    
    # Get total stock count
    cursor.execute('SELECT SUM(quantity) FROM products')
    total_stock = cursor.fetchone()[0] or 0
    
    # Get low stock products (quantity < 5)
    cursor.execute('SELECT * FROM products WHERE quantity < 5')
    low_stock_products = cursor.fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', 
                         total_products=total_products,
                         total_stock=total_stock,
                         low_stock_products=low_stock_products)

@app.route('/products')
@login_required
def products():
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products ORDER BY name')
    products = cursor.fetchall()
    conn.close()
    
    return render_template('products.html', products=products)

@app.route('/add_product', methods=['GET', 'POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        price = float(request.form['price'])
        quantity = int(request.form['quantity'])
        
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO products (name, category, price, quantity) VALUES (?, ?, ?, ?)',
                      (name, category, price, quantity))
        conn.commit()
        conn.close()
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('products'))
    
    return render_template('add_product.html')

@app.route('/edit_product/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def edit_product(product_id):
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        price = float(request.form['price'])
        quantity = int(request.form['quantity'])
        
        cursor.execute('UPDATE products SET name = ?, category = ?, price = ?, quantity = ? WHERE id = ?',
                      (name, category, price, quantity, product_id))
        conn.commit()
        conn.close()
        
        flash('Product updated successfully!', 'success')
        return redirect(url_for('products'))
    
    cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
    product = cursor.fetchone()
    conn.close()
    
    if not product:
        flash('Product not found', 'error')
        return redirect(url_for('products'))
    
    return render_template('edit_product.html', product=product)

@app.route('/delete_product/<int:product_id>')
@admin_required
def delete_product(product_id):
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
    conn.commit()
    conn.close()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('products'))

@app.route('/transactions')
@login_required
def transactions():
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    
    # Get all transactions with product names
    cursor.execute('''
        SELECT t.id, p.name, t.type, t.quantity, t.date, u.username
        FROM transactions t
        JOIN products p ON t.product_id = p.id
        JOIN users u ON t.user_id = u.id
        ORDER BY t.date DESC
    ''')
    transactions = cursor.fetchall()
    conn.close()
    
    return render_template('transactions.html', transactions=transactions)

@app.route('/stock_in', methods=['GET', 'POST'])
@login_required
def stock_in():
    if request.method == 'POST':
        product_id = int(request.form['product_id'])
        quantity = int(request.form['quantity'])
        
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        
        # Update product quantity
        cursor.execute('UPDATE products SET quantity = quantity + ? WHERE id = ?',
                      (quantity, product_id))
        
        # Add transaction record
        cursor.execute('INSERT INTO transactions (product_id, type, quantity, date, user_id) VALUES (?, ?, ?, ?, ?)',
                      (product_id, 'IN', quantity, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), session['user_id']))
        
        conn.commit()
        conn.close()
        
        flash('Stock added successfully!', 'success')
        return redirect(url_for('transactions'))
    
    # Get all products for dropdown
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, name FROM products ORDER BY name')
    products = cursor.fetchall()
    conn.close()
    
    return render_template('stock_in.html', products=products)

@app.route('/stock_out', methods=['GET', 'POST'])
@login_required
def stock_out():
    if request.method == 'POST':
        product_id = int(request.form['product_id'])
        quantity = int(request.form['quantity'])
        
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        
        # Check if enough stock available
        cursor.execute('SELECT quantity FROM products WHERE id = ?', (product_id,))
        current_quantity = cursor.fetchone()[0]
        
        if current_quantity < quantity:
            flash('Insufficient stock!', 'error')
            return redirect(url_for('stock_out'))
        
        # Update product quantity
        cursor.execute('UPDATE products SET quantity = quantity - ? WHERE id = ?',
                      (quantity, product_id))
        
        # Add transaction record
        cursor.execute('INSERT INTO transactions (product_id, type, quantity, date, user_id) VALUES (?, ?, ?, ?, ?)',
                      (product_id, 'OUT', quantity, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), session['user_id']))
        
        conn.commit()
        conn.close()
        
        flash('Stock removed successfully!', 'success')
        return redirect(url_for('transactions'))
    
    # Get all products for dropdown
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, name FROM products ORDER BY name')
    products = cursor.fetchall()
    conn.close()
    
    return render_template('stock_out.html', products=products)

@app.route('/reports')
@login_required
def reports():
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    
    # Get current stock
    cursor.execute('SELECT * FROM products ORDER BY name')
    current_stock = cursor.fetchall()
    
    # Get transaction history
    cursor.execute('''
        SELECT t.id, p.name, t.type, t.quantity, t.date, u.username
        FROM transactions t
        JOIN products p ON t.product_id = p.id
        JOIN users u ON t.user_id = u.id
        ORDER BY t.date DESC
    ''')
    transaction_history = cursor.fetchall()
    
    conn.close()
    
    return render_template('reports.html', 
                         current_stock=current_stock,
                         transaction_history=transaction_history)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
