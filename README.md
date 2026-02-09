# Sakura Market API

An e-commerce backend built with **FastAPI**, **SQLAlchemy**, and **AWS S3**. Features a product catalog, shopping cart, order processing with inventory management, and a sakura-themed storefront frontend.

## Features

- **JWT Authentication** — register, login, and manage your session
- **Product Catalog** — browse products by category with image support
- **Shopping Cart** — add, update, and remove items with stock validation
- **Order Processing** — checkout with atomic inventory deduction and order history
- **AWS S3 Integration** — upload product images to S3 (optional, works without AWS)
- **Storefront Frontend** — interactive shopping UI with animations

## Tech Stack

Python, FastAPI, SQLAlchemy, Pydantic, SQLite, JWT, bcrypt, boto3 (AWS S3)

## Quick Start

```bash
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

Open **http://localhost:8000/docs** for the Swagger UI, or open `frontend/index.html` for the storefront.

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Create account | No |
| POST | `/auth/login` | Get JWT token | No |
| GET | `/products` | List products (filter by ?category=) | No |
| GET | `/products/{id}` | Product detail | No |
| GET | `/products/categories/list` | List all categories | No |
| POST | `/products/{id}/upload` | Upload image to S3 | Yes |
| POST | `/cart/add` | Add item to cart | Yes |
| GET | `/cart` | View cart | Yes |
| PUT | `/cart/{item_id}` | Update quantity | Yes |
| DELETE | `/cart/{item_id}` | Remove from cart | Yes |
| POST | `/orders/checkout` | Place order | Yes |
| GET | `/orders` | Order history | Yes |
| GET | `/orders/{id}` | Order detail | Yes |
