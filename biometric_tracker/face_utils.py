import cv2
import face_recognition
import numpy as np
from config import CAMERA_INDEX, CAPTURED_FACES_DIR

class FaceProcessor:
    def __init__(self):
        self.camera = None
    
    def start_camera(self):
        self.camera = cv2.VideoCapture(CAMERA_INDEX)
        if not self.camera.isOpened():
            raise Exception("Camera not accessible")
    
    def capture_face(self, name, rollno):
        if not self.camera:
            self.start_camera()
        
        face_encoding = None
        print(f"\nCapturing face for {name} (Roll No: {rollno})")
        print("Press 'SPACE' to capture, 'Q' to quit")
        
        while True:
            ret, frame = self.camera.read()
            if not ret:
                break
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            cv2.imshow("Register Face - SPACE: Capture, Q: Quit", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' '):
                if face_locations:
                    face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                    cv2.imwrite(f"{CAPTURED_FACES_DIR}/{rollno}_{name}.jpg", frame)
                    print("Face captured successfully!")
                    break
                else:
                    print("No face detected. Please position your face properly.")
            
            elif key == ord('q'):
                break
        
        self._release_camera()
        return face_encoding
    
    def recognize_faces_live(self, known_encodings, known_names, known_rollnos):
        if not self.camera:
            self.start_camera()
        
        print("\nFace Recognition Active")
        print("Press 'Q' to stop")
        
        recognized = set()
        
        while True:
            ret, frame = self.camera.read()
            if not ret:
                break
            
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            face_locations = face_recognition.face_locations(rgb_small)
            face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
                name = "Unknown"
                rollno = ""
                
                if True in matches:
                    match_idx = matches.index(True)
                    name = known_names[match_idx]
                    rollno = known_rollnos[match_idx]
                    if rollno not in recognized:
                        recognized.add(rollno)
                        cv2.imwrite(f"{CAPTURED_FACES_DIR}/present_{rollno}_{name}.jpg", frame)
                        return name, rollno
                
                top *= 4; right *= 4; bottom *= 4; left *= 4
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(frame, f"{name} {rollno}", (left, top - 10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            cv2.imshow("Face Recognition - Q: Stop", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        self._release_camera()
        return None, None
    
    def _release_camera(self):
        if self.camera:
            self.camera.release()
            cv2.destroyAllWindows()
