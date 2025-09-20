# main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import os

from db import Database

# Initialize FastAPI app
app = FastAPI(title="Async FastAPI with PostgreSQL")

# Create database instance
db = Database()

# Database connection string
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://username:password@localhost/dbname")

# Models
class UserBase(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    
    class Config:
        orm_mode = True

# Dependency to get DB connection
async def get_db():
    return db

# Startup and shutdown events
@app.on_event("startup")
async def startup():
    await db.connect(DATABASE_URL)
    
    # Create users table if it doesn't exist
    await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            full_name VARCHAR(100),
            password VARCHAR(100) NOT NULL
        )
    """)

@app.on_event("shutdown")
async def shutdown():
    await db.close()

# Routes
@app.get("/users/", response_model=List[User])
async def get_users(db: Database = Depends(get_db)):
    users = await db.fetch_all("SELECT id, username, email, full_name FROM users")
    return users

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int, db: Database = Depends(get_db)):
    user = await db.fetch_one(
        "SELECT id, username, email, full_name FROM users WHERE id = $1", 
        user_id
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post("/users/", response_model=User)
async def create_user(user: UserCreate, db: Database = Depends(get_db)):
    # In a real app, you would hash the password here
    try:
        created_user = await db.fetch_one(
            """
            INSERT INTO users (username, email, full_name, password)
            VALUES ($1, $2, $3, $4)
            RETURNING id, username, email, full_name
            """,
            user.username, user.email, user.full_name, user.password
        )
        return created_user
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not create user: {str(e)}")

@app.delete("/users/{user_id}")
async def delete_user(user_id: int, db: Database = Depends(get_db)):
    result = await db.execute("DELETE FROM users WHERE id = $1", user_id)
    if result == "DELETE 0":
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}