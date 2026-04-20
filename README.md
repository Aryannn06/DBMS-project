# Smart Waste Management System

A comprehensive, web-based system for managing and tracking municipal waste, designed with a focus on ease of use, modern UI, and robust backend operations. 

## Features
- **Dashboard Overview**: Get a bird's eye view of waste collection processes.
- **Manage Staff & Vehicles**: Track the personnel and the fleet managing the waste system.
- **Bin Tracking**: Manage the status, locations, and capacity of waste bins across the city.
- **Complaints Management**: Allow logging and resolution tracking of community complaints.
- **Reports**: Generate and view detailed reports regarding operations and metrics.

## Tech Stack
- **Backend:** Python, Flask, MySQL (`mysql-connector-python`)
- **Frontend:** HTML, modern CSS, JavaScript (Vanilla)

## Project Structure
```
.
├── backend/          # Contains the Flask app (app.py) and backend dependencies
│   ├── app.py        # Main Flask application
│   └── requirements.txt
├── frontend/         # Contains frontend UI components
│   ├── static/       # CSS & JS assets
│   └── templates/    # HTML templates (e.g., bins.html, staff.html, complaints.html)
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- MySQL Server running locally or remotely

### 1. Database Setup
Create a MySQL database named `waste_management`.
Ensure your database has the proper corresponding tables (Bins, Staff, Vehicles, Complaints, Reports). You may need to import your schema if you have an `.sql` file, or the app might initialize it.
Update the database connection details in `backend/app.py` if necessary.

### 2. Backend Setup
Navigate to the backend directory and install the necessary dependencies:
```bash
cd backend
pip install -r requirements.txt
```

### 3. Running the Application
Start the Flask development server:
```bash
python app.py
```
By default, the app will run on `http://127.0.0.1:5000/`. Visit this URL in your web browser.

## Contributing
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.
