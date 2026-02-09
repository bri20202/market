import os
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import engine, get_db, Base
from app.models import User, Product, CartItem, Order, OrderItem
from app.schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    ProductResponse, CartAddRequest, CartUpdateRequest,
    CartItemResponse, CartResponse,
    OrderResponse, OrderSummaryResponse, OrderItemResponse,
)
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.s3 import upload_image
import uuid

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sakura Market API",
    description="E-commerce backend with product catalog, shopping cart, order processing, and AWS S3 image uploads.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@app.get("/", tags=["Root"])
def root():
    index = FRONTEND_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"name": "Sakura Market API", "version": "1.0.0", "docs": "/docs"}


# auth

@app.post("/auth/register", response_model=UserResponse, status_code=201, tags=["Auth"])
def register(body: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(username=body.username, email=body.email, hashed_password=hash_password(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=Token, tags=["Auth"])
def login(body: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return Token(access_token=create_access_token(user.id))


# products

@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def list_products(category: str | None = Query(None), db: Session = Depends(get_db)):
    query = db.query(Product)
    if category:
        query = query.filter(Product.category == category)
    return query.all()


@app.get("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/products/categories/list", response_model=list[str], tags=["Products"])
def list_categories(db: Session = Depends(get_db)):
    rows = db.query(Product.category).distinct().all()
    return [r[0] for r in rows]


@app.post("/products/{product_id}/upload", tags=["Products"])
def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    ext = file.filename.split(".")[-1] if file.filename else "jpg"
    filename = f"{uuid.uuid4().hex}.{ext}"
    contents = file.file.read()

    url = upload_image(contents, filename)
    if not url:
        raise HTTPException(status_code=500, detail="Image upload failed. Check AWS credentials.")

    product.image_url = url
    db.commit()
    return {"image_url": url}


# cart

@app.post("/cart/add", response_model=CartItemResponse, tags=["Cart"])
def add_to_cart(body: CartAddRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    product = db.query(Product).filter(Product.id == body.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock < body.quantity:
        raise HTTPException(status_code=400, detail=f"Only {product.stock} left in stock")

    existing = db.query(CartItem).filter(CartItem.user_id == user.id, CartItem.product_id == body.product_id).first()
    if existing:
        existing.quantity += body.quantity
        if existing.quantity > product.stock:
            raise HTTPException(status_code=400, detail=f"Only {product.stock} left in stock")
        db.commit()
        db.refresh(existing)
        item = existing
    else:
        item = CartItem(user_id=user.id, product_id=body.product_id, quantity=body.quantity)
        db.add(item)
        db.commit()
        db.refresh(item)

    return CartItemResponse(
        id=item.id,
        product_id=product.id,
        product_name=product.name,
        product_price=product.price,
        product_image=product.image_url,
        quantity=item.quantity,
        subtotal=round(product.price * item.quantity, 2),
    )


@app.get("/cart", response_model=CartResponse, tags=["Cart"])
def get_cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart_items = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    items = []
    total = 0.0
    for ci in cart_items:
        sub = round(ci.product.price * ci.quantity, 2)
        total += sub
        items.append(CartItemResponse(
            id=ci.id,
            product_id=ci.product.id,
            product_name=ci.product.name,
            product_price=ci.product.price,
            product_image=ci.product.image_url,
            quantity=ci.quantity,
            subtotal=sub,
        ))
    return CartResponse(items=items, total=round(total, 2), item_count=sum(i.quantity for i in items))


@app.put("/cart/{item_id}", response_model=CartItemResponse, tags=["Cart"])
def update_cart_item(item_id: int, body: CartUpdateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ci = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == user.id).first()
    if not ci:
        raise HTTPException(status_code=404, detail="Cart item not found")
    if body.quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be at least 1")
    if body.quantity > ci.product.stock:
        raise HTTPException(status_code=400, detail=f"Only {ci.product.stock} left in stock")

    ci.quantity = body.quantity
    db.commit()
    db.refresh(ci)
    return CartItemResponse(
        id=ci.id,
        product_id=ci.product.id,
        product_name=ci.product.name,
        product_price=ci.product.price,
        product_image=ci.product.image_url,
        quantity=ci.quantity,
        subtotal=round(ci.product.price * ci.quantity, 2),
    )


@app.delete("/cart/{item_id}", tags=["Cart"])
def remove_from_cart(item_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ci = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == user.id).first()
    if not ci:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(ci)
    db.commit()
    return {"detail": "Item removed from cart"}


# orders

@app.post("/orders/checkout", response_model=OrderResponse, tags=["Orders"])
def checkout(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart_items = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # validate stock for everything before processing
    for ci in cart_items:
        if ci.quantity > ci.product.stock:
            raise HTTPException(
                status_code=400,
                detail=f"Not enough stock for {ci.product.name} (requested {ci.quantity}, only {ci.product.stock} left)",
            )

    total = 0.0
    order = Order(user_id=user.id, total=0, status="confirmed")
    db.add(order)
    db.flush()

    order_items_out = []
    for ci in cart_items:
        price = ci.product.price
        sub = round(price * ci.quantity, 2)
        total += sub

        oi = OrderItem(order_id=order.id, product_id=ci.product_id, quantity=ci.quantity, price_at_purchase=price)
        db.add(oi)

        ci.product.stock -= ci.quantity

        order_items_out.append(OrderItemResponse(
            product_name=ci.product.name,
            quantity=ci.quantity,
            price_at_purchase=price,
            subtotal=sub,
        ))

    order.total = round(total, 2)

    # clear the cart
    for ci in cart_items:
        db.delete(ci)

    db.commit()
    db.refresh(order)

    return OrderResponse(
        id=order.id,
        total=order.total,
        status=order.status,
        created_at=order.created_at,
        items=order_items_out,
    )


@app.get("/orders", response_model=list[OrderSummaryResponse], tags=["Orders"])
def list_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    orders = db.query(Order).filter(Order.user_id == user.id).order_by(Order.created_at.desc()).all()
    return [
        OrderSummaryResponse(
            id=o.id,
            total=o.total,
            status=o.status,
            item_count=sum(oi.quantity for oi in o.items),
            created_at=o.created_at,
        )
        for o in orders
    ]


@app.get("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def get_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse(
        id=order.id,
        total=order.total,
        status=order.status,
        created_at=order.created_at,
        items=[
            OrderItemResponse(
                product_name=oi.product.name,
                quantity=oi.quantity,
                price_at_purchase=oi.price_at_purchase,
                subtotal=round(oi.price_at_purchase * oi.quantity, 2),
            )
            for oi in order.items
        ],
    )
