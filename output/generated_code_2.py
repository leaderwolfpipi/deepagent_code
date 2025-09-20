# db.py
import asyncpg
from typing import Dict, List, Any

class Database:
    def __init__(self):
        self.pool = None
    
    async def connect(self, connection_string: str):
        """Create a connection pool to PostgreSQL"""
        self.pool = await asyncpg.create_pool(
            connection_string,
            min_size=5,
            max_size=20
        )
        print("Database connection established")
    
    async def close(self):
        """Close all connections in the pool"""
        if self.pool:
            await self.pool.close()
            print("Database connection closed")
    
    async def fetch_all(self, query: str, *args) -> List[Dict[str, Any]]:
        """Execute a query and return all results as dictionaries"""
        if not self.pool:
            raise Exception("Database connection not established")
        
        async with self.pool.acquire() as connection:
            results = await connection.fetch(query, *args)
            # Convert records to dictionaries
            return [dict(record) for record in results]
    
    async def fetch_one(self, query: str, *args) -> Dict[str, Any]:
        """Execute a query and return one result as dictionary"""
        if not self.pool:
            raise Exception("Database connection not established")
        
        async with self.pool.acquire() as connection:
            record = await connection.fetchrow(query, *args)
            # Convert record to dictionary
            return dict(record) if record else None
    
    async def execute(self, query: str, *args) -> str:
        """Execute a query and return completion tag"""
        if not self.pool:
            raise Exception("Database connection not established")
        
        async with self.pool.acquire() as connection:
            return await connection.execute(query, *args)