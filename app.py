import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Set up logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1) # needed for url_for to generate with https

# configure the database, relative to the app instance folder
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///app.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
# initialize the app with the extension, flask-sqlalchemy >= 3.0.x
db.init_app(app)

with app.app_context():
    # Make sure to import the models here or their tables won't be created
    import models  # noqa: F401
    import routes  # noqa: F401
    
    db.create_all()
    
    # Initialize sample data if database is empty
    from models import Product, Order
    if Product.query.count() == 0:
        # Products from the PDF
        pdf_products = [
            {"code": "N/A", "description": "Pressure Plate 3L", "price": 3200.00},
            {"code": "N/A", "description": "Water Body Coure RECON X / Nowanty", "price": 2450.00},
            {"code": "N/A", "description": "B VIGO TRUE PART", "price": 6295.00},
            {"code": "N/A", "description": "125 BN", "price": 2255.00},
            {"code": "N/A", "description": "Gear Mehran fuji", "price": 390.00},
            {"code": "N/A", "description": "Gear lever Mehran fuji", "price": 270.00},
            {"code": "N/A", "description": "MANIFUL PACKING COURE", "price": 110.00},
            {"code": "N/A", "description": "ENGINE MOUNTING HIACE 90", "price": 750.00},
            {"code": "N/A", "description": "Gear cable Coure Small", "price": 1200.00},
            {"code": "N/A", "description": "Hand Brake Cable Cultus MEW", "price": 730.00},
            {"code": "N/A", "description": "Tapit Packing Cultus OM CT", "price": 170.00},
            {"code": "N/A", "description": "Tapit packing Mehran", "price": 80.00},
            {"code": "N/A", "description": "Accelerator Cable MEHRAN", "price": 220.00},
        ]
        
        # Previously specified sample products
        sample_products = [
            {"code": "NTC 219", "description": "Brake Show Vintex", "price": 2400.00},
            {"code": "JP", "description": "break washer 2011 5/8", "price": 10.00},
            {"code": "5562094", "description": "HUB SEAL", "price": 0.00},
            {"code": "Shehzore", "description": "37-62-14 CH", "price": 150.00},
            {"code": "8885728", "description": "1102 JP", "price": 670.00},
            {"code": "5561067", "description": "1105 NTC", "price": 950.00},
        ]
        
        all_products = pdf_products + sample_products
        
        for product_data in all_products:
            product = Product(
                code=product_data["code"],
                description=product_data["description"],
                price=product_data["price"]
            )
            db.session.add(product)
        
        db.session.commit()
        print(f"Initialized {len(all_products)} products in database")
