# app/db/models.py
from sqlalchemy import (
    Column, Integer, String, Boolean, Float, DateTime, Date, Time, Enum,
    Text, ForeignKey, UniqueConstraint, DECIMAL
)
from sqlalchemy.orm import relationship
from datetime import datetime
from .session import Base

# Enums (strings)
BatchStatusEnum = ("Created", "Pending For QC", "Issue Reported", "Ready To Transport", "In Transit", "Active", "Completed")
ShiftEnum = ("Morning", "AfterNoon", "Night")
IssueTypeEnum = ("Expired", "Defect With Item", "Other")
ActionTakenEnum = ("Not For Sale", "Returned", "Callback")
SeverityEnum = ("Low", "Medium", "High")
BoxEventTypeEnum = ("created", "transported", "shop_received", "issue_reported", "repaired")

def now():
    return datetime.utcnow()

class Company(Base):
    __tablename__ = "tbl_company"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    users = relationship("User", back_populates="company")
    products = relationship("Product", back_populates="company")
    locations = relationship("Location", back_populates="company")
    qc_templates = relationship("QCTemplate", back_populates="company")
    quality_checks = relationship("QualityCheck", back_populates="company")
    batches = relationship("Batch", back_populates="company")
    nutritional_facts = relationship("NutritionalFacts", back_populates="company")

class User(Base):
    __tablename__ = "tbl_user"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    email = Column(String(200), nullable=False, unique=True)
    role = Column(String(50), nullable=True)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company", back_populates="users")
    created_qc_templates = relationship("QCTemplate", foreign_keys="QCTemplate.fk_created_by")
    created_quality_checks = relationship("QualityCheck", foreign_keys="QualityCheck.fk_created_by")
    chef_batches = relationship("Batch", foreign_keys="Batch.fk_chef_id")
    created_batches = relationship("Batch", foreign_keys="Batch.fk_created_by")

class Product(Base):
    __tablename__ = "tbl_product"
    id = Column(Integer, primary_key=True)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    product_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    is_blocked = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company", back_populates="products")
    product_ingredients = relationship("ProductIngredient", back_populates="product")
    nutritional_facts = relationship("NutritionalFacts", back_populates="product")
    batches = relationship("Batch", back_populates="product")

class Location(Base):
    __tablename__ = "tbl_batch_locations"
    id = Column(Integer, primary_key=True)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    location_name = Column(String(200), nullable=False)
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    is_blocked = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company", back_populates="locations")
    batches = relationship("Batch", back_populates="location")

class QCTemplate(Base):
    __tablename__ = "tbl_qc_template"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id", ondelete="CASCADE"), nullable=False)
    is_deleted = Column(Boolean, default=False)
    fk_created_by = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company", back_populates="qc_templates")
    created_by = relationship("User", foreign_keys=[fk_created_by])
    quality_checks = relationship("QualityCheck", back_populates="qc_template")
    batches = relationship("Batch", back_populates="qc_template")

class QualityCheck(Base):
    __tablename__ = "tbl_quality_check"
    id = Column(Integer, primary_key=True)
    fk_qc_template_id = Column(Integer, ForeignKey("tbl_qc_template.id"), nullable=False)
    field = Column(String(200), nullable=False)
    expected_value = Column(String(200), nullable=True)
    is_deleted = Column(Boolean, default=False)
    fk_created_by = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id", ondelete="CASCADE"), nullable=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    qc_template = relationship("QCTemplate", back_populates="quality_checks")
    company = relationship("Company", back_populates="quality_checks")
    created_by = relationship("User", foreign_keys=[fk_created_by])
    chef_check_values = relationship("ChefCheckValue", back_populates="quality_check")
    qc_check_values = relationship("QCCheckValue", back_populates="quality_check")

class Batch(Base):
    __tablename__ = "tbl_batch"
    id = Column(Integer, primary_key=True)
    fk_qc_template_id = Column(Integer, ForeignKey("tbl_qc_template.id"), nullable=True)
    status = Column(Enum(*BatchStatusEnum, name="batch_status"), default="Created")
    quantity = Column(Float, nullable=True)
    selled_quantity = Column(Float, nullable=True)
    transport_quantity = Column(Float, nullable=True)
    returned_quantity = Column(Float, nullable=True)
    expired_quantity = Column(Float, nullable=True)
    fk_chef_id = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    shift = Column(Enum(*ShiftEnum, name="shift_enum"), nullable=True)
    fk_location_id = Column(Integer, ForeignKey("tbl_batch_locations.id"), nullable=True)
    fk_product_id = Column(Integer, ForeignKey("tbl_product.id"), nullable=True)
    note = Column(String, nullable=True)
    production_date = Column(Date, nullable=False)
    production_time = Column(Time, nullable=False)
    expiry_date = Column(Date, nullable=False)
    batch_number = Column(String(200), unique=True, nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    qc_verification = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    fk_created_by = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company", back_populates="batches")
    qc_template = relationship("QCTemplate", back_populates="batches")
    chef = relationship("User", foreign_keys=[fk_chef_id])
    created_by = relationship("User", foreign_keys=[fk_created_by])
    location = relationship("Location", back_populates="batches")
    product = relationship("Product", back_populates="batches")
    histories = relationship("BatchHistory", back_populates="batch", cascade="all, delete-orphan")
    boxes = relationship("Box", back_populates="batch")
    issues = relationship("BatchIssue", back_populates="batch")
    critical_findings = relationship("CriticalFinding", back_populates="batch")
    chef_check_values = relationship("ChefCheckValue", back_populates="batch")
    qc_check_values = relationship("QCCheckValue", back_populates="batch")
    batch_ingredients = relationship("BatchIngredient", back_populates="batch")
    batch_teams = relationship("BatchTeam", back_populates="batch")
    quality_managers = relationship("BatchQualityManager", back_populates="batch")

class BatchHistory(Base):
    __tablename__ = "tbl_batch_history"
    id = Column(Integer, primary_key=True)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id", ondelete="CASCADE"), nullable=False)
    batch_number = Column(String(200), unique=True, nullable=False)
    sequence_number = Column(Integer, nullable=False)
    quantity = Column(Float, nullable=False)
    is_issue_reported = Column(Boolean, default=False)
    is_received = Column(Boolean, default=False)
    location = Column(String, nullable=True)
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)

    __table_args__ = (UniqueConstraint("fk_batch_id", "sequence_number", name="uq_batch_seq"),)
    
    # Relationships
    batch = relationship("Batch", back_populates="histories")

class Box(Base):
    __tablename__ = "tbl_box"
    id = Column(Integer, primary_key=True)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id", ondelete="CASCADE"), nullable=False)
    batch_number = Column(String(200), nullable=False)
    sequence_number = Column(Integer, nullable=False)
    quantity = Column(Float, nullable=False)
    is_issue_reported = Column(Boolean, default=False)
    is_received = Column(Boolean, default=False)
    location = Column(String, nullable=True)
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)

    __table_args__ = (UniqueConstraint("fk_batch_id", "sequence_number", name="uq_box_batch_seq"),)

    # Relationships
    batch = relationship("Batch", back_populates="boxes")
    events = relationship("BoxEvent", back_populates="box", cascade="all, delete-orphan")

class BoxEvent(Base):
    __tablename__ = "tbl_box_event"
    id = Column(Integer, primary_key=True)
    fk_box_id = Column(Integer, ForeignKey("tbl_box.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(Enum(*BoxEventTypeEnum, name="box_event_type"), nullable=False)
    description = Column(String, nullable=True)
    fk_created_by = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    quantity = Column(Float, nullable=True)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)

    # Relationships
    box = relationship("Box", back_populates="events")
    created_by = relationship("User")
    company = relationship("Company")

class BatchIssue(Base):
    __tablename__ = "tbl_batch_issue"
    id = Column(Integer, primary_key=True)
    issue_type = Column(Enum(*IssueTypeEnum, name="issue_type_enum"), nullable=True)
    description = Column(String, nullable=True)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id"), nullable=False)
    action_taken = Column(Enum(*ActionTakenEnum, name="action_taken_enum"), nullable=True)
    fk_reported_by = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    batch = relationship("Batch", back_populates="issues")
    reported_by = relationship("User")
    company = relationship("Company")

class CriticalFinding(Base):
    __tablename__ = "tbl_critical_findings"
    id = Column(Integer, primary_key=True)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    quantity = Column(Float, nullable=True)
    fk_created_by = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    status = Column(String, nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    batch = relationship("Batch", back_populates="critical_findings")
    created_by = relationship("User")
    company = relationship("Company")

class BatchProductIngredient(Base):
    __tablename__ = "tbl_batch_product_ingredients"
    id = Column(Integer, primary_key=True)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    name = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company")
    product_ingredients = relationship("ProductIngredient", back_populates="batch_product_ingredient")

class ProductIngredient(Base):
    __tablename__ = "tbl_product_ingredient"
    id = Column(Integer, primary_key=True)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    fk_product_id = Column(Integer, ForeignKey("tbl_product.id"), nullable=False)
    fk_batch_product_ingredient_id = Column(Integer, ForeignKey("tbl_batch_product_ingredients.id"), nullable=False)
    quantity = Column(DECIMAL, nullable=False)
    unit = Column(String, nullable=True)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company")
    product = relationship("Product", back_populates="product_ingredients")
    batch_product_ingredient = relationship("BatchProductIngredient", back_populates="product_ingredients")
    batch_ingredients = relationship("BatchIngredient", back_populates="product_ingredient")

class BatchIngredient(Base):
    __tablename__ = "tbl_batch_ingredient"
    id = Column(Integer, primary_key=True)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id"), nullable=False)
    fk_product_ingredient_id = Column(Integer, ForeignKey("tbl_product_ingredient.id"), nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    value = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    batch = relationship("Batch", back_populates="batch_ingredients")
    product_ingredient = relationship("ProductIngredient", back_populates="batch_ingredients")
    company = relationship("Company")

class TeamMember(Base):
    __tablename__ = "tbl_team_members"
    id = Column(Integer, primary_key=True)
    employee_name = Column(String, nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company")
    batch_teams = relationship("BatchTeam", back_populates="team_member")

class BatchTeam(Base):
    __tablename__ = "tbl_batch_team"
    id = Column(Integer, primary_key=True)
    team_member_id = Column(Integer, ForeignKey("tbl_team_members.id"), nullable=False)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id", ondelete="CASCADE"), nullable=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    team_member = relationship("TeamMember", back_populates="batch_teams")
    batch = relationship("Batch", back_populates="batch_teams")

class BatchQualityManager(Base):
    __tablename__ = "tbl_batch_quality_manager"
    id = Column(Integer, primary_key=True)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id"), nullable=False)
    fk_user_id = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    description = Column(Text, nullable=True)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)

    # Relationships
    company = relationship("Company")
    batch = relationship("Batch", back_populates="quality_managers")
    user = relationship("User")

class NutritionalFacts(Base):
    __tablename__ = "tbl_nutritional_facts"
    id = Column(Integer, primary_key=True)
    fk_product_id = Column(Integer, ForeignKey("tbl_product.id"), nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    calories = Column(Float, nullable=False)
    label = Column(String, nullable=True)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)

    # Relationships
    product = relationship("Product", back_populates="nutritional_facts")
    company = relationship("Company", back_populates="nutritional_facts")
    nutritional_values = relationship("NutritionalFactsValue", back_populates="nutritional_facts", cascade="all, delete-orphan")

class NutritionalFactsValue(Base):
    __tablename__ = "tbl_nutritional_facts_value"
    id = Column(Integer, primary_key=True)
    fk_nutritional_facts_id = Column(Integer, ForeignKey("tbl_nutritional_facts.id", ondelete="CASCADE"), nullable=False)
    fk_company_id = Column(Integer, ForeignKey("tbl_company.id"), nullable=False)
    field = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)

    # Relationships
    nutritional_facts = relationship("NutritionalFacts", back_populates="nutritional_values")
    company = relationship("Company")

class ChefCheckValue(Base):
    __tablename__ = "tbl_chef_check_value"
    id = Column(Integer, primary_key=True)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id"), nullable=False)
    fk_check_id = Column(Integer, ForeignKey("tbl_quality_check.id"), nullable=True)
    fk_chef_id = Column(Integer, ForeignKey("tbl_user.id"), nullable=False)
    value = Column(String, nullable=False)
    custom_check = Column(String, nullable=True)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    batch = relationship("Batch", back_populates="chef_check_values")
    quality_check = relationship("QualityCheck", back_populates="chef_check_values")
    chef = relationship("User")

class QCCheckValue(Base):
    __tablename__ = "tbl_qc_check_value"
    id = Column(Integer, primary_key=True)
    fk_batch_id = Column(Integer, ForeignKey("tbl_batch.id"), nullable=False)
    fk_check_id = Column(Integer, ForeignKey("tbl_quality_check.id"), nullable=True)
    fk_qc_user_id = Column(Integer, ForeignKey("tbl_user.id"), nullable=True)
    value = Column(String, nullable=True)
    custom_check = Column(String, nullable=True)
    custom_chef_check = Column(String, nullable=True)
    is_deleted = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=now)
    updatedAt = Column(DateTime, default=now, onupdate=now)

    # Relationships
    batch = relationship("Batch", back_populates="qc_check_values")
    quality_check = relationship("QualityCheck", back_populates="qc_check_values")
    qc_user = relationship("User")