
from src.face_recognition.face_detector import detect_faces
from src.face_recognition.face_matcher import (
    compare_embeddings,
    find_best_match,
)


# Generate embeddings from our test image.
_, faces = detect_faces("test_images/student.jpg")

if len(faces) < 2:
    raise ValueError(
        "The test image must contain at least two detectable faces."
    )

embedding_1 = faces[0]["embedding"]
embedding_2 = faces[1]["embedding"]

# Test comparing two embeddings.
distance = compare_embeddings(embedding_1, embedding_2)
print("Distance between test faces:", round(distance, 4))

# Simulate two enrolled student records.
# These are temporary test records, not real student identities.
known_students = [
    {
        "student_id": 101,
        "name": "Test Student A",
        "embedding": embedding_1,
    },
    {
        "student_id": 102,
        "name": "Test Student B",
        "embedding": embedding_2,
    },
]

# Use the first embedding as our simulated captured face.
matches = find_best_match(embedding_1, known_students)

print("\nRanked candidates:")
for match in matches:
    print(
        f"{match['name']} | "
        f"ID: {match['student_id']} | "
        f"Distance: {match['distance']:.4f}"
    )

assert matches[0]["student_id"] == 101
assert matches[0]["distance"] < 1e-9

print("\nFace-matcher tests passed.")
