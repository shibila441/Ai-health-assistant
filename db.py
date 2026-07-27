from pymongo import MongoClient

# Paste your MongoDB connection string here later
client = MongoClient("mongodb+srv://YOUR_USERNAME:YOUR_PASSWORD@cluster...")

db = client["heart_prediction"]

users_collection = db["users"]
predictions_collection = db["predictions"]
print("CONNECTED TO MOMNGODB successfully")
print(db.name)