from sqlmodel import Field, SQLModel
import uuid
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, PrivateAttr


class User(SQLModel, table=True):
    id: Optional[int] = Field(primary_key=True)
    name: str
    password: Optional[str]
    email: str
    token_version: Optional[int]


class UserCreateModel(BaseModel):
    name: str
    password: str
    email: str
    token_version: int = 0


class UserQueryModel(BaseModel):
    name: Optional[str]
    email: Optional[str]


class UserUpdateModel(BaseModel):
    name: Optional[str]
    email: Optional[str]
