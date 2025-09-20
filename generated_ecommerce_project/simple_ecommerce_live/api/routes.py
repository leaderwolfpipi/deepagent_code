# api/routes.py

from fastapi import APIRouter

router = APIRouter()

@router.get('/users')
async def get_users():
    return [{'id': 1, 'name': 'John Doe', 'email': 'john@example.com'}]