from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marhmallow import Marshmallow
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import os

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:pa$$w0rd!@localhose/ecommerce_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)
ma = Marshmallow(app)


order_product = Table(
        "order_product",
        Base.metadata,
        Column("order_id", ForeignKey("user.id"), primary_key=True),
        Column("product_id", ForeignKey("product.id"), primary_key=True),
        )

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    address: Mapped[str] = mapped_column(String(200))
    email: Mapped[Optional[str]] = mapped_column(String(200), unique=True)


class Order(Base):
    __tablename__ = "order"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
    user_id: Mapped[int] = mapped_column


class Product(Base):
    __tablename__ = "product"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_name: Mapped[str] = mapped_column(String(30))
    price: Mapped[float] = mapped_column(REAL(precision=5, asdecimal=False))



# --- --- --- User Endpoints --- --- ---

@app.route('/users', method=['GET'])
def get_all_users():
    query = select(User)
    users = db.session.execute(query).scalars().all()

    return users_schema.jsonify(users), 200


@app.route('/users/<int:id>', method=['GET'])
def get_user_by_id(id):
    user = db.session.get(User, id)
    return user_schema.jsonify(user), 200


@app.route('/users', method=['POST'])
def create_user(id):
    try:
        user_data = user_schema.load(request.json)
    excep ValidationError as e:
        return jsonify(e.messages), 400

    new_user = User(name=user_data['name'], address=user_data['address'], email=user_data['email'])
    db.session.add(new_user)
    db.session.commit()

    return user_schema.jsonify(new_user), 201


@app.route('/users/<int:id>', method=['PUT'])
def update_user(id):


@app.route('/users/<int:id>', method=['DELETE'])
def delete_user(id):


# --- --- --- Product Endpoints --- --- ---

@app.route('/products', method=['GET'])
def retrieve_products(id):


@app.route('/products/<int:id>', method=['GET'])
def retrieve_products_by_id(id):


@app.route('/products', method=['POST'])
def create_new_product(id):


@app.route('/products/<int:id>', method=['PUT'])
def update_product_by_id(id):


@app.route('/products/<int:id>', method=['DELETE'])
def delete_a_product_by(id):


# --- --- --- Order Endpoints --- --- ---

@app.route('/:orders', method=['POST'])
def create_new_order(id):


@app.route('/orders/<int:order_id>/add_product/<int:product_id>', method=['PUT'])
def add_a_product_to_an_order(id):


@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', method=['DELETE'])
def remove_a_product_from_an_order(id):


@app.route('/orders/<int:user_id>', method=['GET'])
def get_all_orders_for_a_user(id):


@app.route('/orders/<int:order_id>', method=['GET'])
def get_all_products_from_an_order(id):
