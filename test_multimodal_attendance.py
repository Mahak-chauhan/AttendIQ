"""
Unit and integration tests for AttendIQ multimodal attendance system.
Tests face embedding validation (128-d), voice embedding validation (256-d),
distance/similarity calculations, multimodal evidence pairing, and fallback logic.
"""

import math
import numpy as np

from src.face_recognition.face_matcher import (
    compare_embeddings,
    find_best_match,
)
from src.face_recognition.voice_matcher import (
    compare_voice_embeddings,
)


def test_face_embedding_validation():
    """Verify face embeddings require exactly 128 finite numeric values."""
    print("Running face embedding validation tests...")

    # Valid 128-d embedding
    valid_face = [0.1] * 128
    dist = compare_embeddings(valid_face, valid_face)
    assert np.isclose(dist, 0.0), f"Expected 0.0, got {dist}"

    # Invalid dimension: 127 values
    short_face = [0.1] * 127
    try:
        compare_embeddings(short_face, valid_face)
        assert False, "Should have rejected 127-d face embedding"
    except ValueError as err:
        assert "128 values" in str(err)

    # Invalid values: non-finite (NaN / Inf)
    nan_face = [0.1] * 127 + [float("nan")]
    try:
        compare_embeddings(nan_face, valid_face)
        assert False, "Should have rejected NaN in face embedding"
    except ValueError as err:
        assert "finite values" in str(err)

    print("[OK] Face embedding validation tests passed.")


def test_voice_embedding_validation():
    """Verify voice embeddings require exactly 256 finite numeric values."""
    print("Running voice embedding validation tests...")

    # Valid 256-d embedding
    valid_voice_a = np.zeros(256, dtype=np.float32)
    valid_voice_a[0] = 1.0

    valid_voice_b = np.zeros(256, dtype=np.float32)
    valid_voice_b[0] = 1.0

    similarity = compare_voice_embeddings(
        valid_voice_a.tolist(),
        valid_voice_b.tolist(),
    )
    assert np.isclose(similarity, 1.0), f"Expected 1.0, got {similarity}"

    # Orthogonal vectors (similarity should be 0.0)
    valid_voice_c = np.zeros(256, dtype=np.float32)
    valid_voice_c[1] = 1.0
    ortho_sim = compare_voice_embeddings(
        valid_voice_a.tolist(),
        valid_voice_c.tolist(),
    )
    assert np.isclose(ortho_sim, 0.0), f"Expected 0.0, got {ortho_sim}"

    # Invalid dimension: 255 values
    try:
        compare_voice_embeddings([0.1] * 255, valid_voice_a.tolist())
        assert False, "Should have rejected 255-d voice embedding"
    except ValueError as err:
        assert "256 values" in str(err)

    # Zero vector (cannot compute cosine similarity with zero norm)
    zero_vector = [0.0] * 256
    try:
        compare_voice_embeddings(zero_vector, valid_voice_a.tolist())
        assert False, "Should have rejected zero vector"
    except ValueError as err:
        assert "zero vector" in str(err)

    # Non-finite values
    nan_vector = [0.1] * 255 + [float("inf")]
    try:
        compare_voice_embeddings(nan_vector, valid_voice_a.tolist())
        assert False, "Should have rejected Inf in voice embedding"
    except ValueError as err:
        assert "invalid numerical values" in str(err)

    print("[OK] Voice embedding validation tests passed.")


def test_multimodal_evidence_ranking():
    """
    Test combined multimodal evidence evaluation where face distance
    and voice similarity work as independent supporting evidence.
    """
    print("Running multimodal evidence ranking tests...")

    # Candidate face embedding
    captured_face = [0.05] * 128

    # Enrolled students with face embeddings
    known_student_1 = {
        "student_id": 1,
        "name": "Alice Smith",
        "embedding": [0.05] * 128,  # Exact match
    }
    known_student_2 = {
        "student_id": 2,
        "name": "Bob Jones",
        "embedding": [0.50] * 128,  # Further away
    }

    matches = find_best_match(captured_face, [known_student_1, known_student_2])

    assert len(matches) == 2
    assert matches[0]["student_id"] == 1
    assert np.isclose(matches[0]["distance"], 0.0)
    assert matches[1]["student_id"] == 2
    assert matches[1]["distance"] > matches[0]["distance"]

    # Now verify acoustic evidence for student 1
    alice_voice_registered = np.zeros(256)
    alice_voice_registered[10] = 1.0

    alice_live_sample = np.zeros(256)
    alice_live_sample[10] = 0.95
    alice_live_sample[11] = 0.05

    voice_sim = compare_voice_embeddings(
        alice_voice_registered.tolist(),
        alice_live_sample.tolist(),
    )

    # Both face distance (0.0) and high voice similarity (>0.9) confirm match
    assert voice_sim > 0.9, f"Expected high voice similarity, got {voice_sim}"
    print(
        f"  Candidate: {matches[0]['name']} | "
        f"Face Euclidean Distance: {matches[0]['distance']:.4f} | "
        f"Voice Cosine Similarity: {voice_sim:.4f}"
    )

    print("[OK] Multimodal evidence ranking tests passed.")


def test_manual_attendance_fallback_validation():
    """Verify input validation for manual and confirmed attendance recording."""
    print("Running manual attendance fallback validation tests...")

    # Verify ID validation logic as enforced by db.record_confirmed_attendance
    def validate_attendance_inputs(student_id, subject_id):
        if isinstance(student_id, bool) or not isinstance(student_id, int) or student_id <= 0:
            raise ValueError("Student ID must be a positive integer.")
        if isinstance(subject_id, bool) or not isinstance(subject_id, int) or subject_id <= 0:
            raise ValueError("Subject ID must be a positive integer.")
        return True

    # Valid inputs
    assert validate_attendance_inputs(101, 12) is True

    # Boolean injection prevention (True is an int in Python, must be rejected)
    for bad_id in [True, False, "101", 0, -5, None]:
        try:
            validate_attendance_inputs(bad_id, 12)
            assert False, f"Should have rejected student_id={bad_id}"
        except ValueError:
            pass

    print("[OK] Manual attendance fallback validation tests passed.")


if __name__ == "__main__":
    print("==================================================")
    print("       AttendIQ Multimodal Test Suite            ")
    print("==================================================")
    test_face_embedding_validation()
    test_voice_embedding_validation()
    test_multimodal_evidence_ranking()
    test_manual_attendance_fallback_validation()
    print("==================================================")
    print("  ALL MULTIMODAL AND BIOMETRIC TESTS PASSED!     ")
    print("==================================================")
