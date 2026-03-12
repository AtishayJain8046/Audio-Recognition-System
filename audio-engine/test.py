from fingerprint import fingerprint

hashes = fingerprint("uploads/song.wav")
print("Total fingerprints:", len(hashes))
print(hashes[:10])
