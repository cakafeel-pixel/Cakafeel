"""
Notice and notice document tables
"""
from sqlalchemy import (
    Column, String, Boolean, DateTime, Text, Integer,
    Numeric, ForeignKey, Enum as PgEnum, JSON, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.db.database import Base


class RiskLevel(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class NoticeStatus(str, enum.Enum):
    NEW = "new"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    REPLY_FILED = "reply_filed"
    CLOSED = "closed"
    OVERDUE = "overdue"


class NoticeType(str, enum.Enum):
    DEMAND_NOTICE = "demand_notice"
    SHOW_CAUSE = "show_cause"
    SCRUTINY = "scrutiny"
    ASSESSMENT = "assessment"
    REGISTRATION = "registration"
    REFUND = "refund"
    GENERAL = "general"
    ORDER = "order"
    APPEAL = "appeal"
    OTHER = "other"


class Notice(Base):
    __tablename__ = "notices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id", ondelete="CASCADE"), nullable=False, index=True)

    # Core identifiers
    notice_number = Column(String(100), nullable=False, index=True)
    arn = Column(String(100), index=True)           # Application Reference Number
    din = Column(String(50), index=True)             # Document Identification Number
    arn_date = Column(DateTime(timezone=True))

    # Classification
    notice_type = Column(PgEnum(NoticeType), default=NoticeType.OTHER)
    form_type = Column(String(50), index=True)       # DRC-01, ASMT-10, REG-17, etc.
    section = Column(String(100))                    # Section of GST law
    subject = Column(Text)
    description = Column(Text)

    # Dates
    notice_date = Column(DateTime(timezone=True))
    reply_due_date = Column(DateTime(timezone=True), index=True)
    personal_hearing_date = Column(DateTime(timezone=True))

    # Authority
    issuing_authority = Column(String(255))
    jurisdiction = Column(String(255))

    # Tax period
    tax_period_from = Column(String(20))
    tax_period_to = Column(String(20))
    financial_year = Column(String(10), index=True)

    # Amounts (in INR)
    igst_amount = Column(Numeric(15, 2), default=0)
    cgst_amount = Column(Numeric(15, 2), default=0)
    sgst_amount = Column(Numeric(15, 2), default=0)
    cess_amount = Column(Numeric(15, 2), default=0)
    interest_amount = Column(Numeric(15, 2), default=0)
    penalty_amount = Column(Numeric(15, 2), default=0)
    total_demand = Column(Numeric(15, 2), default=0)

    # Risk & Status
    risk_level = Column(PgEnum(RiskLevel), default=RiskLevel.MEDIUM, nullable=False, index=True)
    status = Column(PgEnum(NoticeStatus), default=NoticeStatus.NEW, nullable=False, index=True)

    # AI Analysis results
    ai_summary = Column(Text)
    ai_key_issues = Column(JSON)               # list of strings
    ai_action_required = Column(JSON)          # list of strings
    ai_documents_needed = Column(JSON)         # list of strings
    ai_response_strategy = Column(Text)
    ai_risk_justification = Column(Text)
    ai_analyzed_at = Column(DateTime(timezone=True))

    # Portal section where found
    portal_section = Column(String(100))       # notices_orders / reg_notices / additional_comms

    # Raw scraped data
    raw_data = Column(JSON)

    # Alert sent
    alert_sent = Column(Boolean, default=False)
    alert_sent_at = Column(DateTime(timezone=True))

    # Deduplication hash
    content_hash = Column(String(64), index=True)  # SHA-256 of key fields

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    client = relationship("Client", back_populates="notices")
    documents = relationship("NoticeDocument", back_populates="notice", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_notices_client_form", "client_id", "form_type"),
        Index("ix_notices_client_date", "client_id", "notice_date"),
        Index("ix_notices_due_date", "reply_due_date", "status"),
    )

    def __repr__(self):
        return f"<Notice {self.notice_number} [{self.form_type}] {self.risk_level}>"


class NoticeDocument(Base):
    __tablename__ = "notice_documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    notice_id = Column(UUID(as_uuid=True), ForeignKey("notices.id", ondelete="CASCADE"), nullable=False, index=True)

    filename = Column(String(500), nullable=False)
    original_filename = Column(String(500))
    file_path = Column(Text, nullable=False)        # relative path under downloads/
    file_size = Column(Integer)
    file_hash = Column(String(64))                  # SHA-256 checksum
    mime_type = Column(String(100))

    portal_url = Column(Text)                       # Original download URL on GST portal
    document_type = Column(String(100))             # notice_pdf / order_pdf / attachment

    # OCR extracted text
    ocr_text = Column(Text)
    ocr_processed = Column(Boolean, default=False)

    downloaded_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    notice = relationship("Notice", back_populates="documents")
