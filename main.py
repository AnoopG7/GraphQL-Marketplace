"""
Online Marketplace System - GraphQL API
========================================
A GraphQL API for managing sellers, products, customers, and orders.

Run with:  uvicorn main:app --reload
GraphiQL:  http://127.0.0.1:8000/graphql
"""

from fastapi import FastAPI
from starlette_graphene import GraphQLApp
from database import init_db
from schema import schema

# ── Initialize FastAPI ────────────────────────────────────
app = FastAPI(
    title="Online Marketplace System",
    description="GraphQL API for managing sellers, products, customers & orders",
    version="1.0.0",
)


# ── Create tables on startup ─────────────────────────────
@app.on_event("startup")
def on_startup():
    init_db()
    print("✓ Database tables created / verified")


# ── Mount GraphQL endpoint with GraphiQL UI ──────────────
app.mount("/graphql", GraphQLApp(schema=schema, graphiql=True))


# ── Health check ──────────────────────────────────────────
@app.get("/")
def root():
    return {
        "message": "Online Marketplace System API",
        "graphql": "/graphql",
        "docs": "/docs",
    }
