from typing import List, Optional
from sqlmodel import Field, Relationship, SQLModel

class Unit(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    image_url: Optional[str] = None
    
    lessons: List["Lesson"] = Relationship(back_populates="unit")
    questions: List["Question"] = Relationship(back_populates="unit")
    resources: List["Resource"] = Relationship(back_populates="unit")

class Lesson(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    content: str  # Markdown content
    unit_id: int = Field(foreign_key="unit.id")
    unit: Optional[Unit] = Relationship(back_populates="lessons")

class Question(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    text: str
    options_json: str # Stored as JSON string list ["A", "B", "C"]
    correct_answer: str
    explanation: Optional[str] = None
    unit_id: int = Field(foreign_key="unit.id")
    unit: Optional[Unit] = Relationship(back_populates="questions")

class Resource(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    file_path: str
    file_type: str # e.g., "pdf"
    unit_id: int = Field(foreign_key="unit.id")
    unit: Optional[Unit] = Relationship(back_populates="resources")
