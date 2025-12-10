import os
import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from werkzeug.utils import secure_filename
import face_recognition
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# In-memory storage for registered faces (in production, use a database)
known_face_encodings = []
known_face_names = []

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def register_face(image_path, name):
    # Load the uploaded image
    image = face_recognition.load_image_file(image_path)
    
    # Find all face encodings in the image
    face_encodings = face_recognition.face_encodings(image)
    
    if len(face_encodings) > 0:
        # Use the first face found in the image
        known_face_encodings.append(face_encodings[0])
        known_face_names.append(name)
        return True
    return False

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Check if the post request has the file part
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        
        file = request.files['file']
        name = request.form.get('name', '').strip()
        
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
            
        if file and allowed_file(file.filename) and name:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            if register_face(filepath, name):
                flash(f'Successfully registered {name}!')
            else:
                flash('No face detected in the image')
                
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/recognize', methods=['GET', 'POST'])
def recognize():
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'}), 400
            
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
            
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Load the uploaded image
            image = face_recognition.load_image_file(filepath)
            
            # Find all face locations and encodings in the image
            face_locations = face_recognition.face_locations(image)
            face_encodings = face_recognition.face_encodings(image, face_locations)
            
            recognized_faces = []
            
            for face_encoding in face_encodings:
                # Compare face with known faces
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                name = "Unknown"
                
                # Find the best match
                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = known_face_names[best_match_index]
                
                recognized_faces.append(name)
            
            # Mark attendance (in production, save to database)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            return jsonify({
                'status': 'success',
                'recognized_faces': recognized_faces,
                'timestamp': timestamp
            })
    
    return render_template('recognize.html')

if __name__ == '__main__':
    # Create templates and static folders if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    # Create basic HTML templates if they don't exist
    if not os.path.exists('templates/base.html'):
        with open('templates/base.html', 'w') as f:
            f.write("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Face Recognition System</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/">Face Recognition System</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="/">Home</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/register">Register Face</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/recognize">Recognize Face</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
                    <div class="alert alert-info">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        
        {% block content %}{% endblock %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>""")
    
    if not os.path.exists('templates/index.html'):
        with open('templates/index.html', 'w') as f:
            f.write("""{% extends "base.html" %}

{% block content %}
<div class="row">
    <div class="col-md-8 offset-md-2 text-center">
        <h1 class="mb-4">Welcome to Face Recognition System</h1>
        <p class="lead">A simple face recognition system for attendance and access control.</p>
        
        <div class="row mt-5">
            <div class="col-md-6">
                <div class="card mb-4">
                    <div class="card-body">
                        <h5 class="card-title">Register New Face</h5>
                        <p class="card-text">Register a new person in the system by uploading their photo.</p>
                        <a href="{{ url_for('register') }}" class="btn btn-primary">Register Face</a>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card">
                    <div class="card-body">
                        <h5 class="card-title">Recognize Face</h5>
                        <p class="card-text">Recognize a person by uploading their photo or using webcam.</p>
                        <a href="{{ url_for('recognize') }}" class="btn btn-success">Recognize Face</a>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}""")
    
    if not os.path.exists('templates/register.html'):
        with open('templates/register.html', 'w') as f:
            f.write("""{% extends "base.html" %}

{% block content %}
<div class="row">
    <div class="col-md-6 offset-md-3">
        <h2 class="mb-4">Register New Face</h2>
        
        <form method="POST" enctype="multipart/form-data" class="needs-validation" novalidate>
            <div class="mb-3">
                <label for="name" class="form-label">Full Name</label>
                <input type="text" class="form-control" id="name" name="name" required>
                <div class="invalid-feedback">
                    Please provide a name.
                </div>
            </div>
            
            <div class="mb-3">
                <label for="file" class="form-label">Upload Photo</label>
                <input class="form-control" type="file" id="file" name="file" accept=".jpg,.jpeg,.png" required>
                <div class="form-text">Please upload a clear photo of the face (JPG, JPEG, or PNG).</div>
                <div class="invalid-feedback">
                    Please select a valid image file.
                </div>
            </div>
            
            <button type="submit" class="btn btn-primary">Register Face</button>
            <a href="{{ url_for('home') }}" class="btn btn-secondary">Cancel</a>
        </form>
    </div>
</div>

<script>
// Form validation
(function () {
  'use strict'
  var forms = document.querySelectorAll('.needs-validation')
  Array.prototype.slice.call(forms)
    .forEach(function (form) {
      form.addEventListener('submit', function (event) {
        if (!form.checkValidity()) {
          event.preventDefault()
          event.stopPropagation()
        }
        form.classList.add('was-validated')
      }, false)
    })
})()
</script>
{% endblock %}""")
    
    if not os.path.exists('templates/recognize.html'):
        with open('templates/recognize.html', 'w') as f:
            f.write("""{% extends "base.html" %}

{% block content %}
<div class="row">
    <div class="col-md-8 offset-md-2">
        <h2 class="mb-4">Face Recognition</h2>
        
        <div class="card mb-4">
            <div class="card-body">
                <h5 class="card-title">Upload Photo</h5>
                <form id="uploadForm" enctype="multipart/form-data">
                    <div class="mb-3">
                        <input class="form-control" type="file" id="file" name="file" accept=".jpg,.jpeg,.png" required>
                        <div class="form-text">Upload a photo containing a face to recognize (JPG, JPEG, or PNG).</div>
                    </div>
                    <button type="submit" class="btn btn-primary">Recognize Face</button>
                </form>
            </div>
        </div>
        
        <div id="result" class="card" style="display: none;">
            <div class="card-body">
                <h5 class="card-title">Recognition Result</h5>
                <div id="resultContent"></div>
            </div>
        </div>
    </div>
</div>

<script>
document.getElementById('uploadForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = new FormData();
    const fileInput = document.getElementById('file');
    
    if (fileInput.files.length === 0) {
        alert('Please select a file first');
        return;
    }
    
    formData.append('file', fileInput.files[0]);
    
    fetch('/recognize', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('result');
        const resultContent = document.getElementById('resultContent');
        
        if (data.error) {
            resultContent.innerHTML = `<div class="alert alert-danger">${data.error}</div>`;
        } else {
            const names = data.recognized_faces.join(', ');
            resultContent.innerHTML = `
                <div class="alert alert-success">
                    <strong>Recognized:</strong> ${names || 'No match found'}<br>
                    <small class="text-muted">${data.timestamp}</small>
                </div>
            `;
        }
        
        resultDiv.style.display = 'block';
    })
    .catch(error => {
        console.error('Error:', error);
        document.getElementById('resultContent').innerHTML = 
            '<div class="alert alert-danger">An error occurred while processing the image.</div>';
        document.getElementById('result').style.display = 'block';
    });
});
</script>
{% endblock %}""")
    
    # Create static files
    if not os.path.exists('static/css/style.css'):
        with open('static/css/style.css', 'w') as f:
            f.write("""/* Custom styles */
body {
    background-color: #f8f9fa;
}

.navbar {
    margin-bottom: 2rem;
    box-shadow: 0 2px 4px rgba(0,0,0,.1);
}

.card {
    box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
    margin-bottom: 1.5rem;
}

.card-title {
    color: #333;
    margin-bottom: 1rem;
}

.btn {
    margin-right: 0.5rem;
}

#preview {
    max-width: 100%;
    margin-top: 1rem;
    display: none;
}

#video {
    width: 100%;
    background-color: #f8f9fa;
    border-radius: 0.25rem;
}

#canvas {
    display: none;
}

.face-box {
    position: absolute;
    border: 2px solid #0d6efd;
    background-color: rgba(13, 110, 253, 0.1);
}

.face-name {
    position: absolute;
    background-color: #0d6efd;
    color: white;
    padding: 0.2rem 0.5rem;
    font-size: 0.8rem;
    border-radius: 0 0 0.25rem 0.25rem;
}

/* Loading spinner */
.spinner-border {
    width: 3rem;
    height: 3rem;
    margin: 2rem auto;
    display: block;
}""")
    
    if not os.path.exists('static/js/main.js'):
        with open('static/js/main.js', 'w') as f:
            f.write("""// Main JavaScript for the application

// Enable tooltips
var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl);
});

// Handle file input preview
document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.getElementById('file');
    const preview = document.getElementById('preview');
    
    if (fileInput && preview) {
        fileInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    preview.src = e.target.result;
                    preview.style.display = 'block';
                    
                    // Clear previous results
                    const resultDiv = document.getElementById('result');
                    if (resultDiv) {
                        resultDiv.style.display = 'none';
                    }
                };
                reader.readAsDataURL(file);
            }
        });
    }
});""")
    
    # Create requirements.txt
    if not os.path.exists('requirements.txt'):
        with open('requirements.txt', 'w') as f:
            f.write("""Flask==2.0.1
face-recognition==1.3.0
numpy>=1.20.0
opencv-python>=4.5.0
Werkzeug==2.0.1
python-dotenv>=0.19.0""")
    
    print("Starting Flask application...")
    app.run(debug=True, host='0.0.0.0', port=5000)
