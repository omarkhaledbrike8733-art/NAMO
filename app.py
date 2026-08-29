import os
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = 'namo-secret-key-lego-bricks'

# Secure Master Admin Credentials
MASTER_ADMIN_PASSWORD = "Namo_Namla"

# System In-Memory Databases
users = {}          
admin_users = set() 
products = []       
premium_price = 150

@app.route('/')
def menu():
    if 'username' in session:
        return redirect(url_for('store'))
    return render_template('menu.html')

@app.route('/store')
def store():
    if 'username' not in session:
        return redirect(url_for('menu'))
    
    if 'lang' not in session:
        session['lang'] = 'en'
        
    search_query = request.args.get('search', '').strip().lower()
    is_admin = session['username'] in admin_users
    
    # 👑 ADMIN SYSTEM OVERRIDE: If you are admin, premium is auto-unlocked and everything is free!
    display_premium_price = 0 if is_admin else premium_price
    
    # Process product array to adjust prices dynamically based on role matrix
    display_products = []
    for p in products:
        actual_price = 0 if is_admin else p['price']
        display_products.append({
            'name': p['name'],
            'price': actual_price
        })

    # Apply search filter matching parameters
    if search_query:
        display_products = [p for p in display_products if search_query in p['name'].lower()]
        
    return render_template('index.html', products=display_products, premium_price=display_premium_price, is_admin=is_admin, search_query=search_query, lang=session['lang'])

@app.route('/set_language/<lang_code>')
def set_language(lang_code):
    if lang_code in ['en', 'ar', 'es', 'fr', 'de', 'ja']:
        session['lang'] = lang_code
    return redirect(url_for('store'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'user')
        admin_pass = request.form.get('admin_password', '')

        if not username or not password:
            flash("All profile fields are required.")
            return redirect(url_for('signup'))

        if username in users:
            flash("Profile name already exists!")
            return redirect(url_for('signup'))

        if role == 'admin':
            if admin_pass != MASTER_ADMIN_PASSWORD:
                flash("CRITICAL ERROR: Invalid Admin Verification Key!")
                return redirect(url_for('signup'))
            admin_users.add(username)

        users[username] = password
        session['username'] = username
        flash("Account created successfully!")
        return redirect(url_for('store'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if username in users and users[username] == password:
            session['username'] = username
            flash("Welcome back.")
            return redirect(url_for('store'))
        else:
            flash("Invalid credentials.")
            
    return render_template('login.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if 'username' not in session or session['username'] not in admin_users:
        return redirect(url_for('store'))
    
    global premium_price
    if request.method == 'POST':
        if 'product_name' in request.form:
            name = request.form.get('product_name', '').strip()
            price = request.form.get('product_price', '').strip()
            if name and price:
                products.append({'name': name, 'price': int(price)})
                flash(f"Injected new model: {name}")
                return redirect(url_for('store'))
        
        elif 'new_premium_price' in request.form:
            new_price = request.form.get('new_premium_price', '').strip()
            if new_price:
                premium_price = int(new_price)
                flash(f"Global Premium setting modified to: {premium_price} EGP")
                return redirect(url_for('store'))
            
    return render_template('admin.html', premium_price=premium_price)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('menu'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
