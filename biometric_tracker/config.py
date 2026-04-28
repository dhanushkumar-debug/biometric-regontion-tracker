import os

MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "biometric_tracker"
STUDENTS_COLLECTION = "students"
ATTENDANCE_COLLECTION = "attendance"

FACE_RECOGNITION_TOLERANCE = 0.6
CAMERA_INDEX = 0
CAPTURED_FACES_DIR = "captured_faces"

if not os.path.exists(CAPTURED_FACES_DIR):
    os.makedirs(CAPTURED_FACES_DIR)
