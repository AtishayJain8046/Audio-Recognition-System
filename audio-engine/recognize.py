import sys
from collections import defaultdict, Counter
from fingerprint import fingerprint
from db import fingerprints_col, songs_col


MIN_MATCH_COUNT = 25     # reject weak matches
MIN_CONFIDENCE = 0.2     # reject ambiguous matches


def recognize(audio_path):
    # 1️⃣ Generate fingerprints from clip
    clip_hashes = fingerprint(audio_path)

    if not clip_hashes:
        print("❌ No fingerprints generated from clip")
        return

    # votes[song_id][offset] = count
    votes = defaultdict(Counter)
    total_db_matches = 0

    # 2️⃣ Look up each hash in DB
    for hash_val, clip_time in clip_hashes:
        matches = fingerprints_col.find({"hash": hash_val})

        for match in matches:
            song_id = match["song_id"]
            db_time = match["time_offset"]

            offset_diff = db_time - clip_time
            votes[song_id][offset_diff] += 1
            total_db_matches += 1

    if not votes:
        print("❌ No matches found in database")
        return

    # 3️⃣ Score songs by strongest offset alignment
    best_song = None
    best_offset = None
    best_offset_count = 0
    second_best_offset_count = 0

    for song_id, offset_counts in votes.items():
        offset, count = offset_counts.most_common(1)[0]

        if count > best_offset_count:
            second_best_offset_count = best_offset_count
            best_offset_count = count
            best_song = song_id
            best_offset = offset
        elif count > second_best_offset_count:
            second_best_offset_count = count

    # 4️⃣ Reject weak matches
    if best_offset_count < MIN_MATCH_COUNT:
        print("❌ No confident match (too few aligned hashes)")
        return

    # 5️⃣ Confidence based on dominance of alignment
    confidence = best_offset_count / (best_offset_count + second_best_offset_count + 1e-6)

    if confidence < MIN_CONFIDENCE:
        print("❌ Match ambiguous (low confidence)")
        return

    # 6️⃣ Fetch song metadata
    song = songs_col.find_one({"_id": best_song})
    song_name = song["name"] if song else "Unknown"

    # 7️⃣ Print result
    print("🎵 MATCH FOUND")
    print(f"Song: {song_name}")
    print(f"Confidence: {confidence:.2%}")
    print(f"Aligned hashes: {best_offset_count}")
    print(f"Total clip hashes: {len(clip_hashes)}")
    print(f"Total DB matches: {total_db_matches}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python recognize.py <audio_clip>")
        sys.exit(1)

    recognize(sys.argv[1])
