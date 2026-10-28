
import numpy as np

from src.face_recognition.voice_matcher import (
    compare_voice_embeddings,
)

# A test vector with 256 values.
registered = np.zeros(256, dtype=np.float32)
registered[0] = 1.0

# Identical vector: expected similarity is 1.0.
same_voice = registered.copy()

# A perpendicular vector: expected similarity is 0.0.
different_vector = np.zeros(256, dtype=np.float32)
different_vector[1] = 1.0

same_score = compare_voice_embeddings(
    registered.tolist(),
    same_voice.tolist(),
)

different_score = compare_voice_embeddings(
    registered.tolist(),
    different_vector.tolist(),
)

print("Identical-vector similarity:", same_score)
print("Perpendicular-vector similarity:", different_score)

assert np.isclose(same_score, 1.0)
assert np.isclose(different_score, 0.0)

print("Cosine similarity tests passed!")
