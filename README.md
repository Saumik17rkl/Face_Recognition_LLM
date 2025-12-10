# Attendance Face Recognition System

A real-time face recognition system for attendance management, built with Python, OpenCV, and Flask. This system allows users to register faces and mark attendance through a web interface.

## Features

- 👤 Face registration with name association
- 📷 Real-time face recognition
- 📊 Attendance tracking with timestamps
- 🌐 Web-based interface
- 📱 Responsive design for all devices
- 🔒 Secure face encoding storage

## Prerequisites

- Python 3.8 or higher
- Webcam (for real-time recognition)
- Modern web browser

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/Attendance_face_system.git
   cd Attendance_face_system
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # On Windows
   source venv/bin/activate  # On macOS/Linux
   ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the application:
   ```bash
   python app.py
   ```

2. Open your web browser and navigate to `http://localhost:5000`

3. Register faces:
   - Go to the Register page
   - Upload a clear photo of the person's face
   - Enter their name and submit

4. Mark attendance:
   - Go to the Home page
   - Allow camera access when prompted
   - The system will automatically detect and recognize registered faces
   - Attendance will be recorded with timestamps

## Project Structure

```
Attendance_face_system/
├── app.py                # Main application file
├── requirements.txt      # Python dependencies
├── static/               # Static files (CSS, JS, images)
│   ├── css/
│   └── uploads/          # Stores uploaded face images
├── templates/            # HTML templates
└── README.md             # This file
```

## API Endpoints

- `GET /` - Home page with face recognition
- `GET /register` - Face registration page
- `POST /register` - Register a new face
- `POST /recognize` - Recognize faces from an image (JSON API)

## Dependencies

- Flask - Web framework
- face_recognition - Face detection and recognition
- OpenCV - Image processing
- NumPy - Numerical operations
- Pillow - Image handling

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
