"""
GraphQL Schema for the Online Marketplace System.
Contains: Graphene types, Queries, Input types, and Mutations.
"""

import graphene
from graphene import ObjectType, Mutation, Schema, Field, List, Int, String, Float, Boolean
from datetime import datetime
from database import SessionLocal
from models import (
    Seller as SellerModel,
    Product as ProductModel,
    Customer as CustomerModel,
    Order as OrderModel,
    OrderItem as OrderItemModel,
    Payment as PaymentModel,
    ProductCategory, OrderStatus, PaymentStatus,
)


# ═══════════════════════════════════════════════════════════
#  GRAPHQL OBJECT TYPES
# ═══════════════════════════════════════════════════════════

class PaymentType(ObjectType):
    id = Int()
    order_id = Int()
    amount = Float()
    status = String()
    paid_at = String()

    @staticmethod
    def resolve_status(root, info):
        return root.status.value if root.status else None

    @staticmethod
    def resolve_paid_at(root, info):
        return str(root.paid_at) if root.paid_at else None


class OrderItemType(ObjectType):
    id = Int()
    order_id = Int()
    product_id = Int()
    quantity = Int()
    price_at_purchase = Float()
    subtotal = Float()
    product = Field(lambda: ProductType)

    @staticmethod
    def resolve_subtotal(root, info):
        return root.price_at_purchase * root.quantity

    @staticmethod
    def resolve_product(root, info):
        db = SessionLocal()
        try:
            return db.query(ProductModel).filter(ProductModel.id == root.product_id).first()
        finally:
            db.close()


class OrderType(ObjectType):
    id = Int()
    customer_id = Int()
    status = String()
    total_amount = Float()
    created_at = String()
    items = List(OrderItemType)
    payment = Field(PaymentType)
    customer = Field(lambda: CustomerType)

    @staticmethod
    def resolve_status(root, info):
        return root.status.value if root.status else None

    @staticmethod
    def resolve_created_at(root, info):
        return str(root.created_at) if root.created_at else None

    @staticmethod
    def resolve_items(root, info):
        db = SessionLocal()
        try:
            return db.query(OrderItemModel).filter(OrderItemModel.order_id == root.id).all()
        finally:
            db.close()

    @staticmethod
    def resolve_payment(root, info):
        db = SessionLocal()
        try:
            return db.query(PaymentModel).filter(PaymentModel.order_id == root.id).first()
        finally:
            db.close()

    @staticmethod
    def resolve_customer(root, info):
        db = SessionLocal()
        try:
            return db.query(CustomerModel).filter(CustomerModel.id == root.customer_id).first()
        finally:
            db.close()


class ProductType(ObjectType):
    id = Int()
    seller_id = Int()
    name = String()
    category = String()
    price = Float()
    stock = Int()
    seller = Field(lambda: SellerType)

    @staticmethod
    def resolve_category(root, info):
        return root.category.value if root.category else None

    @staticmethod
    def resolve_seller(root, info):
        db = SessionLocal()
        try:
            return db.query(SellerModel).filter(SellerModel.id == root.seller_id).first()
        finally:
            db.close()


class SellerType(ObjectType):
    id = Int()
    name = String()
    email = String()
    rating = Float()
    products = List(ProductType)
    total_sales = Float()

    @staticmethod
    def resolve_products(root, info):
        db = SessionLocal()
        try:
            return db.query(ProductModel).filter(ProductModel.seller_id == root.id).all()
        finally:
            db.close()

    @staticmethod
    def resolve_total_sales(root, info):
        """Calculate total revenue from all sold items for this seller."""
        db = SessionLocal()
        try:
            products = db.query(ProductModel).filter(ProductModel.seller_id == root.id).all()
            product_ids = [p.id for p in products]
            if not product_ids:
                return 0.0
            items = db.query(OrderItemModel).filter(OrderItemModel.product_id.in_(product_ids)).all()
            return sum(item.price_at_purchase * item.quantity for item in items)
        finally:
            db.close()


class CustomerType(ObjectType):
    id = Int()
    name = String()
    email = String()
    orders = List(OrderType)
    total_spent = Float()

    @staticmethod
    def resolve_orders(root, info):
        db = SessionLocal()
        try:
            return db.query(OrderModel).filter(OrderModel.customer_id == root.id).order_by(OrderModel.created_at.desc()).all()
        finally:
            db.close()

    @staticmethod
    def resolve_total_spent(root, info):
        """Sum of all order totals for this customer."""
        db = SessionLocal()
        try:
            orders = db.query(OrderModel).filter(OrderModel.customer_id == root.id).all()
            return sum(o.total_amount for o in orders)
        finally:
            db.close()


# ═══════════════════════════════════════════════════════════
#  QUERIES
# ═══════════════════════════════════════════════════════════

class Query(ObjectType):
    # ── Single lookups ────────────────────────────────────
    seller = Field(SellerType, id=Int(required=True))
    product = Field(ProductType, id=Int(required=True))
    customer = Field(CustomerType, id=Int(required=True))
    order = Field(OrderType, id=Int(required=True))

    # ── List lookups ──────────────────────────────────────
    sellers = List(SellerType)
    products = List(ProductType, category=String(), seller_id=Int(), in_stock=Boolean())
    customers = List(CustomerType)
    orders = List(OrderType, customer_id=Int(), status=String())

    # ── Resolvers ─────────────────────────────────────────

    @staticmethod
    def resolve_seller(root, info, id):
        db = SessionLocal()
        try:
            return db.query(SellerModel).filter(SellerModel.id == id).first()
        finally:
            db.close()

    @staticmethod
    def resolve_product(root, info, id):
        db = SessionLocal()
        try:
            return db.query(ProductModel).filter(ProductModel.id == id).first()
        finally:
            db.close()

    @staticmethod
    def resolve_customer(root, info, id):
        db = SessionLocal()
        try:
            return db.query(CustomerModel).filter(CustomerModel.id == id).first()
        finally:
            db.close()

    @staticmethod
    def resolve_order(root, info, id):
        db = SessionLocal()
        try:
            return db.query(OrderModel).filter(OrderModel.id == id).first()
        finally:
            db.close()

    @staticmethod
    def resolve_sellers(root, info):
        db = SessionLocal()
        try:
            return db.query(SellerModel).all()
        finally:
            db.close()

    @staticmethod
    def resolve_products(root, info, category=None, seller_id=None, in_stock=None):
        db = SessionLocal()
        try:
            q = db.query(ProductModel)
            if category:
                q = q.filter(ProductModel.category == category)
            if seller_id:
                q = q.filter(ProductModel.seller_id == seller_id)
            if in_stock is True:
                q = q.filter(ProductModel.stock > 0)
            elif in_stock is False:
                q = q.filter(ProductModel.stock == 0)
            return q.all()
        finally:
            db.close()

    @staticmethod
    def resolve_customers(root, info):
        db = SessionLocal()
        try:
            return db.query(CustomerModel).all()
        finally:
            db.close()

    @staticmethod
    def resolve_orders(root, info, customer_id=None, status=None):
        db = SessionLocal()
        try:
            q = db.query(OrderModel)
            if customer_id:
                q = q.filter(OrderModel.customer_id == customer_id)
            if status:
                q = q.filter(OrderModel.status == status)
            return q.order_by(OrderModel.created_at.desc()).all()
        finally:
            db.close()


# ═══════════════════════════════════════════════════════════
#  INPUT TYPES
# ═══════════════════════════════════════════════════════════

class CreateSellerInput(graphene.InputObjectType):
    name = String(required=True)
    email = String(required=True)
    rating = Float()


class CreateProductInput(graphene.InputObjectType):
    seller_id = Int(required=True)
    name = String(required=True)
    category = String(required=True)
    price = Float(required=True)
    stock = Int()


class UpdateProductInput(graphene.InputObjectType):
    product_id = Int(required=True)
    name = String()
    price = Float()
    stock = Int()


class CreateCustomerInput(graphene.InputObjectType):
    name = String(required=True)
    email = String(required=True)


class OrderItemInput(graphene.InputObjectType):
    product_id = Int(required=True)
    quantity = Int(required=True)


class PlaceOrderInput(graphene.InputObjectType):
    customer_id = Int(required=True)
    items = List(OrderItemInput, required=True)


class UpdateOrderStatusInput(graphene.InputObjectType):
    order_id = Int(required=True)
    status = String(required=True)


class UpdatePaymentInput(graphene.InputObjectType):
    order_id = Int(required=True)
    status = String(required=True)


# ═══════════════════════════════════════════════════════════
#  MUTATIONS
# ═══════════════════════════════════════════════════════════

# ── Seller ────────────────────────────────────────────────

class CreateSeller(Mutation):
    class Arguments:
        input = CreateSellerInput(required=True)

    seller = Field(SellerType)

    @staticmethod
    def mutate(root, info, input):
        db = SessionLocal()
        try:
            seller = SellerModel(
                name=input.name,
                email=input.email,
                rating=input.rating or 0.0,
            )
            db.add(seller)
            db.commit()
            db.refresh(seller)
            return CreateSeller(seller=seller)
        finally:
            db.close()


# ── Product ───────────────────────────────────────────────

class CreateProduct(Mutation):
    class Arguments:
        input = CreateProductInput(required=True)

    product = Field(ProductType)

    @staticmethod
    def mutate(root, info, input):
        db = SessionLocal()
        try:
            # Verify seller exists
            seller = db.query(SellerModel).filter(SellerModel.id == input.seller_id).first()
            if not seller:
                raise Exception(f"Seller with id {input.seller_id} not found")

            product = ProductModel(
                seller_id=input.seller_id,
                name=input.name,
                category=input.category,
                price=input.price,
                stock=input.stock or 0,
            )
            db.add(product)
            db.commit()
            db.refresh(product)
            return CreateProduct(product=product)
        finally:
            db.close()


class UpdateProduct(Mutation):
    class Arguments:
        input = UpdateProductInput(required=True)

    product = Field(ProductType)

    @staticmethod
    def mutate(root, info, input):
        db = SessionLocal()
        try:
            product = db.query(ProductModel).filter(ProductModel.id == input.product_id).first()
            if not product:
                raise Exception(f"Product with id {input.product_id} not found")
            if input.name is not None:
                product.name = input.name
            if input.price is not None:
                product.price = input.price
            if input.stock is not None:
                product.stock = input.stock
            db.commit()
            db.refresh(product)
            return UpdateProduct(product=product)
        finally:
            db.close()


class DeleteProduct(Mutation):
    class Arguments:
        id = Int(required=True)

    ok = Boolean()

    @staticmethod
    def mutate(root, info, id):
        db = SessionLocal()
        try:
            product = db.query(ProductModel).filter(ProductModel.id == id).first()
            if product:
                db.delete(product)
                db.commit()
                return DeleteProduct(ok=True)
            return DeleteProduct(ok=False)
        finally:
            db.close()


# ── Customer ──────────────────────────────────────────────

class CreateCustomer(Mutation):
    class Arguments:
        input = CreateCustomerInput(required=True)

    customer = Field(CustomerType)

    @staticmethod
    def mutate(root, info, input):
        db = SessionLocal()
        try:
            customer = CustomerModel(
                name=input.name,
                email=input.email,
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
            return CreateCustomer(customer=customer)
        finally:
            db.close()


# ── Order (Place Order) ──────────────────────────────────

class PlaceOrder(Mutation):
    """
    Place a new order:
    1. Validates customer exists
    2. Validates all products exist and have enough stock
    3. Deducts stock for each product
    4. Auto-calculates total_amount
    5. Creates a pending Payment
    """

    class Arguments:
        input = PlaceOrderInput(required=True)

    order = Field(OrderType)

    @staticmethod
    def mutate(root, info, input):
        db = SessionLocal()
        try:
            # 1. Validate customer
            customer = db.query(CustomerModel).filter(CustomerModel.id == input.customer_id).first()
            if not customer:
                raise Exception(f"Customer with id {input.customer_id} not found")

            if not input.items or len(input.items) == 0:
                raise Exception("Order must contain at least one item")

            # 2. Validate products and stock
            total_amount = 0.0
            order_items_data = []

            for item_input in input.items:
                product = db.query(ProductModel).filter(ProductModel.id == item_input.product_id).first()
                if not product:
                    raise Exception(f"Product with id {item_input.product_id} not found")
                if item_input.quantity <= 0:
                    raise Exception(f"Quantity must be positive for product '{product.name}'")
                if product.stock < item_input.quantity:
                    raise Exception(
                        f"Insufficient stock for '{product.name}': "
                        f"requested {item_input.quantity}, available {product.stock}"
                    )

                subtotal = product.price * item_input.quantity
                total_amount += subtotal
                order_items_data.append({
                    "product": product,
                    "quantity": item_input.quantity,
                    "price_at_purchase": product.price,
                })

            # 3. Create the order
            order = OrderModel(
                customer_id=input.customer_id,
                status=OrderStatus.PLACED,
                total_amount=total_amount,
            )
            db.add(order)
            db.flush()  # get order.id

            # 4. Create order items and deduct stock
            for item_data in order_items_data:
                order_item = OrderItemModel(
                    order_id=order.id,
                    product_id=item_data["product"].id,
                    quantity=item_data["quantity"],
                    price_at_purchase=item_data["price_at_purchase"],
                )
                db.add(order_item)
                # Deduct stock
                item_data["product"].stock -= item_data["quantity"]

            # 5. Create a pending payment
            payment = PaymentModel(
                order_id=order.id,
                amount=total_amount,
                status=PaymentStatus.PENDING,
            )
            db.add(payment)

            db.commit()
            db.refresh(order)
            return PlaceOrder(order=order)
        finally:
            db.close()


# ── Update Order Status ──────────────────────────────────

class UpdateOrderStatus(Mutation):
    class Arguments:
        input = UpdateOrderStatusInput(required=True)

    order = Field(OrderType)

    @staticmethod
    def mutate(root, info, input):
        db = SessionLocal()
        try:
            order = db.query(OrderModel).filter(OrderModel.id == input.order_id).first()
            if not order:
                raise Exception(f"Order with id {input.order_id} not found")

            # Validate status transition: placed -> shipped -> delivered
            valid_transitions = {
                OrderStatus.PLACED: [OrderStatus.SHIPPED],
                OrderStatus.SHIPPED: [OrderStatus.DELIVERED],
                OrderStatus.DELIVERED: [],  # terminal state
            }
            new_status = input.status
            allowed = valid_transitions.get(order.status, [])
            allowed_values = [s.value for s in allowed]

            if new_status not in allowed_values:
                raise Exception(
                    f"Cannot transition from '{order.status.value}' to '{new_status}'. "
                    f"Allowed: {allowed_values}"
                )

            order.status = new_status
            db.commit()
            db.refresh(order)
            return UpdateOrderStatus(order=order)
        finally:
            db.close()


# ── Update Payment ────────────────────────────────────────

class UpdatePayment(Mutation):
    class Arguments:
        input = UpdatePaymentInput(required=True)

    payment = Field(PaymentType)

    @staticmethod
    def mutate(root, info, input):
        db = SessionLocal()
        try:
            payment = db.query(PaymentModel).filter(PaymentModel.order_id == input.order_id).first()
            if not payment:
                raise Exception(f"Payment for order {input.order_id} not found")

            if payment.status == PaymentStatus.PAID:
                raise Exception("Payment is already marked as paid")

            new_status = input.status
            if new_status not in [s.value for s in PaymentStatus]:
                raise Exception(f"Invalid payment status: '{new_status}'. Use 'pending' or 'paid'")

            payment.status = new_status
            if new_status == PaymentStatus.PAID.value:
                payment.paid_at = datetime.utcnow()

            db.commit()
            db.refresh(payment)
            return UpdatePayment(payment=payment)
        finally:
            db.close()


# ═══════════════════════════════════════════════════════════
#  MUTATION ROOT
# ═══════════════════════════════════════════════════════════

class Mutations(ObjectType):
    create_seller = CreateSeller.Field()
    create_product = CreateProduct.Field()
    update_product = UpdateProduct.Field()
    delete_product = DeleteProduct.Field()
    create_customer = CreateCustomer.Field()
    place_order = PlaceOrder.Field()
    update_order_status = UpdateOrderStatus.Field()
    update_payment = UpdatePayment.Field()


# ═══════════════════════════════════════════════════════════
#  SCHEMA
# ═══════════════════════════════════════════════════════════

schema = Schema(query=Query, mutation=Mutations)
