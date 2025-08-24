from app import db
from datetime import datetime
from sqlalchemy import func

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), nullable=True)
    description = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False, default=0.0)
    
    def __repr__(self):
        return f'<Product {self.code}: {self.description}>'

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.Integer, nullable=False, unique=True)
    customer_name = db.Column(db.String(100), nullable=False)
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    date_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationship with order items
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    
    @staticmethod
    def get_next_order_number():
        last_order = Order.query.order_by(Order.order_number.desc()).first()
        if last_order:
            return last_order.order_number + 1
        return 1522  # Starting order number
    
    def __repr__(self):
        return f'<Order #{self.order_number}: {self.customer_name}>'

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=True)
    product_name = db.Column(db.String(200), nullable=False)  # For manual entries
    product_code = db.Column(db.String(50), nullable=True)
    qty = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    line_total = db.Column(db.Float, nullable=False)
    
    # Relationship with product
    product = db.relationship('Product', backref='order_items', lazy=True)
    
    def __repr__(self):
        return f'<OrderItem: {self.product_name} x {self.qty}>'
