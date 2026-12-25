
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.database import Base


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    branch_id = Column(
        Integer,
        ForeignKey("branches.id"),
        nullable=True
    )

    employee_id = Column(String(30), unique=True, nullable=False)
    designation = Column(String(100), nullable=True)
    phone = Column(String(15), nullable=True)
    joining_date = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="staff_profile")
    branch = relationship("Branch", back_populates="staff_members")
