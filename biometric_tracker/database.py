import pymongo
from datetime import datetime
from config import MONGO_URI, DATABASE_NAME, STUDENTS_COLLECTION, ATTENDANCE_COLLECTION

class Database:
    def __init__(self):
        self.client = pymongo.MongoClient(MONGO_URI)
        self.db = self.client[DATABASE_NAME]
        self.students = self.db[STUDENTS_COLLECTION]
        self.attendance = self.db[ATTENDANCE_COLLECTION]
        self._create_indexes()
    
    def _create_indexes(self):
        self.students.create_index("rollno", unique=True)
        self.attendance.create_index([("rollno", 1), ("date", 1)], unique=True)
    
    def register_student(self, name, rollno, face_encoding):
        student = {
            "name": name,
            "rollno": rollno,
            "face_encoding": face_encoding.tolist() if not isinstance(face_encoding, list) else face_encoding,
            "registered_at": datetime.now()
        }
        return self.students.insert_one(student)
    
    def get_all_students(self):
        return list(self.students.find())
    
    def get_student_by_rollno(self, rollno):
        return self.students.find_one({"rollno": rollno})
    
    def delete_student(self, rollno):
        return self.students.delete_one({"rollno": rollno})
    
    def mark_attendance(self, rollno, name):
        today = datetime.now().strftime("%Y-%m-%d")
        attendance = {
            "rollno": rollno,
            "name": name,
            "date": today,
            "time": datetime.now().strftime("%H:%M:%S"),
            "timestamp": datetime.now()
        }
        return self.attendance.insert_one(attendance)
    
    def get_today_attendance(self):
        today = datetime.now().strftime("%Y-%m-%d")
        return list(self.attendance.find({"date": today}))
    
    def close(self):
        self.client.close()
