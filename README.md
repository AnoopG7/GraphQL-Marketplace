# Online Marketplace System — GraphQL API

## What is this?

A GraphQL API built with **FastAPI + Graphene + SQLAlchemy** for managing an online marketplace — sellers, products, customers, orders, and payments.

## Tech Stack

| Layer | Library |
|-------|---------|
| API Framework | FastAPI |
| GraphQL | Graphene (Python) |
| GraphQL Mounting | starlette-graphene |
| ORM | SQLAlchemy |
| Database | SQLite (file-based, zero config) |

## Project Structure

```
GraphQL/
├── main.py           # FastAPI app, mounts GraphQL endpoint
├── database.py       # SQLAlchemy engine, session, Base config
├── models.py         # ORM models (Seller, Product, Customer, Order, OrderItem, Payment)
├── schema.py         # Graphene types, queries, mutations
├── seed_data.py      # Populates DB with test data
├── requirements.txt  # Python dependencies
└── marketplace.db    # SQLite database (auto-created)
```

## Database Models

```
Seller    (id, name, email, rating)
Product   (id, seller_id, name, category, price, stock)
Customer  (id, name, email)
Order     (id, customer_id, status, total_amount, created_at)
OrderItem (id, order_id, product_id, quantity, price_at_purchase)
Payment   (id, order_id, amount, status, paid_at)
```

**Enums:**
- Product categories: `electronics`, `clothing`, `books`, `home`, `sports`, `toys`, `food`, `other`
- Order status: `placed` → `shipped` → `delivered` (enforced transitions)
- Payment status: `pending`, `paid`

**Key Business Rules:**
- Cannot order out-of-stock products
- Stock is auto-deducted when an order is placed
- Order total is auto-calculated from items
- A pending payment is auto-created with each order
- Order status follows strict transitions (placed → shipped → delivered)

## How to Run

```bash
cd GraphQL
pip install -r requirements.txt
python3 seed_data.py                    # Seed test data (run once)
python3 -m uvicorn main:app --reload    # Start server
```

Open **http://127.0.0.1:8000/graphql** → GraphiQL interactive playground.

## Sample Queries

### Get all products (optionally filter by category or stock)

```graphql
query {
  products(category: "electronics") {
    name
    price
    stock
    seller { name }
  }
}
```

### Get a seller with their products and total sales

```graphql
query {
  seller(id: 1) {
    name
    rating
    totalSales
    products {
      name
      price
      stock
    }
  }
}
```

### Get customer order history

```graphql
query {
  customer(id: 1) {
    name
    totalSpent
    orders {
      id
      status
      totalAmount
      items {
        product { name }
        quantity
        priceAtPurchase
        subtotal
      }
      payment { status }
    }
  }
}
```

### Get a specific order

```graphql
query {
  order(id: 1) {
    id
    status
    totalAmount
    customer { name }
    items {
      product { name }
      quantity
      subtotal
    }
    payment {
      amount
      status
      paidAt
    }
  }
}
```

## Sample Mutations

### Place an order (with stock validation & auto-total)

```graphql
mutation {
  placeOrder(input: {
    customerId: 1
    items: [
      { productId: 4, quantity: 2 }
      { productId: 10, quantity: 1 }
    ]
  }) {
    order {
      id
      status
      totalAmount
      items {
        product { name }
        quantity
        subtotal
      }
      payment { status amount }
    }
  }
}
```

### Update order status (enforced transitions)

```graphql
mutation {
  updateOrderStatus(input: {
    orderId: 3
    status: "shipped"
  }) {
    order {
      id
      status
    }
  }
}
```

### Mark payment as paid

```graphql
mutation {
  updatePayment(input: {
    orderId: 3
    status: "paid"
  }) {
    payment {
      id
      status
      paidAt
    }
  }
}
```

### Create a new product

```graphql
mutation {
  createProduct(input: {
    sellerId: 1
    name: "Webcam HD"
    category: "electronics"
    price: 59.99
    stock: 20
  }) {
    product {
      id
      name
      price
    }
  }
}
```

## All Available Operations

### Queries
| Query | Arguments | Description |
|-------|-----------|-------------|
| `seller(id)` | `id: Int!` | Get seller with products and total sales |
| `sellers` | — | List all sellers |
| `product(id)` | `id: Int!` | Get single product with seller info |
| `products` | `category, sellerId, inStock` | List/filter products |
| `customer(id)` | `id: Int!` | Get customer with order history |
| `customers` | — | List all customers |
| `order(id)` | `id: Int!` | Get order with items and payment |
| `orders` | `customerId, status` | List/filter orders |

### Mutations
| Mutation | Description |
|----------|-------------|
| `createSeller` | Register a new seller |
| `createProduct` | Add a product (validates seller exists) |
| `updateProduct` | Update product name, price, or stock |
| `deleteProduct` | Remove a product |
| `createCustomer` | Register a new customer |
| `placeOrder` | Place order with items (validates stock, auto-calculates total, creates payment) |
| `updateOrderStatus` | Transition order status (placed → shipped → delivered) |
| `updatePayment` | Mark payment as paid |

## Seed Data

Running `python3 seed_data.py` creates:
- 4 sellers (TechGadgets, BookWorm, FashionHub, HomeEssentials)
- 11 products across categories (1 out-of-stock for testing)
- 3 customers
- 3 orders (delivered, shipped, placed)
- 7 order items
- 3 payments (2 paid, 1 pending)
