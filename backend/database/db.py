import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get MongoDB URI and DB name from environment variables
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")

# Connect to MongoDB
client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Example collections (you can add more as needed)
users_collection = db["users"]
certificates_collection = db["certificates"]
universities_collection = db["universities"]
verifiers_collection = db["verifiers"]
blocks_collection = db["blocks"] 
