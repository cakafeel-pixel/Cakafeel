"""
Client master table — one row per GSTIN registration
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, Integer, Enum as PgEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.db.database import Base


class ClientStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class Client(Base):
    __tablename__ = "clients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    client_name = Column(String(255), nullable=False)
    gstin = Column(String(15), nullable=False, unique=True, index=True)
    trade_name = Column(String(255))

    # Encrypted portal credentials
    portal_username = Column(String(255), nullable=False)
    portal_password_enc = Column(Text, nullable=False)  # AES-256-GCM encrypted

    # Contact
    mobile = Column(String(20))
    email = Column(String(255))
    pan = Column(String(10))
    state_code = Column(String(5))

    # Status
    status = Column(PgEnum(ClientStatus), default=ClientStatus.ACTIVE, nullable=False)
    is_active = Column(Boolean, default=True)

    # Tracking
    last_login_at = Column(DateTime(timezone=True))
    last_notice_check_at = Column(DateTime(timezone=True))
    last_login_status = Column(String(50))  # success / failed / captcha_required

    # Notes
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    notices = relationship("Notice", back_populates="client", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="client", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Client {self.gstin} - {self.client_name}>"
