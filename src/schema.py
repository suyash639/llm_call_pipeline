from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

# Enums
class Category(str, Enum):
    TECH_SUPPORT = "tech_support"
    BILLING = "billing"
    PLAN_CHANGE = "plan_change"
    CANCELLATION = "cancellation"
    PRIVACY = "privacy"
    OTHER = "other"

class Sentiment(str, Enum):
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    POSITIVE = "positive"
    MIXED = "mixed"

class Status(str, Enum):
    RESOLVED = "resolved"
    PENDING = "pending"
    ESCALATED = "escalated"

class ActionType(str, Enum):
    TICKET_CREATED = "ticket_created"
    TECHNICIAN_SCHEDULED = "technician_scheduled"
    CREDIT_APPLIED = "credit_applied"
    PLAN_ACTIVATED = "plan_activated"
    EMAIL_SENT = "email_sent"
    SMS_SENT = "sms_sent"
    OTHER = "other"

class Risk(str, Enum):
    POSSIBLE_PRIVACY_ISSUE = "possible_privacy_issue"
    CUSTOMER_CHURN_RISK = "customer_churn_risk"
    MISSED_APPOINTMENT = "missed_appointment"
    BILLING_DISPUTE = "billing_dispute"
    OUTAGE = "outage"
    NONE = "none"

class Owner(str, Enum):
    AGENT = "agent"
    BILLING_TEAM = "billing_team"
    FIELD_TEAM = "field_team"
    SECURITY_TEAM = "security_team"
    CUSTOMER = "customer"

# Nested Models
class Action(BaseModel):
    type: ActionType
    details: str

class Followup(BaseModel):
    owner: Owner
    due: str = Field(..., description="Date in YYYY-MM-DD format")
    details: str

class Entities(BaseModel):
    case_ids: List[str] = Field(default_factory=list)
    plan_prices_inr: List[float] = Field(default_factory=list)
    time_windows: List[str] = Field(default_factory=list)
    dates: List[str] = Field(default_factory=list, description="Dates in YYYY-MM-DD format")

# Main Audit Model
class CallAudit(BaseModel):
    call_id: str
    category: Category
    summary: str = Field(..., min_length=10, description="1-3 sentences summary")
    customer_sentiment: Sentiment
    resolution_status: Status
    actions_taken: List[Action] = Field(default_factory=list)
    followups_required: List[Followup] = Field(default_factory=list)
    risk_flags: List[Risk] = Field(default_factory=list)
    entities: Entities = Field(default_factory=Entities)
    confidence: float = Field(..., ge=0.0, le=1.0)
