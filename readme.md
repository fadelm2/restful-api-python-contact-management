# ContactHub - Clean Architecture Contact Management System

A beautiful, modern contact management web application featuring a structured **Python FastAPI backend** using Go-style Clean Architecture, and a responsive **React JS frontend** styled with vanilla CSS glassmorphism, route protection, and real-time contact searching.

---

## Features

- **Secure JWT Authentication**: Login and registration with password hashing (`bcrypt`) and expiration-aware JWT authorization.
- **Protected Routes**: React router routes (e.g. Dashboard) are fully protected; unauthorized requests are redirected to `/login`.
- **Contact CRUD Operations**: Users can create, read, update, and delete their contacts. Each contact's ownership is stored securely.
- **Real-time Search**: Search contact cards by name, email, phone number, or address.
- **Premium Glassmorphism UI**: Beautiful dark-themed aesthetic with animations, custom-styled forms, card grids, modal dialogs, and loaders.
- **Clean Architecture Pattern**: Backend codebase divided into modular delivery (HTTP routers), usecases (business logic), repositories (database queries), entities (DB models), and models (Pydantic DTOs).

---

## Tech Stack

### Backend
- **Core**: Python 3.8+ & FastAPI
- **Database**: SQLite (SQLAlchemy ORM)
- **Security**: JWT (`pyjwt`), Password Hashing (`passlib` + `bcrypt`)
- **Server**: Uvicorn

### Frontend
- **Framework**: React JS (Vite setup)
- **Routing**: React Router DOM (v6)
- **Styling**: Vanilla CSS (Custom design system)

---

## Repository Structure

```text
├── backend/
│   ├── app/
│   │   ├── config/
│   │   │   └── database.py        # Database setup and connection
│   │   ├── entity/
│   │   │   └── models.py          # SQLAlchemy entity models (User, Contact)
│   │   ├── model/
│   │   │   ├── user_dto.py        # Pydantic user request/response validation schemas
│   │   │   └── contact_dto.py     # Pydantic contact request/response validation schemas
│   │   ├── repository/
│   │   │   ├── user_repository.py # Database operations for users
│   │   │   └── contact_repository.py # Database operations for contacts
│   │   ├── usecase/
│   │   │   ├── auth_usecase.py    # Authentication & User registration business logic
│   │   │   └── contact_usecase.py # Contact business logic (CRUD & search filtering)
│   │   ├── delivery/
│   │   │   ├── middleware.py      # Dependency injection to get current authenticated user
│   │   │   ├── auth_router.py     # Auth endpoint HTTP routing
│   │   │   └── contact_router.py  # Contact endpoint HTTP routing
│   │   └── main.py                # App entrypoint (initialization, CORS, routing registration)
│   ├── requirements.txt
│   └── contacts.db                # SQLite database file
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.jsx      # Main contact management dashboard
│   │   │   ├── Login.jsx          # User login component
│   │   │   ├── ProtectedRoute.jsx # Route-guarding HOC wrapper
│   │   │   └── Register.jsx       # User registration component
│   │   ├── context/
│   │   │   └── AuthContext.jsx    # Auth state & api client context
│   │   ├── App.jsx                # Router config & application wrapper
│   │   ├── index.css              # Custom styling / Dark theme glassmorphism CSS
│   │   └── main.jsx               # React entry point
│   ├── package.json
│   └── vite.config.js
└── readme.md
```

---

## Installation & Getting Started

### 1. Running the Backend

Ensure you have Python installed, then follow these steps:

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create a Python virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - **Linux/macOS**:
     ```bash
     source venv/bin/activate
     ```
   - **Windows**:
     ```cmd
     venv\Scripts\activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Start the FastAPI server**:
   ```bash
   uvicorn app.main:app --reload
   ```

The backend server will run on `http://127.0.0.1:8000`. 
Open `http://127.0.0.1:8000/docs` in your browser to inspect and try out the interactive Swagger API documentation.

---

### 2. Running the Frontend

Ensure you have Node.js installed, then follow these steps:

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the React dev server**:
   ```bash
   npm run dev
   ```

The React frontend will start (usually on `http://localhost:5173`). Open that URL in your browser, create an account, log in, and manage your contacts!

---

## API Endpoints

### Authentication Endpoints
- `POST /api/register` - Create a new user account.
- `POST /api/login` - Authenticate user credentials and retrieve a JWT bearer token.

### Contact Endpoints (Authorization Bearer Token required)
- `GET /api/contacts` - Retrieve all contacts for the logged-in user. Supports filtering via `?search=query`.
- `GET /api/contacts/{contact_id}` - Retrieve details for a specific contact.
- `POST /api/contacts` - Create a new contact.
- `PUT /api/contacts/{contact_id}` - Edit an existing contact.
- `DELETE /api/contacts/{contact_id}` - Delete a contact.
