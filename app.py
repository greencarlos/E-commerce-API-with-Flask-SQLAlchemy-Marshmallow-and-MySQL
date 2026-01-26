from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marhmallow import Marshmallow
from sqlalchemy import Date, DateTime 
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
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message" : "Invalid user id"}), 400

    try:
        user_data = user_schema.load(request.json)
    except Validation as e:
        return jsonify(e.messages), 400

    user.name = user_data['name']
    user.email = user_data['email']

    db.session.commit()
    return user_schema.jsonify(user), 200


@app.route('/users/<int:id>', method=['DELETE'])
def delete_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message" : "Invalid user id"}), 400

    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": f"succesfully deleted user {id}"}), 200


# --- --- --- Product Endpoints --- --- ---

@app.route('/products', method=['GET'])
def retrieve_products():
    query = select(Product)
    products  = db.session.execute(query).scalars().all()

    return products_schema.jsonify(products), 200 


@app.route('/products/<int:id>', method=['GET'])
def retrieve_products_by_id(id):
    product = db.session.get(Product, id)
    return product_schem.jsonify(user), 200


@app.route('/products', method=['POST'])
def create_new_product(id):
    try:
        product_data = product_schema.load(request.json)
    except Validation as e:
        return jsonify(e.messages), 400

    new_product = Product(product_name = product_data['product_name'], price = product_data['price'])
    db.session.add(new_product)
    db.session.commit()

    return product_schema.jsonify(new_product), 201


@app.route('/products/<int:id>', method=['PUT'])
def update_product_by_id(id):
    product = db.session.get(Product, id)

    if not product:
        return jsonify({"message":"Invalid product id"}), 400

    try:
        product_data = product_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    product.product_name = user_data['product_name']
    product.price = user_data['price']

    db.session.commit()
    return user_schema.jsonify(product), 200


@app.route('/products/<int:id>', method=['DELETE'])
def delete_a_product_by(id):
    product = db.session.get(Product, id)

    if not product:
        return jsonify({"message": "Invalid user id"}), 400

    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": f"succesfully deleted user {id}"}), 200


# --- --- --- Order Endpoints --- --- ---

@app.route('/:orders', method=['POST'])
def create_new_order(id):
    user = db.sesion.get(User, id)
    date = mapped_column(DateTime) 

    try:
        order_data = order_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    print(f'create new order function {order_data}')

    new_order = Order(order_date = order_data['order_date'], user_id = order_data['user_id'])
    db.session.add(new_order)
    db.session.commit()

    return order_schema.jsonify(new_order), 201


@app.route('/orders/<int:order_id>/add_product/<int:product_id>', method=['PUT'])
def add_a_product_to_an_order(id):
    order = db.session.get(Order, id)

    if order:
        return jsonify({"message":"order already exists"}), 400

    try:
        order_data = order_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    order.order_date = user_data['order_date']
    order.user_id = user_data['user_id']

    db.session.commit()

    return user_schema.jsonify(user), 200


@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', method=['DELETE'])
def remove_a_product_from_an_order(id):
    order = db.session.get(Order, id)

    if not order:
        return jsonify({"message": "Invalid order id"}), 400

    db.session.delete(order)
    db.session.commit()
    return jsonify({"message": f"successfully deleted user {id}"}), 200


@app.route('/orders/<int:user_id>', method=['GET'])
def get_all_orders_for_a_user(id):
    user = db.session.get(User, id)
    return user_schema.jsonify(user), 200


@app.route('/orders/<int:order_id>', method=['GET'])
def get_all_products_from_an_order(id):
    order = db.session.get(Order, id)
    return user_schema.jsonify(order), 200
