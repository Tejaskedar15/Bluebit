"""Database configuration for MongoDB."""
import os
from motor.motor_asyncio import AsyncIOMotorClient

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mongodb+srv://Chatbot:Chatbot%40123@chatbot.xhac7pk.mongodb.net/?appName=Chatbot"
)

# Initialize motor client
client = AsyncIOMotorClient(DATABASE_URL)

# Get the default database (or name it 'senate_bot')
db = client.get_database("senate_bot")

async def get_db():
    yield db

