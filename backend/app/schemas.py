import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field

# User Schemas
class UserBase(BaseModel):
    name: str = "Bharat Sharma"
    email: str = "bharat@vitalagent.local"
    age: int = 35
    sex: str = "male"
    height_cm: float = 175.0
    weight_kg: float = 76.5
    primary_goal: str = "improve_energy_and_sleep"
    diet_type: str = "vegetarian"
    activity_level: str = "moderate"
    known_conditions: str = "Mild Hypertension"
    allergies: str = "None"
    consent_data_processing: bool = True
    consent_dpdp_act: bool = True

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    primary_goal: Optional[str] = None
    diet_type: Optional[str] = None
    activity_level: Optional[str] = None
    known_conditions: Optional[str] = None

class UserOut(UserBase):
    id: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# Metric Schemas
class MetricCreate(BaseModel):
    metric_type: str  # steps, sleep_hours, resting_hr, hrv, active_minutes, spo2, blood_pressure, weight, water_ml, stress_level
    value: float
    unit: str
    timestamp: Optional[datetime.datetime] = None
    source: str = "manual_entry"

class MetricOut(BaseModel):
    id: int
    metric_type: str
    value: float
    unit: str
    timestamp: datetime.datetime
    source: str

    class Config:
        from_attributes = True

class BatchMetricIngest(BaseModel):
    user_id: int = 1
    metrics: list[MetricCreate]

# Meal Schemas
class MealCreate(BaseModel):
    meal_name: str
    meal_type: str = "lunch"
    calories: float = 0.0
    protein_g: float = 0.0
    carbs_g: float = 0.0
    fat_g: float = 0.0
    fiber_g: float = 0.0
    notes: Optional[str] = None
    timestamp: Optional[datetime.datetime] = None

class MealOut(MealCreate):
    id: int
    timestamp: datetime.datetime

    class Config:
        from_attributes = True

# Health Score Schemas
class SubScoreItem(BaseModel):
    name: str
    score: float
    weight_pct: int
    status: str  # optimal, fair, needs_attention
    key_metric: str
    explanation: str

class HealthScoreOut(BaseModel):
    id: Optional[int] = None
    date: str
    overall_score: float
    status: str  # Excellent, Good, Fair, Needs Attention
    subscores: list[SubScoreItem]
    explanation: str
    top_wins: list[str]
    problem_areas: list[str]
    calculated_at: datetime.datetime

# Recommendations
class RecommendationOut(BaseModel):
    id: int
    title: str
    text: str
    category: str
    reason: str
    priority: str
    status: str
    outcome: Optional[str] = None
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# Chat Schemas
class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str
    user_id: int = 1

class AgentTraceStep(BaseModel):
    agent: str
    action: str
    detail: str

class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    agents_invoked: list[str]
    tool_calls: list[str]
    data_citations: list[str]
    is_red_flag: bool
    agent_traces: list[AgentTraceStep]
    disclaimer: str

# Alerts & Reminders
class AlertOut(BaseModel):
    id: int
    alert_type: str
    severity: str
    title: str
    message: str
    action_taken: Optional[str] = None
    created_at: datetime.datetime

    class Config:
        from_attributes = True

class ReminderCreate(BaseModel):
    title: str
    reminder_type: str
    scheduled_time: str
    frequency: str = "daily"

class ReminderOut(ReminderCreate):
    id: int
    is_active: bool
    created_at: datetime.datetime

    class Config:
        from_attributes = True
