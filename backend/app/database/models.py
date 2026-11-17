"""
SQLAlchemy 2.0 ORM Models for ISL Recognition System
Defines schemas for sessions, predictions, assembled sentences, and model versions.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    ForeignKey, Text
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=True)
    is_guest = Column(Boolean, default=True)
    consent_storage = Column(Boolean, default=False, nullable=False) # Privacy: explicit consent required
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("RecognitionSession", back_populates="user", cascade="all, delete-orphan")

class ModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    version_tag = Column(String(50), unique=True, index=True, nullable=False)
    architecture = Column(String(100), nullable=False) # e.g. "Bidirectional LSTM"
    sequence_length = Column(Integer, default=30)
    feature_dim = Column(Integer, default=225)
    test_accuracy = Column(Float, nullable=True)
    test_f1_score = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    predictions = relationship("Prediction", back_populates="model_version")

class RecognitionSession(Base):
    __tablename__ = "recognition_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_uuid = Column(String(64), unique=True, index=True, nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    device_info = Column(String(255), nullable=True)

    user = relationship("User", back_populates="sessions")
    predictions = relationship("Prediction", back_populates="session", cascade="all, delete-orphan")
    sentences = relationship("Sentence", back_populates="session", cascade="all, delete-orphan")

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("recognition_sessions.id"), nullable=True)
    model_version_id = Column(Integer, ForeignKey("model_versions.id"), nullable=True)
    predicted_sign = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    class_id = Column(Integer, nullable=False)
    latency_ms = Column(Float, nullable=True)
    status = Column(String(50), default="recognized") # "recognized", "uncertain", "no_hands"
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("RecognitionSession", back_populates="predictions")
    model_version = relationship("ModelVersion", back_populates="predictions")

class Sentence(Base):
    __tablename__ = "sentences"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("recognition_sessions.id"), nullable=True)
    raw_sign_sequence = Column(Text, nullable=False) # e.g. "HELLO THANK_YOU"
    spoken_sentence = Column(Text, nullable=True)     # Synthesized English sentence
    spoken_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("RecognitionSession", back_populates="sentences")
