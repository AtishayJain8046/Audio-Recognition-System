from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["audio_fingerprint"]
fingerprints_col = db["fingerprints"]
songs_col = db["songs"]

# Index for fast lookup
fingerprints_col.create_index("hash")
