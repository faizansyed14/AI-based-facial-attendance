from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class Employee(Base):
    __tablename__ = 'employees'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    department = Column(String(50), nullable=False)
    photo_path = Column(String(255))
    face_encoding_path = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship with attendance
    attendances = relationship("Attendance", back_populates="employee", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'department': self.department,
            'photo_path': self.photo_path,
            'face_encoding_path': self.face_encoding_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Attendance(Base):
    __tablename__ = 'attendance'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), nullable=False)
    date = Column(String(10), nullable=False)  # Format: YYYY-MM-DD
    time_in = Column(String(8))  # Format: HH:MM:SS
    time_out = Column(String(8))  # Format: HH:MM:SS
    status = Column(String(20), default='present')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship with employee
    employee = relationship("Employee", back_populates="attendances")
    
    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.name if self.employee else None,
            'employee_email': self.employee.email if self.employee else None,
            'employee_department': self.employee.department if self.employee else None,
            'date': self.date,
            'time_in': self.time_in,
            'time_out': self.time_out,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
