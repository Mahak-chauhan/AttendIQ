
from src.face_recognition.face_detector import detect_faces


image_path = "test_images/student.jpg"

annotated_image, faces = detect_faces(image_path)

print("Number of faces detected:", len(faces))

for index, face in enumerate(faces, start=1):
    print(f"\nFace {index}")
    print("Location:", face["location"])
    print("Embedding length:", len(face["embedding"]))

    assert len(face["embedding"]) == 128

print("\nFace detection and embedding test completed.")

# Display the annotated image if at least one face was detected.
if faces:
    import cv2

    cv2.imshow("AttendIQ - Face Detection", annotated_image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("No faces detected. Try a clearer, front-facing photo.")
