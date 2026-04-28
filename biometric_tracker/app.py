from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import Database
import face_recognition
import numpy as np
import base64
import re
from datetime import datetime
from io import BytesIO
from PIL import Image

app = Flask(__name__)
db = Database()

def decode_image(base64_string):
    image_data = re.sub('^data:image/.+;base64,', '', base64_string)
    image_bytes = base64.b64decode(image_data)
    image = Image.open(BytesIO(image_bytes))
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    return np.array(image)

def get_all_known_faces():
    students = db.get_all_students()
    encodings = [np.array(s['face_encoding']) for s in students]
    names = [s['name'] for s in students]
    rollnos = [s['rollno'] for s in students]
    return encodings, names, rollnos

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/api/register', methods=['POST'])
def api_register():
    try:
        data = request.json
        name = data.get('name', '').strip()
        rollno = data.get('rollno', '').strip()
        image_data = data.get('image', '')
        
        if not name or not rollno:
            return jsonify({'success': False, 'message': 'Name and Roll Number required'})
        
        existing = db.get_student_by_rollno(rollno)
        if existing:
            return jsonify({'success': False, 'message': 'Student already registered'})
        
        image = decode_image(image_data)
        # PIL gives RGB, face_recognition expects RGB - no conversion needed
        # Use 'hog' model for faster detection, 'cnn' for more accurate
        face_locations = face_recognition.face_locations(image, model='hog')
        
        if not face_locations:
            # Try with CNN model if HOG fails
            face_locations = face_recognition.face_locations(image, model='cnn')
        
        if not face_locations:
            return jsonify({'success': False, 'message': 'No face detected. Ensure good lighting and face is visible.'})
        
        face_encoding = face_recognition.face_encodings(image, face_locations)[0]
        
        # Check if this face is already registered
        students = db.get_all_students()
        for student in students:
            existing_encoding = np.array(student['face_encoding'])
            match = face_recognition.compare_faces([existing_encoding], face_encoding, tolerance=0.6)
            if match[0]:
                return jsonify({'success': False, 'message': f'This person is already registered as {student["name"]} (Roll No: {student["rollno"]})'})
        
        db.register_student(name, rollno, face_encoding)
        
        return jsonify({'success': True, 'message': f'{name} registered successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/mark-attendance')
def mark_attendance_page():
    return render_template('mark_attendance.html')

@app.route('/api/recognize', methods=['POST'])
def api_recognize():
    try:
        data = request.json
        image_data = data.get('image', '')
        
        encodings, names, rollnos = get_all_known_faces()
        if not encodings:
            return jsonify({'success': False, 'message': 'No students registered'})
        
        image = decode_image(image_data)
        # PIL gives RGB, face_recognition expects RGB - no conversion needed
        face_locations = face_recognition.face_locations(image, model='hog')
        
        if not face_locations:
            face_locations = face_recognition.face_locations(image, model='cnn')
        
        face_encodings = face_recognition.face_encodings(image, face_locations)
        
        recognized = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(encodings, face_encoding, tolerance=0.6)
            if True in matches:
                idx = matches.index(True)
                name = names[idx]
                rollno = rollnos[idx]
                today = datetime.now().strftime("%Y-%m-%d")
                existing = db.attendance.find_one({"rollno": rollno, "date": today})
                if not existing:
                    db.mark_attendance(rollno, name)
                    recognized.append({'name': name, 'rollno': rollno, 'status': 'marked'})
                else:
                    recognized.append({'name': name, 'rollno': rollno, 'status': 'already_marked'})
        
        if recognized:
            return jsonify({'success': True, 'students': recognized})
        return jsonify({'success': False, 'message': 'No known face detected'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/view-attendance')
def view_attendance():
    today = datetime.now().strftime("%Y-%m-%d")
    attendance = db.get_today_attendance()
    return render_template('view_attendance.html', attendance=attendance, date=today)

@app.route('/view-students')
def view_students():
    students = db.get_all_students()
    return render_template('view_students.html', students=students)

@app.route('/api/delete-student/<rollno>', methods=['POST'])
def delete_student(rollno):
    try:
        result = db.delete_student(rollno)
        if result.deleted_count > 0:
            return jsonify({'success': True, 'message': 'Student deleted successfully'})
        return jsonify({'success': False, 'message': 'Student not found'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
