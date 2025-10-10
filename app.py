import os
import logging
import csv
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
        csv_file_path = os.path.join(os.path.dirname(__file__), 'product.csv')
        products_to_add = []
        with open(csv_file_path, mode='r', encoding='utf-8') as csvfile:
            csv_reader = csv.DictReader(csvfile)
            for row in csv_reader:
                try:
                    code = row.get('code') # Assuming 'code' column exists
                    description = row.get('description') # Assuming 'description' column exists
                    price = float(row.get('price', 0.0)) # Assuming 'price' column exists, default to 0.0
                    
                    if description:
                        products_to_add.append(Product(code=code if code else None, description=description, price=price))
                except ValueError as e:
                    app.logger.error(f"Error parsing row in product.csv: {row} - {e}")
                except KeyError as e:
                    app.logger.error(f"Missing key in product.csv row: {row} - {e}. Ensure 'code', 'description', and 'price' columns exist.")
        
        if products_to_add:
            db.session.bulk_save_objects(products_to_add)
            db.session.commit()
            print(f"Initialized {len(products_to_add)} products from product.csv in database")
        else:
            print("No products found in product.csv to initialize.")
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
