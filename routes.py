from flask import render_template, request, redirect, url_for, flash, jsonify, send_file
from app import app, db
from models import Product, Order, OrderItem, Customer
from pdf_generator import generate_order_pdf
from datetime import datetime
import io
import csv

@app.route('/')
def index():
    total_products = Product.query.count()
    total_orders = Order.query.count()
    return render_template('index.html', total_products=total_products, total_orders=total_orders)

@app.route('/order')
def order():
    return render_template('order.html')

@app.route('/products')
def products():
    search = request.args.get('search', '')
    if search:
        products = Product.query.filter(
            (Product.code.ilike(f'%{search}%')) | 
            (Product.description.ilike(f'%{search}%'))
        ).all()
    else:
        products = Product.query.all()
    return render_template('products.html', products=products, search=search)

@app.route('/orders')
def orders():
    search = request.args.get('search', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    query = Order.query
    
    if search:
        query = query.filter(Order.customer_name.ilike(f'%{search}%'))
    
    if date_from:
        try:
            date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
            query = query.filter(Order.date_time >= date_from_obj)
        except ValueError:
            pass
    
    if date_to:
        try:
            date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
            # Add one day to include the end date
            from datetime import timedelta
            date_to_obj = date_to_obj + timedelta(days=1)
            query = query.filter(Order.date_time < date_to_obj)
        except ValueError:
            pass
    
    orders = query.order_by(Order.date_time.desc()).all()
    return render_template('orders.html', orders=orders, search=search, date_from=date_from, date_to=date_to)

@app.route('/api/products/search')
def search_products():
    query = request.args.get('q', '')
    if len(query) < 2:
        return jsonify([])
    
    products = Product.query.filter(
        (Product.code.ilike(f'%{query}%')) | 
        (Product.description.ilike(f'%{query}%'))
    ).limit(20).all()
    
    results = []
    for product in products:
        results.append({
            'id': product.id,
            'code': product.code or '',
            'description': product.description,
            'price': product.price,
            'display': f"{product.code or 'N/A'} - {product.description}"
        })
    
    return jsonify(results)

@app.route('/customers')
def customers():
    search = request.args.get('search', '')
    if search:
        customers = Customer.query.filter(Customer.name.ilike(f'%{search}%')).order_by(Customer.name).all()
    else:
        customers = Customer.query.order_by(Customer.name).all()
    return render_template('customers.html', customers=customers, search=search)

@app.route('/api/customers/search')
def search_customers():
    query = request.args.get('q', '')
    if len(query) < 1:
        return jsonify([])
    
    customers = Customer.query.filter(Customer.name.ilike(f'%{query}%')).limit(10).all()
    
    results = []
    for customer in customers:
        results.append({
            'id': customer.id,
            'name': customer.name,
            'display': customer.name
        })
    
    return jsonify(results)

@app.route('/add_product', methods=['POST'])
def add_product():
    code = request.form.get('code', '').strip()
    description = request.form.get('description', '').strip()
    price = request.form.get('price', '0')
    
    if not description:
        flash('Description is required', 'error')
        return redirect(url_for('products'))
    
    try:
        price = float(price)
    except ValueError:
        flash('Invalid price format', 'error')
        return redirect(url_for('products'))
    
    product = Product(code=code if code else None, description=description, price=price)
    db.session.add(product)
    db.session.commit()
    
    flash('Product added successfully', 'success')
    return redirect(url_for('products'))

@app.route('/edit_product/<int:product_id>', methods=['POST'])
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    code = request.form.get('code', '').strip()
    description = request.form.get('description', '').strip()
    price = request.form.get('price', '0')
    
    if not description:
        flash('Description is required', 'error')
        return redirect(url_for('products'))
    
    try:
        price = float(price)
    except ValueError:
        flash('Invalid price format', 'error')
        return redirect(url_for('products'))
    
    product.code = code if code else None
    product.description = description
    product.price = price
    
    db.session.commit()
    flash('Product updated successfully', 'success')
    return redirect(url_for('products'))

@app.route('/delete_product/<int:product_id>', methods=['POST'])
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully', 'success')
    return redirect(url_for('products'))

@app.route('/create_order', methods=['POST'])
def create_order():
    customer_name = request.form.get('customer_name', '').strip()
    
    if not customer_name:
        flash('Customer name is required', 'error')
        return redirect(url_for('order'))
    
    # Get all form data for order items
    product_ids = request.form.getlist('product_id[]')
    product_names = request.form.getlist('product_name[]')
    product_codes = request.form.getlist('product_code[]')
    quantities = request.form.getlist('quantity[]')
    unit_prices = request.form.getlist('unit_price[]')
    
    if not product_names or len(product_names) == 0:
        flash('At least one product is required', 'error')
        return redirect(url_for('order'))
    
    # Find or create customer
    customer = Customer.query.filter_by(name=customer_name).first()
    if not customer:
        customer = Customer()
        customer.name = customer_name
        db.session.add(customer)
        db.session.flush()  # Get the customer ID
    
    # Create the order
    order = Order()
    order.order_number = Order.get_next_order_number()
    order.customer_name = customer_name
    order.customer_id = customer.id
    order.total_amount = 0.0
    db.session.add(order)
    db.session.flush()  # Get the order ID
    
    total_amount = 0.0
    
    # Add order items
    for i in range(len(product_names)):
        if not product_names[i].strip():
            continue
            
        try:
            qty = int(quantities[i])
            unit_price = float(unit_prices[i])
        except (ValueError, IndexError):
            continue
            
        if qty <= 0 or unit_price < 0:
            continue
            
        line_total = qty * unit_price
        total_amount += line_total
        
        product_id = None
        if product_ids[i] and product_ids[i] != '':
            try:
                product_id = int(product_ids[i])
            except ValueError:
                product_id = None
        
        order_item = OrderItem(
            order_id=order.id,
            product_id=product_id,
            product_name=product_names[i].strip(),
            product_code=product_codes[i].strip() if product_codes[i] else None,
            qty=qty,
            unit_price=unit_price,
            line_total=line_total
        )
        db.session.add(order_item)
    
    order.total_amount = total_amount
    db.session.commit()
    
    flash(f'Order #{order.order_number} created successfully', 'success')
    return redirect(url_for('download_pdf', order_id=order.id))

@app.route('/edit_order/<int:order_id>')
def edit_order(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('edit_order.html', order=order)

@app.route('/update_order/<int:order_id>', methods=['POST'])
def update_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    customer_name = request.form.get('customer_name', '').strip()
    
    if not customer_name:
        flash('Customer name is required', 'error')
        return redirect(url_for('edit_order', order_id=order_id))
    
    # Get all form data for order items
    product_ids = request.form.getlist('product_id[]')
    product_names = request.form.getlist('product_name[]')
    product_codes = request.form.getlist('product_code[]')
    quantities = request.form.getlist('quantity[]')
    unit_prices = request.form.getlist('unit_price[]')
    
    if not product_names or len(product_names) == 0:
        flash('At least one product is required', 'error')
        return redirect(url_for('edit_order', order_id=order_id))
    
    # Update customer name
    order.customer_name = customer_name
    
    # Delete existing order items
    OrderItem.query.filter_by(order_id=order.id).delete()
    
    total_amount = 0.0
    
    # Add updated order items
    for i in range(len(product_names)):
        if not product_names[i].strip():
            continue
            
        try:
            qty = int(quantities[i])
            unit_price = float(unit_prices[i])
        except (ValueError, IndexError):
            continue
            
        if qty <= 0 or unit_price < 0:
            continue
            
        line_total = qty * unit_price
        total_amount += line_total
        
        product_id = None
        if product_ids[i] and product_ids[i] != '':
            try:
                product_id = int(product_ids[i])
            except ValueError:
                product_id = None
        
        order_item = OrderItem(
            order_id=order.id,
            product_id=product_id,
            product_name=product_names[i].strip(),
            product_code=product_codes[i].strip() if product_codes[i] else None,
            qty=qty,
            unit_price=unit_price,
            line_total=line_total
        )
        db.session.add(order_item)
    
    order.total_amount = total_amount
    db.session.commit()
    
    flash(f'Order #{order.order_number} updated successfully', 'success')
    return redirect(url_for('orders'))

@app.route('/download_pdf/<int:order_id>')
def download_pdf(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Generate PDF
    pdf_buffer = generate_order_pdf(order)
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f'Order_{order.order_number}.pdf',
        mimetype='application/pdf'
    )

@app.route('/view_order/<int:order_id>')
def view_order(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('view_order.html', order=order)

@app.route('/upload_products', methods=['POST'])
def upload_products():
    if 'file' not in request.files:
        flash('No file part', 'error')
        return redirect(url_for('products'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(url_for('products'))
        
    if file and file.filename.endswith('.csv'):
        stream = io.StringIO(file.stream.read().decode("UTF8"))
        csv_reader = csv.DictReader(stream)
        
        products_added_count = 0
        errors = []
        
        for row in csv_reader:
            try:
                code = row.get('code')
                description = row.get('description')
                price = float(row.get('price', 0.0))
                
                if description:
                    product = Product(code=code if code else None, description=description, price=price)
                    db.session.add(product)
                    products_added_count += 1
                else:
                    errors.append(f"Row missing description: {row}")
            except ValueError as e:
                errors.append(f"Error parsing row {row}: Invalid price format - {e}")
            except KeyError as e:
                errors.append(f"Error parsing row {row}: Missing column - {e}")
        
        db.session.commit()
        
        if products_added_count > 0:
            flash(f'Successfully added {products_added_count} products.', 'success')
        if errors:
            flash(f'Finished with errors: {len(errors)} rows could not be imported. Check server logs for details.', 'warning')
            for error in errors:
                app.logger.error(f"CSV Upload Error: {error}")
                
    else:
        flash('Invalid file type. Please upload a CSV file.', 'error')
    
    return redirect(url_for('products'))
