# Biometric Attendance System

Face recognition-based attendance tracker using MongoDB and Python.

## Features
- Register students with face capture via webcam
- Automatic attendance marking using face recognition
- MongoDB for data storage
- View daily attendance records

## Setup

1. Install MongoDB and start the service
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the application:
   ```
   python main.py
   ```

## Usage

1. **Register Student**: Enter name and roll number, capture face via webcam
2. **Mark Attendance**: System recognizes faces and marks attendance automatically
3. **View Attendance**: Check today's attendance records

## Requirements
- Python 3.8+
- MongoDB running on localhost:27017
- Webcam
- Windows/Linux/MacOS
