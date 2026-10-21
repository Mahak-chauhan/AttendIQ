
from pathlib import Path

import cv2
import dlib
import face_recognition_models


# Load the pretrained models once when this module is imported.
FACE_LANDMARK_MODEL = (
    face_recognition_models.pose_predictor_five_point_model_location()
)

FACE_EMBEDDING_MODEL = (
    face_recognition_models.face_recognition_model_location()
)

face_detector = dlib.get_frontal_face_detector()
landmark_predictor = dlib.shape_predictor(FACE_LANDMARK_MODEL)
embedding_model = dlib.face_recognition_model_v1(
    FACE_EMBEDDING_MODEL
)


def detect_faces(image_path):
    """
    Detect faces in an image and generate a 128-dimensional
    embedding for each detected face.

    Returns:
        annotated_image: Image with rectangles around detected faces.
        results: List containing each face's location and embedding.
    """

    # Convert the supplied path into a Path object.
    image_path = Path(image_path)

    # Load the image using OpenCV.
    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError(
            f"Could not load image: {image_path}"
        )

    # OpenCV loads images in BGR format.
    # dlib's face-recognition model expects RGB image data.
    rgb_image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB,
    )

    # Detect faces in the RGB image.
    detected_faces, scores, _ = face_detector.run(
        rgb_image,
        1,
        0.0,
    )

    results = []

    for face, score in zip(detected_faces, scores):
        # Locate facial landmarks such as the eyes and nose.
        landmarks = landmark_predictor(
            rgb_image,
            face,
        )

        # Generate the numerical representation of the face.
        embedding = embedding_model.compute_face_descriptor(
            rgb_image,
            landmarks,
        )

        # Store the face location and its 128 numerical values.
        face_data = {
            "location": {
                "left": face.left(),
                "top": face.top(),
                "right": face.right(),
                "bottom": face.bottom(),
            },
            "detection_score": float(score),
            "embedding": list(embedding),
        }

        results.append(face_data)

        # Draw a rectangle around the detected face.
        cv2.rectangle(
            image,
            (face.left(), face.top()),
            (face.right(), face.bottom()),
            (0, 255, 0),
            2,
        )

    return image, results
