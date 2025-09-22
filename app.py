from flask import Flask, request, render_template, jsonify
import os, cv2, numpy as np
import face_recognition
import base64

app = Flask(__name__)

# Create directories if not exists
if not os.path.exists('faces'):
    os.makedirs('faces')

# Home page
@app.route('/')
def home():
    return render_template('register.html')  # or redirect to login

# Capture face from browser
@app.route('/capture_face', methods=['POST'])
def capture_face():
    data = request.get_json()
    if 'image' not in data:
        return jsonify({"message": "No image received."})
    
    img_data = data['image'].split(',')[1]  # Remove "data:image/jpeg;base64,"
    img_bytes = base64.b64decode(img_data)
    np_arr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    faces = face_recognition.face_locations(rgb)

    if faces:
        encoding = face_recognition.face_encodings(rgb, faces)[0]
        np.save("faces/last_registered.npy", encoding)
        cv2.imwrite("faces/last_registered.jpg", frame)  # optional save
        return jsonify({"message": "Face captured successfully!"})
    else:
        return jsonify({"message": "No face detected."})

# Register page
@app.route('/register')
def register():
    return render_template('register.html')

if __name__ == "__main__":
    app.run(debug=True)



# Login with face
@app.route("/login_face", methods=["POST"])
def login_face():
    # Load registered encodings
    encodings = []
    for file in os.listdir("farmers"):
        if file.endswith(".npy"):
            encodings.append(np.load(f"farmers/{file}"))

    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        return jsonify({"success": False})

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    faces = face_recognition.face_locations(rgb)
    encs = face_recognition.face_encodings(rgb, faces)

    for enc in encs:
        matches = face_recognition.compare_faces(encodings, enc)
        if True in matches:
            return jsonify({"success": True, "name": "Farmer"})
    
    return jsonify({"success": False})

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        contact = request.form['contact']
        email = request.form.get('email', '')
        password = request.form['password']
        state = request.form['state']
        district = request.form['district']

        # Save to database
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('INSERT INTO users (name, contact, email, password, state, district) VALUES (?, ?, ?, ?, ?, ?)',
                  (name, contact, email, password, state, district))
        conn.commit()
        conn.close()

        # DO NOT call capture_face(name) here!
        # The user will click the "Capture Face" button on the HTML page to trigger face capture via JS

        return "Registration Successful! Please close this tab to continue."

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']  # email or contact
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE (contact=? OR email=?) AND password=?', 
                  (username, username, password))
        user = c.fetchone()
        conn.close()

        if user:
            return f"Welcome {user[1]}! (Now you can verify face if you want)"
        else:
            return "Login failed. Check username or password."
    return render_template('login.html')

def capture_face(name):
    video_capture = cv2.VideoCapture(0)
    print("Press 's' to capture your face")
    while True:
        ret, frame = video_capture.read()
        cv2.imshow('Capture Face', frame)
        if cv2.waitKey(1) & 0xFF == ord('s'):
            path = f'faces/{name}.jpg'
            cv2.imwrite(path, frame)
            print(f"Face saved at {path}")
            break
    video_capture.release()
    cv2.destroyAllWindows()

def verify_face(name):
    known_image = face_recognition.load_image_file(f'faces/{name}.jpg')
    known_encoding = face_recognition.face_encodings(known_image)[0]

    video_capture = cv2.VideoCapture(0)
    print("Press 'q' to quit after face recognition")
    verified = False

    while True:
        ret, frame = video_capture.read()
        rgb_frame = frame[:, :, ::-1]
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces([known_encoding], face_encoding)
            if True in matches:
                verified = True
                break

        cv2.imshow('Verify Face', frame)
        if cv2.waitKey(1) & 0xFF == ord('q') or verified:
            break

    video_capture.release()
    cv2.destroyAllWindows()
    return verified

