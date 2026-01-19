# models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)

class Warehouse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class InventoryLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer = db.Column(db.String(100), nullable=False)
    product_type = db.Column(db.String(100), nullable=False)
    process = db.Column(db.String(100))
    breeding_method = db.Column(db.String(100))
    packaging = db.Column(db.String(100))
    size = db.Column(db.String(50))
    white_box_9 = db.Column(db.Integer, default=0)
    blue_box_9 = db.Column(db.Integer, default=0)
    black_box_9 = db.Column(db.Integer, default=0)
    shrink_wrap_box_9 = db.Column(db.Integer, default=0)
    temp_box = db.Column(db.Integer, default=0)
    loose_packs = db.Column(db.Integer, default=0)
    date = db.Column(db.Date, default=datetime.utcnow)
    direction = db.Column(db.String(10), nullable=False)
    note = db.Column(db.Text)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouse.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)