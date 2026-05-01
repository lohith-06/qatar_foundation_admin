# Qatar Foundation Admin Portal Backend

This is a ready-made Flask backend project for the **Certify Me / Qatar Foundation Admin Portal** assignment. It implements secure authentication, password reset token generation, and full CRUD for opportunities while keeping the frontend files untouched.

## Features

- Admin sign up with validation
- Admin login with hashed passwords and remember-me support
- Forgot password with 1-hour token generation logged in the console
- Session-based authentication using Flask-Login
- Opportunity CRUD scoped to the logged-in admin
- SQLite database by default, PostgreSQL-ready through `DATABASE_URL`
- JSON responses for dashboard CRUD integration

## Project Structure

```text
qatar_foundation_admin/
├── app.py
├── config.py
├── models.py
├── routes.py
├── requirements.txt
├── README.md
├── static/
│   ├── admin.css
│   └── admin.js
└── templates/
    ├── index.html
    ├── login.html
    └── dashboard.html
```

## Setup

1. Clone your assignment repository and move into the backend folder.
2. Create a virtual environment:
   - Windows: `python -m venv venv && venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv venv && source venv/bin/activate`
3. Install dependencies:
   - `pip install -r requirements.txt`
4. Run the app:
   - `python app.py`
5. Open your browser at [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Environment Variables

Optional environment variables:

- `SECRET_KEY=your-secret-key`
- `DATABASE_URL=postgresql://username:password@localhost/dbname`

If `DATABASE_URL` is not set, SQLite is used automatically.

## API Endpoints

### Authentication

- `POST /signup` or `POST /api/signup`
- `POST /login` or `POST /api/login`
- `POST /forgot-password` or `POST /api/forgot-password`
- `POST /reset-password/<token>` or `POST /api/reset-password/<token>`
- `POST /logout` or `GET /logout`
- `GET /api/me`

### Opportunities

- `GET /api/opportunities`
- `POST /api/opportunities`
- `GET /api/opportunities/<id>`
- `PUT /api/opportunities/<id>`
- `POST /api/opportunities/<id>/edit`
- `DELETE /api/opportunities/<id>`

## Sample JSON Payloads

### Sign Up

```json
{
  "full_name": "Admin User",
  "email": "admin@example.com",
  "password": "Password@123",
  "confirm_password": "Password@123"
}
```

### Login

```json
{
  "email": "admin@example.com",
  "password": "Password@123",
  "remember": true
}
```

### Create Opportunity

```json
{
  "name": "Data Analytics Internship",
  "duration": "3 Months",
  "start_date": "2026-06-01",
  "description": "Hands-on analytics internship for students.",
  "skills": "Python, SQL, Power BI",
  "category": "Internship",
  "future_opportunities": "Possible full-time conversion",
  "max_applicants": 50
}
```

## Testing with cURL

### 1. Sign Up

```bash
curl -X POST http://127.0.0.1:5000/api/signup \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Admin User","email":"admin@example.com","password":"Password@123","confirm_password":"Password@123"}'
```

### 2. Login

```bash
curl -c cookies.txt -X POST http://127.0.0.1:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"Password@123","remember":true}'
```

### 3. Create Opportunity

```bash
curl -b cookies.txt -X POST http://127.0.0.1:5000/api/opportunities \
  -H "Content-Type: application/json" \
  -d '{"name":"Data Analytics Internship","duration":"3 Months","start_date":"2026-06-01","description":"Hands-on analytics internship for students.","skills":"Python, SQL, Power BI","category":"Internship","future_opportunities":"Possible full-time conversion","max_applicants":50}'
```

### 4. View Opportunities

```bash
curl -b cookies.txt http://127.0.0.1:5000/api/opportunities
```

### 5. Update Opportunity

```bash
curl -b cookies.txt -X PUT http://127.0.0.1:5000/api/opportunities/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Updated Internship","duration":"4 Months","start_date":"2026-06-15","description":"Updated description","skills":"Python, SQL, Tableau","category":"Internship","future_opportunities":"Extended track","max_applicants":60}'
```

### 6. Delete Opportunity

```bash
curl -b cookies.txt -X DELETE http://127.0.0.1:5000/api/opportunities/1
```

## Important integration note

The provided frontend should remain unchanged. Before final submission, inspect the browser Network tab or the existing JS submit handlers and, if needed, align exact route names and field names with the UI. This backend already supports common variants such as `name/title`, `start_date/startDate`, `max_applicants/maxApplicants`, and `confirm_password/confirmPassword` to reduce mismatch risk.

## What to explain in your submission

- Passwords are never stored in plain text; they are hashed using Werkzeug.
- Every opportunity is linked to the logged-in admin through `admin_id`.
- Protected routes use Flask-Login to prevent unauthorized access.
- Forgot password always returns a success message to prevent email enumeration.
- Opportunity CRUD routes return JSON, which supports dynamic updates without page refresh.
