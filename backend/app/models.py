import datetime
from sqlalchemy import Column, Integer, Float, String, Text, Boolean, DateTime, ForeignKey, Date
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), default="User")
    email = Column(String(120), unique=True, index=True, default="user@vitalagent.local")
    age = Column(Integer, default=32)
    sex = Column(String(20), default="prefer_not_to_say")
    height_cm = Column(Float, default=175.0)
    weight_kg = Column(Float, default=74.0)
    primary_goal = Column(String(100), default="improve_energy_and_sleep")  # weight_loss, muscle_gain, cardiovascular_health, energy
    diet_type = Column(String(50), default="balanced")  # vegetarian, vegan, non_veg, keto, mediterranean
    activity_level = Column(String(50), default="moderate")  # sedentary, light, moderate, active, very_active
    known_conditions = Column(Text, default="None")
    allergies = Column(Text, default="None")
    consent_data_processing = Column(Boolean, default=True)
    consent_dpdp_act = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    metrics = relationship("Metric", back_populates="user", cascade="all, delete-orphan")
    meals = relationship("Meal", back_populates="user", cascade="all, delete-orphan")
    scores = relationship("HealthScore", back_populates="user", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="user", cascade="all, delete-orphan")
    reminders = relationship("Reminder", back_populates="user", cascade="all, delete-orphan")

class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    source = Column(String(50))  # google_health_connect, apple_healthkit, fitbit, manual_entry
    device_name = Column(String(100), default="Smartphone Sensor Hub")
    is_connected = Column(Boolean, default=True)
    last_sync = Column(DateTime, default=datetime.datetime.utcnow)

class Metric(Base):
    __tablename__ = "metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    metric_type = Column(String(50), index=True)  # steps, sleep_hours, resting_hr, hrv, active_minutes, spo2, blood_pressure, weight, water_ml, stress_level
    value = Column(Float, nullable=False)
    unit = Column(String(30))
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    source = Column(String(50), default="manual_or_wearable")
    
    user = relationship("User", back_populates="metrics")

class Meal(Base):
    __tablename__ = "meals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    meal_name = Column(String(150), nullable=False)
    meal_type = Column(String(50), default="lunch")  # breakfast, lunch, dinner, snack
    calories = Column(Float, default=0.0)
    protein_g = Column(Float, default=0.0)
    carbs_g = Column(Float, default=0.0)
    fat_g = Column(Float, default=0.0)
    fiber_g = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    notes = Column(Text, nullable=True)
    
    user = relationship("User", back_populates="meals")

class HealthScore(Base):
    __tablename__ = "health_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    date = Column(Date, default=datetime.date.today, index=True)
    overall_score = Column(Float, nullable=False)
    activity_subscore = Column(Float, nullable=False)
    sleep_subscore = Column(Float, nullable=False)
    nutrition_subscore = Column(Float, nullable=False)
    heart_subscore = Column(Float, nullable=False)
    body_subscore = Column(Float, nullable=False)
    mental_subscore = Column(Float, nullable=False)
    explanation = Column(Text, nullable=False)
    top_wins = Column(Text, default="[]")       # JSON string
    problem_areas = Column(Text, default="[]")  # JSON string
    calculated_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="scores")

class Recommendation(Base):
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    title = Column(String(150), nullable=False)
    text = Column(Text, nullable=False)
    category = Column(String(50))  # sleep, activity, nutrition, heart, mental
    reason = Column(Text, nullable=False)
    priority = Column(String(20), default="medium")  # high, medium, low
    status = Column(String(30), default="pending")  # pending, accepted, completed, dismissed
    outcome = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="recommendations")

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    title = Column(String(150), default="Health Coaching Session")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), index=True)
    role = Column(String(30))  # user, assistant, system
    content = Column(Text, nullable=False)
    tool_calls = Column(Text, default="[]")       # JSON array of tools used
    agents_invoked = Column(Text, default="[]")   # JSON array of specialist agents
    citations = Column(Text, default="[]")        # User metrics cited
    is_red_flag = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    conversation = relationship("Conversation", back_populates="messages")

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    alert_type = Column(String(50))  # red_flag_medical, elevated_rhr, poor_sleep_streak, severe_calorie_deficit
    severity = Column(String(30), default="warning")  # info, warning, emergency_red_flag
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    action_taken = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="alerts")

class Reminder(Base):
    __tablename__ = "reminders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    title = Column(String(150), nullable=False)
    reminder_type = Column(String(50))  # hydration, walk_break, bedtime, evening_reflection
    scheduled_time = Column(String(20))  # e.g. "09:00", "14:30", "22:00"
    is_active = Column(Boolean, default=True)
    frequency = Column(String(30), default="daily")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="reminders")
