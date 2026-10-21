
import numpy as np


def compare_embeddings(known_embedding, captured_embedding):
    """
    Compare two face embeddings using Euclidean distance.

    Returns the numerical distance between them.
    A smaller distance generally indicates greater similarity.
    """

    known = np.asarray(known_embedding, dtype=np.float64)
    captured = np.asarray(captured_embedding, dtype=np.float64)

    if known.shape != (128,) or captured.shape != (128,):
        raise ValueError(
            "Both face embeddings must contain exactly 128 values."
        )

    if not np.all(np.isfinite(known)) or not np.all(
        np.isfinite(captured)
    ):
        raise ValueError("Embeddings must contain only finite values.")

    distance = np.linalg.norm(known - captured)

    return float(distance)


def find_best_match(captured_embedding, known_students):
    """
    Rank known student embeddings by distance from a captured face.

    known_students must be a list of dictionaries containing:
        student_id
        name
        embedding

    This function ranks candidates only. It does not automatically
    confirm a student's identity or mark attendance.
    """

    matches = []

    for student in known_students:
        distance = compare_embeddings(
            student["embedding"],
            captured_embedding,
        )

        matches.append({
            "student_id": student["student_id"],
            "name": student["name"],
            "distance": distance,
        })

    matches.sort(key=lambda item: item["distance"])

    return matches
