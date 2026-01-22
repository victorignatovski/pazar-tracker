from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import enum

class SubscriptionTier(str, enum.Enum):
    TRIAL = "trial"       # 7 Days Free
    EXPIRED = "expired"   # Non-paying after 7 days
    STANDARD = "standard" # €2/mo (Once a day updates)
    PRIORITY = "priority" # €10/mo (Updates every 4 hours)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    
    # Subscription Logic
    tier = Column(Enum(SubscriptionTier), default=SubscriptionTier.TRIAL)
    trial_start_date = Column(DateTime, default=datetime.utcnow)
    
    items = relationship("Item", back_populates="owner")

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    
    # 1. Product Info
    name = Column(String)
    url = Column(String) # Pazaruvaj Link
    image_url = Column(String, nullable=True)

    # 2. PRICE EMPHASIS
    current_min_price = Column(Float) # The Big Number
    current_max_price = Column(Float)
    lowest_ever_price = Column(Float) # "All Time Low"
    
    # 3. History (Stores list: [{"date": "2026-01-22", "price": 1200}])
    price_history = Column(JSON, default=list)
    last_checked = Column(DateTime, default=datetime.utcnow)

    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="items")