# Finance App Advanced

A full-stack personal finance management web application built with Flask. This project includes user registration, face-based biometric login, transaction tracking, smart budget alerts, fraud detection, report generation, and optional SMS notifications via Twilio.

## Key Features

- User registration with biometric face capture
- Login with password or face recognition
- Transaction management (income and expenses)
- Monthly and yearly analytics dashboards
- Budget monitoring and smart alerts
- Financial goal tracking with progress monitoring
- Savings recommendation guidance for goal planning
- Fraud detection for suspicious spending patterns
- PDF financial report generation
- Optional SMS alerts for high-priority budget warnings
- SQLite database storage with alert and user settings support

## Project Structure

- `app.py` - Main Flask web application
- `alerts_fraud.py` - Smart alert and fraud detection logic
- `init_db.py` - Creates primary database tables (`users`, `transactions`)
- `update_db_alerts.py` - Adds alert, fraud, and user settings tables
- `templates/` - HTML templates for pages such as login, register, alerts, budget, chatbot
- `user_faces/` - Stored face images for biometric login
- `SMS_SETUP.md` - Twilio SMS configuration guide
- `.env.example` - Example environment variables for Twilio

## Technology Stack

- Backend language: **Python 3.7+**
- Backend framework: **Flask**
- Frontend: **HTML**, **CSS**, **Bootstrap 5**, **JavaScript**
- Database: **SQLite** (
`database.db`)
- Face detection / image processing: **OpenCV**
- PDF reporting: **ReportLab**
- Environment config: **python-dotenv**
- Optional SMS integration: **Twilio Python SDK**

## AI / Assistant Models

- This project does not use an external LLM or third-party AI model service for the chatbot.
- The chatbot is implemented as a **rule-based assistant** that interprets keywords and returns answers from transaction data.
- Face recognition uses **OpenCV Haar cascade face detection**, which is a classical computer vision model.

## AI Features and Algorithms

- Face detection: OpenCV Haar cascade classifier (`haarcascade_frontalface_default.xml`)
- Budget alerting: threshold-based alerts using stored user budget and expense totals
- Unusual spending detection: compares current category transaction amount to 30-day historical averages and triggers alerts when the amount exceeds a user threshold
- Fraud detection algorithms:
  - duplicate transaction detection
  - unusual amount detection
  - rapid successive transaction detection
  - payment method anomaly detection
- Recurring expense detection: frequency-based detection of repeated category and amount patterns
- Chatbot logic: keyword matching and response generation using current user transaction summaries
- Budget recommendation: calculates next budget suggestion as average monthly expense multiplied by `1.1`

## Requirements

- Python 3.7+
- Flask
- Werkzeug
- OpenCV (`opencv-python`)
- NumPy
- ReportLab
- python-dotenv
- Twilio Python SDK (optional for SMS alerts)

## Installation

1. Clone or copy the project folder.
2. Create a virtual environment and activate it:

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate   # Windows
```

3. Install dependencies:

```bash
pip install flask werkzeug opencv-python numpy reportlab python-dotenv twilio
```

4. Create the database:

```bash
python init_db.py
```

5. Update the database schema for alerts and settings:

```bash
python update_db_alerts.py
```

6. Create a `.env` file from `.env.example` if you want SMS support.

## Environment Variables

Create a `.env` file at the project root with the following values:

```ini
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

> Note: The application automatically adds the `+91` prefix for Indian phone numbers during SMS delivery.

## How to Run

Start the Flask application:

```bash
python app.py
```

Open your browser at:

```
http://127.0.0.1:5000
```

## Usage

### Registration

- Complete the registration form
- Proceed to face registration
- Grant camera permission
- Capture your face
- Complete registration

The app stores a face image in `user_faces/<email>_face.jpg`.

### Login

- Use email/password login normally
- Or toggle face login and verify your face using the webcam

### Transactions and Analytics

- Add income and expense transactions
- View spending trends and monthly summaries
- See category-wise expense breakdowns

### Alerts

- Smart alerts are generated for budget breaches and unusual spending
- Alerts appear in the alerts dashboard
- High severity budget alerts can trigger SMS if Twilio is configured

## SMS Alerts

SMS is supported via Twilio for budget alerts only.

- SMS alerts require valid Twilio credentials in `.env`
- The application will print debug output when SMS is sent or if Twilio is not configured
- Alerts are sent only for **high severity** budget breaches (when budget is exceeded)

## Notes

- Face recognition in this project uses live face detection only and does not perform face matching with stored embeddings.
- Stored face images are saved locally in `user_faces/`.
- The database uses SQLite and stores data in `database.db`.
- The budget page includes optional SMS setup instructions for Twilio.

## Troubleshooting

- If camera capture fails, verify browser camera permissions
- If face registration fails, ensure the face is centered and well-lit
- If SMS does not send, check Twilio configuration and account status
- If alerts are not generated, verify transaction entries and budget thresholds

## Additional Files

- `add_test_data.py` - Populate the database with sample records
- `check_data.py` - Inspect or validate database content
- `clear_data.py` - Clear test data from the database
- `update_db.py` - Additional database updates
- `report.pdf` and `Financial_Report.pdf` - Example generated reports

## Author
- Project adapted from a personal finance management app with biometric login and smart alerts

---

This README is generated as a project report for the Finance App Advanced workspace.
