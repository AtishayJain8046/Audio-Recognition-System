import sys
import uuid
from fingerprint import fingerprint
from db import fingerprints_col, songs_col

def ingest_song(audio_path, song_name):
    song_id = str(uuid.uuid4())

    # Store song metadata
    songs_col.insert_one({
        "_id": song_id,
        "name": song_name
    })

    # Generate fingerprints
    hashes = fingerprint(audio_path)

    docs = []
    for hash_val, time_offset in hashes:
        docs.append({
            "hash": hash_val,
            "song_id": song_id,
            "time_offset": int(time_offset)  # Convert numpy.int64 to Python int
        })

    fingerprints_col.insert_many(docs)

    print(f"  Ingested '{song_name}'")
    print(f"   Song ID: {song_id}")
    print(f"   Fingerprints stored: {len(docs)}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python ingest.py <audio.wav> <song_name>")
        sys.exit(1)

    ingest_song(sys.argv[1], sys.argv[2])
