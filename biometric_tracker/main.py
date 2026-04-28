from database import Database
from face_utils import FaceProcessor
from datetime import datetime
import numpy as np
import sys

def clear_screen():
    import os
    os.system('cls' if os.name == 'nt' else 'clear')

def register_student(db, face_proc):
    clear_screen()
    print("=" * 50)
    print("STUDENT REGISTRATION")
    print("=" * 50)
    
    name = input("Enter Name: ").strip()
    rollno = input("Enter Roll Number: ").strip()
    
    if not name or not rollno:
        print("Name and Roll Number are required!")
        input("Press Enter to continue...")
        return
    
    existing = db.get_student_by_rollno(rollno)
    if existing:
        print(f"Student with Roll No {rollno} already exists!")
        input("Press Enter to continue...")
        return
    
    try:
        face_proc.start_camera()
        face_encoding = face_proc.capture_face(name, rollno)
        
        if face_encoding is not None:
            db.register_student(name, rollno, face_encoding)
            print(f"\nStudent {name} registered successfully!")
        else:
            print("\nRegistration cancelled - No face captured")
    except Exception as e:
        print(f"Error: {e}")
    
    input("Press Enter to continue...")

def mark_attendance(db, face_proc):
    clear_screen()
    print("=" * 50)
    print("MARK ATTENDANCE")
    print("=" * 50)
    
    students = db.get_all_students()
    if not students:
        print("No students registered yet!")
        input("Press Enter to continue...")
        return
    
    known_encodings = [np.array(s['face_encoding']) for s in students]
    known_names = [s['name'] for s in students]
    known_rollnos = [s['rollno'] for s in students]
    
    try:
        face_proc.start_camera()
        name, rollno = face_proc.recognize_faces_live(known_encodings, known_names, known_rollnos)
        
        if name and rollno:
            today = datetime.now().strftime("%Y-%m-%d")
            existing = db.attendance.find_one({"rollno": rollno, "date": today})
            
            if existing:
                print(f"\n{name} ({rollno}) already marked present today!")
            else:
                db.mark_attendance(rollno, name)
                print(f"\nAttendance marked for {name} ({rollno}) at {datetime.now().strftime('%H:%M:%S')}")
        else:
            print("\nNo face recognized or operation cancelled.")
    except Exception as e:
        print(f"Error: {e}")
    
    input("Press Enter to continue...")

def view_today_attendance(db):
    clear_screen()
    print("=" * 50)
    print("TODAY'S ATTENDANCE")
    print("=" * 50)
    
    attendance = db.get_today_attendance()
    if not attendance:
        print("No attendance marked today.")
    else:
        print(f"{'Name':<20} {'Roll No':<15} {'Time':<10}")
        print("-" * 50)
        for record in attendance:
            print(f"{record['name']:<20} {record['rollno']:<15} {record['time']:<10}")
        print(f"\nTotal Present: {len(attendance)}")
    
    input("\nPress Enter to continue...")

def view_registered_students(db):
    clear_screen()
    print("=" * 50)
    print("REGISTERED STUDENTS")
    print("=" * 50)
    
    students = db.get_all_students()
    if not students:
        print("No students registered yet.")
    else:
        print(f"{'Name':<20} {'Roll No':<15} {'Registered At':<20}")
        print("-" * 60)
        for s in students:
            reg_time = s['registered_at'].strftime("%Y-%m-%d %H:%M:%S")
            print(f"{s['name']:<20} {s['rollno']:<15} {reg_time:<20}")
        print(f"\nTotal Students: {len(students)}")
    
    input("\nPress Enter to continue...")

def main():
    db = Database()
    face_proc = FaceProcessor()
    
    try:
        while True:
            clear_screen()
            print("=" * 50)
            print("BIOMETRIC ATTENDANCE SYSTEM")
            print("=" * 50)
            print("1. Register New Student")
            print("2. Mark Attendance")
            print("3. View Today's Attendance")
            print("4. View Registered Students")
            print("5. Exit")
            print("=" * 50)
            
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == '1':
                register_student(db, face_proc)
            elif choice == '2':
                mark_attendance(db, face_proc)
            elif choice == '3':
                view_today_attendance(db)
            elif choice == '4':
                view_registered_students(db)
            elif choice == '5':
                print("\nExiting...")
                break
            else:
                print("Invalid choice!")
                input("Press Enter to continue...")
    finally:
        db.close()

if __name__ == "__main__":
    main()
