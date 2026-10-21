
import numpy as np

from src.face_recognition.face_detector import detect_faces


# Load the image and generate embeddings for detected faces.
image_path = "test_images/student.jpg"
_, faces = detect_faces(image_path)

if len(faces) < 2:
    raise ValueError(
        "The test image must contain at least two detectable faces."
    )

# Extract the 128-number embeddings.
embedding_1 = np.array(faces[0]["embedding"])
embedding_2 = np.array(faces[1]["embedding"])

# Calculate Euclidean distance between the embeddings.
distance = np.linalg.norm(embedding_1 - embedding_2)

print("Embedding 1 length:", len(embedding_1))
print("Embedding 2 length:", len(embedding_2))
print("Euclidean distance:", round(float(distance), 4))
