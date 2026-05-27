from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Integer, Boolean
from sqlalchemy.dialects.sqlite import JSON
from database import Base
from datetime import datetime

class City(Base):
    __tablename__ = "cities"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    data = Column(JSON)
    created_at = Column(DateTime, default=datetime.now)

class Case(Base):
    __tablename__ = "cases"
    
    id = Column(String, primary_key=True, index=True)
    city_id = Column(String, ForeignKey("cities.id"))
    type = Column(String, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    difficulty = Column(String)
    status = Column(String, default="pending")
    data = Column(JSON)
    created_at = Column(DateTime, default=datetime.now)

class Evidence(Base):
    __tablename__ = "evidences"
    
    id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.id"))
    name = Column(String, index=True)
    type = Column(String)
    level = Column(Integer)
    description = Column(Text)
    data = Column(JSON)
    discovered = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)

class NPC(Base):
    __tablename__ = "npcs"
    
    id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.id"))
    name = Column(String, index=True)
    role = Column(String)
    data = Column(JSON)
    revealed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)

class Relation(Base):
    __tablename__ = "relations"
    
    id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.id"))
    from_npc_id = Column(String, ForeignKey("npcs.id"))
    to_npc_id = Column(String, ForeignKey("npcs.id"))
    type = Column(String)
    data = Column(JSON)
    created_at = Column(DateTime, default=datetime.now)