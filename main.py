from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# =========================================================
# GAMEORA BACKEND V1
# =========================================================

app = FastAPI(
    title="Gameora API",
    description="Backend API for Gameora Gaming Marketplace",
    version="1.1.0",
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# TEMPORARY IN-MEMORY DATABASE
# =========================================================
# للتجربة فقط.
# لاحقًا هننقل البيانات إلى PostgreSQL / Supabase.

games = [
    {
        "id": 1,
        "name": "Free Fire",
        "slug": "free-fire",
        "category": "Battle Royale",
        "active": True,
    },
    {
        "id": 2,
        "name": "PUBG Mobile",
        "slug": "pubg-mobile",
        "category": "Battle Royale",
        "active": True,
    },
    {
        "id": 3,
        "name": "Roblox",
        "slug": "roblox",
        "category": "Adventure",
        "active": True,
    },
    {
        "id": 4,
        "name": "Fortnite",
        "slug": "fortnite",
        "category": "Battle Royale",
        "active": True,
    },
]


sellers = [
    {
        "id": 1,
        "name": "Ahmed Store",
        "username": "ahmed_store",
        "rating": 4.9,
        "orders": 1284,
        "verified": True,
    },
    {
        "id": 2,
        "name": "Game Store",
        "username": "game_store",
        "rating": 4.8,
        "orders": 963,
        "verified": True,
    },
    {
        "id": 3,
        "name": "Gaming X",
        "username": "gaming_x",
        "rating": 4.8,
        "orders": 741,
        "verified": True,
    },
]


products = [
    {
        "id": 1,
        "title": "Gaming Service",
        "description": "Premium gaming service from a verified seller.",
        "price": 80.0,
        "old_price": 100.0,
        "currency": "EGP",
        "game_id": 1,
        "seller_id": 1,
        "verified": True,
        "active": True,
    },
    {
        "id": 2,
        "title": "Game Credits",
        "description": "Fast and secure game credit delivery.",
        "price": 150.0,
        "old_price": 180.0,
        "currency": "EGP",
        "game_id": 2,
        "seller_id": 2,
        "verified": True,
        "active": True,
    },
    {
        "id": 3,
        "title": "Roblox Credits",
        "description": "Robux delivery from a verified seller.",
        "price": 120.0,
        "old_price": 140.0,
        "currency": "EGP",
        "game_id": 3,
        "seller_id": 3,
        "verified": True,
        "active": True,
    },
]


users = []

wallets = {}

orders = []


# =========================================================
# ID HELPERS
# =========================================================

def next_id(items):
    if not items:
        return 1

    return max(item["id"] for item in items) + 1


# =========================================================
# MODELS
# =========================================================

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    username: str = Field(min_length=3, max_length=30)


class UserResponse(BaseModel):
    id: int
    name: str
    username: str
    created_at: str


class WalletResponse(BaseModel):
    user_id: int
    balance: float
    currency: str


class OrderCreate(BaseModel):
    user_id: int
    product_id: int


class WalletDeposit(BaseModel):
    user_id: int
    amount: float = Field(gt=0, le=100000)


# =========================================================
# ROOT
# =========================================================

@app.get("/")
def root():
    return {
        "name": "Gameora",
        "status": "online",
        "version": "1.1.0",
        "message": "Gameora Backend API is running",
    }


# =========================================================
# HEALTH
# =========================================================

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "gameora-backend",
        "version": "1.1.0",
        "timestamp": datetime.utcnow().isoformat(),
    }


# =========================================================
# GAMES
# =========================================================

@app.get("/api/games")
def get_games():
    return {
        "success": True,
        "count": len(games),
        "data": games,
    }


@app.get("/api/games/{game_id}")
def get_game(game_id: int):

    game = next(
        (game for game in games if game["id"] == game_id),
        None,
    )

    if not game:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        )

    return {
        "success": True,
        "data": game,
    }


# =========================================================
# SELLERS
# =========================================================

@app.get("/api/sellers")
def get_sellers():
    return {
        "success": True,
        "count": len(sellers),
        "data": sellers,
    }


@app.get("/api/sellers/{seller_id}")
def get_seller(seller_id: int):

    seller = next(
        (seller for seller in sellers if seller["id"] == seller_id),
        None,
    )

    if not seller:
        raise HTTPException(
            status_code=404,
            detail="Seller not found",
        )

    seller_products = [
        product
        for product in products
        if product["seller_id"] == seller_id
    ]

    return {
        "success": True,
        "data": {
            **seller,
            "products": seller_products,
        },
    }


# =========================================================
# PRODUCTS / MARKETPLACE
# =========================================================

@app.get("/api/products")
def get_products(
    game_id: Optional[int] = Query(default=None),
    seller_id: Optional[int] = Query(default=None),
    search: Optional[str] = Query(default=None),
):

    result = products.copy()

    if game_id is not None:
        result = [
            product
            for product in result
            if product["game_id"] == game_id
        ]

    if seller_id is not None:
        result = [
            product
            for product in result
            if product["seller_id"] == seller_id
        ]

    if search:
        search_value = search.lower().strip()

        result = [
            product
            for product in result
            if search_value in product["title"].lower()
            or search_value in product["description"].lower()
        ]

    return {
        "success": True,
        "count": len(result),
        "data": result,
    }


@app.get("/api/products/{product_id}")
def get_product(product_id: int):

    product = next(
        (
            product
            for product in products
            if product["id"] == product_id
        ),
        None,
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return {
        "success": True,
        "data": product,
    }


# =========================================================
# USERS
# =========================================================

@app.post("/api/users", response_model=UserResponse)
def create_user(user: UserCreate):

    username_exists = any(
        existing["username"].lower() == user.username.lower()
        for existing in users
    )

    if username_exists:
        raise HTTPException(
            status_code=409,
            detail="Username already exists",
        )

    new_user = {
        "id": next_id(users),
        "name": user.name,
        "username": user.username,
        "created_at": datetime.utcnow().isoformat(),
    }

    users.append(new_user)

    wallets[new_user["id"]] = {
        "balance": 0.0,
        "currency": "EGP",
    }

    return new_user


@app.get("/api/users")
def get_users():

    return {
        "success": True,
        "count": len(users),
        "data": users,
    }


@app.get("/api/users/{user_id}")
def get_user(user_id: int):

    user = next(
        (
            user
            for user in users
            if user["id"] == user_id
        ),
        None,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return {
        "success": True,
        "data": user,
    }


# =========================================================
# WALLET
# =========================================================

@app.get("/api/wallet/{user_id}", response_model=WalletResponse)
def get_wallet(user_id: int):

    if user_id not in wallets:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found",
        )

    wallet = wallets[user_id]

    return {
        "user_id": user_id,
        "balance": round(wallet["balance"], 2),
        "currency": wallet["currency"],
    }


@app.post("/api/wallet/deposit")
def deposit_wallet(deposit: WalletDeposit):

    if deposit.user_id not in wallets:
        raise HTTPException(
            status_code=404,
            detail="User wallet not found",
        )

    wallets[deposit.user_id]["balance"] += deposit.amount

    return {
        "success": True,
        "message": "Balance updated",
        "wallet": {
            "user_id": deposit.user_id,
            "balance": round(
                wallets[deposit.user_id]["balance"],
                2,
            ),
            "currency": "EGP",
        },
    }


# =========================================================
# ORDERS
# =========================================================

@app.post("/api/orders")
def create_order(order: OrderCreate):

    if order.user_id not in wallets:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    product = next(
        (
            product
            for product in products
            if product["id"] == order.product_id
            and product["active"]
        ),
        None,
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    wallet = wallets[order.user_id]

    if wallet["balance"] < product["price"]:
        raise HTTPException(
            status_code=400,
            detail="Insufficient wallet balance",
        )

    wallet["balance"] -= product["price"]

    new_order = {
        "id": next_id(orders),
        "user_id": order.user_id,
        "product_id": product["id"],
        "seller_id": product["seller_id"],
        "amount": product["price"],
        "currency": product["currency"],
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
    }

    orders.append(new_order)

    return {
        "success": True,
        "message": "Order created",
        "data": new_order,
    }


@app.get("/api/orders/{user_id}")
def get_user_orders(user_id: int):

    if user_id not in wallets:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    user_orders = [
        order
        for order in orders
        if order["user_id"] == user_id
    ]

    return {
        "success": True,
        "count": len(user_orders),
        "data": user_orders,
    }


# =========================================================
# SEARCH
# =========================================================

@app.get("/api/search")
def search(q: str = Query(min_length=1)):

    query = q.lower().strip()

    matched_games = [
        game
        for game in games
        if query in game["name"].lower()
        or query in game["category"].lower()
    ]

    matched_products = [
        product
        for product in products
        if query in product["title"].lower()
        or query in product["description"].lower()
    ]

    matched_sellers = [
        seller
        for seller in sellers
        if query in seller["name"].lower()
        or query in seller["username"].lower()
    ]

    return {
        "success": True,
        "query": q,
        "results": {
            "games": matched_games,
            "products": matched_products,
            "sellers": matched_sellers,
        },
    }

"requirements.txt"
