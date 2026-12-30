# AttendIQ – AI-Powered Smart Attendance Management System

AttendIQ is an AI-powered attendance management system designed to simplify classroom attendance using **Face Recognition, Voice Recognition, and QR Code-based student enrollment**.

The system provides separate portals for teachers and students, allowing teachers to manage subjects, verify student identities, record attendance, and generate reports, while students can enroll in subjects and track their attendance history.

---

## Features

### 1. Authentication & User Management
- Separate Teacher and Student portals.
- Secure authentication using Supabase Auth.
- Student and teacher profile management.
- Session management and logout functionality.

### 2. Face Recognition
- Student face registration using camera or image upload.
- Face embedding generation using `face_recognition`.
- 128-dimensional face embeddings.
- Classroom photo upload and face detection.
- Face matching and candidate ranking.
- Face distance displayed as supporting verification evidence.

### 3. Voice Recognition
- Student voice registration through microphone recording.
- Voice embedding generation using Resemblyzer.
- 256-dimensional voice embeddings.
- Voice verification using cosine similarity.
- Teacher-side voice attendance verification.

### 4. QR Code-Based Enrollment
- Teachers can create and manage subjects.
- QR codes are generated for subject enrollment.
- Students can join subjects using QR codes or enrollment codes.
- Subject enrollment is managed through the database.

### 5. Teacher Dashboard
- Manage subjects and enrolled students.
- Upload classroom photographs.
- Run face recognition analysis.
- Access voice attendance verification.
- Review detected student candidates.
- Manually select students for attendance confirmation.
- View attendance records and subject-wise summaries.
- Filter attendance by subject and date.
- Export attendance records as CSV files.

### 6. Student Dashboard
- View enrolled subjects.
- Register face and voice biometrics.
- Test biometric verification.
- View attendance history.
- Filter records by subject and date.
- Download personal attendance reports.

### 7. Attendance Management
- Multimodal verification using face and voice evidence.
- Manual attendance fallback for students missed by recognition.
- Explicit teacher confirmation before saving attendance.
- Duplicate attendance protection.
- Subject-wise attendance tracking.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Database | Supabase PostgreSQL |
| Authentication | Supabase Auth |
| Face Recognition | face_recognition, dlib |
| Image Processing | OpenCV, NumPy, Pillow |
| Voice Recognition | Resemblyzer, Librosa, PyTorch |
| QR Code Generation | Segno |
| Data Processing | Pandas |
| Reporting | CSV |

---

## Project Architecture

AttendIQ follows a modular architecture that separates the user interface, database operations, biometric processing, and application workflows.

```text
AI-Attendance-System/
│
├── app.py
├── home_screen.py
│
├── src/
│   ├── screens/
│   │   ├── home_screen.py
│   │   ├── student_screen.py
│   │   └── teacher_screen.py
│   │
│   ├── components/
│   │   ├── header.py
│   │   ├── footer.py
│   │   ├── subject_card.py
│   │   └── dialog_*.py
│   │
│   ├── pipelines/
│   │   ├── face_pipeline.py
│   │   └── voice_pipeline.py
│   │
│   ├── database/
│   │   ├── config.py
│   │   └── db.py
│   │
│   └── ui/
│       └── base_layout.py
│
├── tests/
│
├── requirements.txt
├── README.md
└── .gitignore
```

*Note: The structure above illustrates the main modules. Some test files may currently be located in the project root.*

---

## How It Works

### Teacher Workflow

1. Teacher logs into the application.
2. Creates a subject and manages enrollment.
3. Shares the QR code or enrollment code with students.
4. Uploads classroom photographs.
5. Runs face recognition to identify possible students.
6. Uses voice verification when required.
7. Reviews the recognition results.
8. Selects and manually confirms the students whose attendance should be recorded.
9. Views attendance reports and downloads CSV files.

### Student Workflow

1. Student registers or logs into the application.
2. Completes their student profile.
3. Registers face and voice biometrics.
4. Joins a subject using its QR code or enrollment code.
5. Views enrolled subjects.
6. Tracks attendance history and downloads reports.

---

## Database Design

AttendIQ uses Supabase PostgreSQL for persistent storage and Supabase Auth for authentication.

The primary database tables include:

| Table | Purpose |
|---|---|
| `teachers` | Stores teacher profile information |
| `students` | Stores student profiles and biometric embeddings |
| `subjects` | Stores subject details |
| `subject_students` | Maintains student-subject enrollment |
| `attendance_logs` | Stores confirmed attendance records |

### Important Database Relationships

- One teacher can manage multiple subjects.
- Students can enroll in multiple subjects.
- `subject_students` maintains the many-to-many relationship between students and subjects.
- `attendance_logs` connects students with subjects and records attendance timestamps.

---

## Installation and Setup

### Prerequisites

- Python 3.11.9
- Git
- Supabase account
- Webcam or camera for face recognition
- Microphone for voice recognition

### Step 1: Clone the Repository

```bash
git clone https://github.com/Mahak-chauhan/AttendIQ.git
```

### Step 2: Navigate to the Project

```bash
cd AttendIQ
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Supabase

1. Create or open your Supabase project.
2. Configure the required database tables and SQL functions.
3. Configure authentication and Row Level Security (RLS) policies.
4. Add your Supabase project URL and publishable key using the configuration method expected by `src/database/config.py`.
5. Never expose service-role keys or other secret credentials in public repositories.

### Step 7: Run the Application

```bash
python -m streamlit run app.py
```

The application should open in your browser at:

```text
http://localhost:8501
```

---

## Security and Privacy

AttendIQ follows important security practices:

- Supabase authentication for user access.
- Row Level Security (RLS) for database access control.
- RPC-based database operations for protected workflows.
- Face embeddings are validated as 128-dimensional numeric vectors.
- Voice embeddings are validated as 256-dimensional numeric vectors.
- Biometric embeddings are not displayed in the user interface.
- Temporary image and audio files are cleaned up after processing.
- Biometric similarity scores are treated as supporting evidence, not guaranteed identity probabilities.
- Attendance is saved only after explicit teacher confirmation.

---

## Current Limitations

- Face and voice recognition depend on camera and microphone quality.
- Recognition accuracy can be affected by lighting, background noise, and recording quality.
- Teachers must review recognition results before confirming attendance.
- Students who are not detected can be added through manual attendance fallback.
- The current attendance database stores confirmed present marks; absent students are not stored as separate attendance records.
- Authenticated end-to-end testing is still required to validate all live Supabase workflows.

---

## Future Enhancements

- Real-time classroom face recognition.
- Improved multimodal verification.
- Advanced attendance analytics and visual reports.
- Automated attendance notifications.
- Improved mobile responsiveness.
- More comprehensive authenticated integration testing.

---

## Project Information

**Project Name:** AttendIQ

**Category:** Artificial Intelligence / Machine Learning / Web Application

**Primary Goal:** Smart and secure classroom attendance management.

**Developer:** Mahak Chauhan

**GitHub Repository:** https://github.com/Mahak-chauhan/AttendIQ

---

## License

This project is developed for educational and demonstration purposes. Add an appropriate open-source license before permitting reuse or redistribution.
