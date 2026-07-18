from sqlalchemy import Column, ForeignKey, Integer, String, BigInteger
from sqlalchemy.orm import relationship
from app.config.database import Base

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String(100), nullable=False)

    users = relationship("User", back_populates="role")


class Region(Base):
    __tablename__ = "regions"

    id = Column(String(100), primary_key=True)
    description = Column(String(255), nullable=True)


class User(Base):
    __tablename__ = "users"

    id = Column(String(100), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    username = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    password = Column(String(255), nullable=False)
    company_name = Column(String(255), nullable=False)
    region_id = Column(String(100), ForeignKey("regions.id"), nullable=True)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)

    role = relationship("Role", back_populates="users")
    contacts = relationship("Contact", back_populates="owner", cascade="all, delete-orphan")


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(String(100), primary_key=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=True)
    email = Column(String(100), nullable=True)
    phone = Column(String(100), nullable=True)
    user_id = Column(String(100), ForeignKey("users.id"), nullable=False)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)

    owner = relationship("User", back_populates="contacts")
    addresses = relationship("Address", back_populates="contact", cascade="all, delete-orphan", lazy="joined")


class Address(Base):
    __tablename__ = "addresses"

    id = Column(String(100), primary_key=True)
    contact_id = Column(String(100), ForeignKey("contacts.id"), nullable=False)
    street = Column(String(255), nullable=True)
    city = Column(String(255), nullable=True)
    province = Column(String(255), nullable=True)
    postal_code = Column(String(10), nullable=True)
    country = Column(String(100), nullable=True)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)

    contact = relationship("Contact", back_populates="addresses")
