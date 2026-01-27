from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from typing import List, Optional
from datetime import datetime
from sqlalchemy import Table, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import os

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+mysqlconnector://root:pa$$w0rd!@localhost/ecommerce_api"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
db.init_app(app)

ma = Marshmallow(app)

order_product = Table(
    "order_product",
    Base.metadata,
    Column("order_id", Integer, ForeignKey("orders.id"), primary_key=True),
    Column("product_id", Integer, ForeignKey("products.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    address: Mapped[Optional[str]] = mapped_column(String(200))
    email: Mapped[Optional[str]] = mapped_column(String(200), unique=True)

    orders: Mapped[List["Order"]] = relationship(
        "Order", back_populates="user", cascade="all, delete-orphan"
    )


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))

    user: Mapped["User"] = relationship("User", back_populates="orders")
    products: Mapped[List["Product"]] = relationship(
        "Product", secondary=order_product, back_populates="orders"
    )


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_name: Mapped[str] = mapped_column(String(30), nullable=False)
    price: Mapped[int] = mapped_column(Integer)

    orders: Mapped[List["Order"]] = relationship(
        "Order", secondary=order_product, back_populates="products"
    )


class UserSchema(ma.Schema):
    id = ma.Integer(dump_only=True)
    name = ma.String(required=True)
    address = ma.String()
    email = ma.Email()


class ProductSchema(ma.Schema):
    id = ma.Integer(dump_only=True)
    product_name = ma.String(required=True)
    price = ma.Integer(required=True)


class OrderSchema(ma.Schema):
    id = ma.Integer(dump_only=True)
    order_date = ma.DateTime()
    user_id = ma.Integer(required=True)


user_schema = UserSchema()
users_schema = UserSchema(many=True)

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)


# --- --- --- User endpoints --- --- ---

@app.route("/users", methods=["GET"])
def get_all_users():
    users = db.session.scalars(db.select(User)).all()
    return users_schema.dump(users), 200


@app.route("/users/<int:id>", methods=["GET"])
def get_user_by_id(id):
    user = db.session.get(User, id)
    if not user:
        return jsonify({"message": "User not found"}), 404
    return user_schema.dump(user), 200


@app.route("/users", methods=["POST"])
def create_user():
    data = user_schema.load(request.json)
    new_user = User(**data)
    db.session.add(new_user)
    db.session.commit()
    return user_schema.dump(new_user), 201


@app.route("/users/<int:id>", methods=["PUT"])
def update_user(id):
    user = db.session.get(User, id)
    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    data = user_schema.load(request.json)
    user.name = data["name"]
    user.address = data.get("address")
    user.email = data.get("email")
    db.session.commit()
    return user_schema.dump(user), 200


@app.route("/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    user = db.session.get(User, id)
    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": f"Successfully deleted user {id}"}), 200


# --- --- --- Product endpoints --- --- ---

@app.route("/products", methods=["GET"])
def get_all_products():
    products = db.session.scalars(db.select(Product)).all()
    return products_schema.dump(products), 200


@app.route("/products/<int:id>", methods=["GET"])
def get_product_by_id(id):
    product = db.session.get(Product, id)
    if not product:
        return jsonify({"message": "Product not found"}), 404
    return product_schema.dump(product), 200


@app.route("/products", methods=["POST"])
def create_product():
    data = product_schema.load(request.json)
    new_product = Product(**data)
    db.session.add(new_product)
    db.session.commit()
    return product_schema.dump(new_product), 201


@app.route("/products/<int:id>", methods=["PUT"])
def update_product(id):
    product = db.session.get(Product, id)
    if not product:
        return jsonify({"message": "Invalid product id"}), 400
    data = product_schema.load(request.json)
    product.product_name = data["product_name"]
    product.price = data["price"]
    db.session.commit()
    return product_schema.dump(product), 200


@app.route("/products/<int:id>", methods=["DELETE"])
def delete_product(id):
    product = db.session.get(Product, id)
    if not product:
        return jsonify({"message": "Invalid product id"}), 400
    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": f"Successfully deleted product {id}"}), 200


# --- --- --- Order endpoints --- --- ---

@app.route("/orders", methods=["GET"])
def get_all_orders():
    orders = db.session.scalars(db.select(Order)).all()
    return products_schema.dump(orders), 200


@app.route("/orders", methods=["POST"])
def create_order():
    data = order_schema.load(request.json)
    new_order = Order(**data)
    db.session.add(new_order)
    db.session.commit()
    return order_schema.dump(new_order), 201


@app.route("/orders/<int:order_id>/add_product/<int:product_id>", methods=["PUT"])
def add_product_to_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)
    if not order or not product:
        return jsonify({"message": "Invalid order or product ID"}), 400
    order.products.append(product)
    db.session.commit()
    return order_schema.dump(order), 200


@app.route("/orders/<int:order_id>/remove_product/<int:product_id>", methods=["DELETE"])
def remove_product_from_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)
    if not order or not product:
        return jsonify({"message": "Invalid order or product ID"}), 400
    if product in order.products:
        order.products.remove(product)
        db.session.commit()
    return order_schema.dump(order), 200


@app.route("/orders/<int:user_id>", methods=["GET"])
def get_orders_for_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"message": "User not found"}), 404
    return orders_schema.dump(user.orders), 200


# --- --- --- Run app --- --- ---

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
