from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware  # <-- 1. Import this
from sqlalchemy.orm import Session
from database import SessionLocal, init_db
from models import Item, User, SubscriptionTier
from scraper import search_pazaruvaj
from datetime import datetime, timedelta
from pydantic import BaseModel

app = FastAPI()

# --- 2. ADD THIS SECURITY PASS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows ALL connections (Fixes Network Error)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ---------------------------------

# 3. Start Database
init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ItemCreate(BaseModel):
    name: str
    url: str
    price: float
    user_id: int

@app.get("/")
def home():
    return {"status": "PazarTracker is Online 🟢"}

@app.get("/search/{query}")
def search_online(query: str):
    return search_pazaruvaj(query)

@app.post("/add-item/")
def add_item(item: ItemCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == item.user_id).first()
    if not user:
        user = User(id=item.user_id, email="test@example.com")
        db.add(user)
        db.commit()

    new_item = Item(
        name=item.name,
        url=item.url,
        current_min_price=item.price,
        current_max_price=item.price,
        lowest_ever_price=item.price,
        price_history=[{"date": datetime.utcnow().isoformat(), "price": item.price}],
        owner_id=user.id
    )
    db.add(new_item)
    db.commit()
    return {"message": "Tracking started!", "item": item.name}

@app.get("/my-items/{user_id}")
def get_my_items(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        # Create dummy user if missing to prevent errors
        user = User(id=user_id, email="test@example.com")
        db.add(user)
        db.commit()

    # Subscription Logic
    days_since_signup = (datetime.utcnow() - user.trial_start_date).days
    if user.tier == SubscriptionTier.TRIAL and days_since_signup > 7:
        user.tier = SubscriptionTier.EXPIRED
        db.commit()

    response_data = []
    items = db.query(Item).filter(Item.owner_id == user.id).all()

    for item in items:
        history = item.price_history
        status_msg = "Full Access"

        if user.tier == SubscriptionTier.EXPIRED:
            history = []
            status_msg = "🔒 EXPIRED"
        elif user.tier == SubscriptionTier.STANDARD:
            week_ago = datetime.utcnow() - timedelta(days=7)
            history = [h for h in history if datetime.fromisoformat(h['date']) >= week_ago]
            status_msg = "Standard Plan"

        response_data.append({
            "id": item.id,
            "name": item.name,
            "url": item.url,
            "current_price": item.current_min_price,
            "lowest_ever": item.lowest_ever_price,
            "history": history,
            "account_status": status_msg
        })

    return response_data