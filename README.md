# 🚗 Smart Parking System

### Full-Stack Multi-Storey Parking Management Platform

A full-stack parking management application that automates vehicle registration, intelligent parking-slot allocation, EV parking, checkout, fee calculation, receipts, transaction history, and parking analytics.

Built with **React 19, FastAPI, Python, C++, SQLite, JWT authentication, and Docker**, this project transforms a traditional parking-management workflow into a web-based application with a separately accessible public demo and protected administrator portal.

<p align="center">

**🚀 [EXPLORE THE LIVE DEMO](https://multi-storey-parking-system-1.onrender.com)**

*No account or password required for the public demo.*

</p>

---

## 📌 Project Overview

Traditional parking facilities often depend on manual vehicle records, availability tracking, and fee calculations. These processes can become difficult to manage as the number of vehicles and parking spaces increases.

The Smart Parking System addresses these challenges through a centralized application that manages parking operations across multiple floors.

The project demonstrates practical full-stack development concepts, including:

- Frontend development and API integration.
- REST API design and backend validation.
- Relational database design and transaction management.
- Native C++ integration with Python.
- Authentication and protected resources.
- Automated testing and continuous integration.
- Containerization and cloud deployment.

## ✨ Key Features

### 🚘 Vehicle Management

- Register vehicles using their registration numbers.
- Support for regular cars and electric vehicles.
- Indian vehicle registration number validation and normalization.
- Prevent duplicate vehicle registrations.
- Track active parking sessions and completed vehicle history.

### 🅿️ Multi-Floor Parking Management

- Three parking floors with 15 parking slots.
- Five slots on each floor.
- Dedicated CAR and EV parking spaces.
- Automatic allocation of compatible available slots.
- Live occupied and available slot status.
- Prevention of duplicate active parking sessions.

### ⚡ Electric Vehicle Parking

- Separate EV parking-slot classification.
- Automatic allocation based on vehicle type.
- EV-specific parking fee calculation through the C++ engine.

### 💳 Checkout and Billing

- Checkout vehicles using their registration numbers.
- Calculate parking duration automatically.
- Apply hourly billing with rounded-up billable hours.
- Calculate vehicle-specific parking fees using the C++ engine.
- Generate a parking receipt.
- Record completed transactions and payment status.

### 📊 Dashboard and Analytics

- Overall parking occupancy percentage.
- Available parking capacity.
- Active vehicle count.
- CAR and EV breakdown.
- Total parking revenue.
- Average revenue per completed transaction.
- Active parking table.
- Floor-wise slot visualization.
- Completed parking transaction history.

### 🔐 Authentication and Security

- JWT-based administrator authentication.
- Protected administrator API endpoints.
- Password hashing using PBKDF2-HMAC-SHA256.
- Configurable administrator credentials.
- Environment-based production JWT secret validation.
- Request validation using Pydantic.
- Parameterized SQL queries.
- Separate public demo API and database.

### 🌐 Public Recruiter Demo

The application provides two access paths from the same welcome page:

| Access | Description |
|---|---|
| **Explore Live Demo** | Anonymous access to an interactive sample parking environment. No login required. |
| **Administrator Login** | Separate authenticated access to administrator functionality. |

Recruiters can explore the application without creating an account or requesting credentials.

The public demo includes:

- Three floors and 15 sample parking slots.
- Sample CAR and EV vehicles.
- Vehicle registration and parking.
- Automatic slot allocation.
- Checkout and receipt generation.
- Parking history and revenue updates.

**Demo data isolation:** Public demo operations use a separate SQLite database from the administrator database. Public demo activity does not modify administrator parking records.

Demo records are disposable and may reset when the hosting service restarts or redeploys. The public demo is a shared sample environment, not a separate private database for each visitor.

---

## 🖥️ Application Workflow

```mermaid
flowchart TD
    A[Open Smart Parking Application] --> B{Choose Access}
    B -->|Explore Live Demo| C[Public Demo Dashboard]
    B -->|Administrator Login| D[JWT Authentication]
    D --> E[Administrator Dashboard]
    C --> F[Register Vehicle]
    E --> F
    F --> G[Validate Vehicle Details]
    G --> H[Find Compatible Available Slot]
    H --> I[Create Active Parking Session]
    I --> J[Update Slot Availability]
    J --> K[Vehicle Checkout]
    K --> L[Calculate Parking Duration]
    L --> M[C++ Fee Calculation Engine]
    M --> N[Generate Receipt and Payment Record]
    N --> O[Update Parking History and Revenue]
```

### Typical Parking Journey

1. Open the application.
2. Enter through the public demo or administrator login.
3. Register a vehicle using its registration number.
4. Select CAR or EV.
5. The backend validates the vehicle and finds a compatible available slot.
6. The parking session is created and slot availability is updated.
7. At checkout, the system calculates the parking duration and fee.
8. The application generates a receipt and records the completed transaction.
9. Dashboard analytics and parking history reflect the completed session.

---

## 🏗️ System Architecture

The application follows a frontend-backend architecture with a dedicated native C++ fee-calculation component.

```mermaid
flowchart TB
    U[User / Recruiter / Administrator]
    F[React 19 + Vite Frontend]
    API[FastAPI REST API]
    AUTH[JWT Authentication]
    DB[(SQLite Database)]
    DEMO[(Separate Demo SQLite Database)]
    PY[Python C++ Integration]
    CPP[C++ Parking Fee Engine]

    U --> F
    F --> API
    API --> AUTH
    API --> DB
    API --> DEMO
    API --> PY
    PY --> CPP
```

### Architecture Components

| Component | Responsibility |
|---|---|
| React frontend | User interface, dashboard, forms, parking visualization, and receipts |
| FastAPI backend | REST APIs, business workflows, validation, and request handling |
| Python | Backend application logic and native library integration |
| C++ engine | Parking fee calculation |
| SQLite | Administrator and demo data persistence |
| JWT | Administrator authentication |
| Docker | Containerized application deployment |
| GitHub Actions | Automated testing, linting, and build verification |
| Render | Cloud hosting for frontend and backend services |

### Backend Design

The backend separates database access into repository modules, including:

- `SQLiteParkingRepository`
- `SQLiteVehicleRepository`

The application uses SQLite transactions for important parking operations. Parking allocation and checkout use transaction boundaries to help maintain consistency when multiple operations access parking data.

The public demo has its own database initialization and data-access logic, separate from the administrator database.

---

## 🧮 C++ Parking Fee Calculation Engine

One of the important technical aspects of this project is the integration of a native C++ component into a Python backend.

Instead of implementing all fee-calculation logic directly in Python, the application calls a compiled C++ shared library through Python's `ctypes` module.

### Fee Calculation Rules

| Vehicle Type | Hourly Rate |
|---|---:|
| Regular Car (CAR) | ₹50 |
| Electric Vehicle (EV) | ₹75 |

The engine rounds the parking duration up to the next billable hour, with a minimum charge of one hour.

**Example:** A parking duration of 2.3 hours is billed as 3 hours.

### Integration Flow

```text
FastAPI Checkout Endpoint
          |
          v
Python Parking Engine Wrapper
          |
          v
Python ctypes
          |
          v
Compiled C++ Shared Library
          |
          v
Parking Fee Result
          |
          v
Receipt and Payment Record
```

The C++ engine is compiled into a shared library and loaded by the Python backend at runtime.

This demonstrates practical interoperability between C++ and Python in a full-stack application.

---

## 🗄️ Database Design

The SQLite database organizes the parking system around the following entities:

| Table | Purpose |
|---|---|
| `floors` | Parking floor information |
| `slots` | Parking slot type and availability |
| `vehicles` | Registered vehicle details |
| `parking_sessions` | Vehicle entry, exit, duration, and parking status |
| `payments` | Completed payment records |
| `users` | Administrator account information |

The public demo uses its own SQLite database with separate demo tables for slots, vehicles, parking sessions, and payments.

### Important Data Relationships

- Each parking slot belongs to a floor.
- Each parking session references a vehicle and a slot.
- A completed parking session can have an associated payment record.
- Administrator and public demo records are stored separately.

---

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React 19, JavaScript, Vite, Axios |
| Backend | Python, FastAPI |
| API Validation | Pydantic |
| Native Integration | C++, Python `ctypes` |
| Database | SQLite |
| Authentication | JWT, PBKDF2-HMAC-SHA256 |
| Containerization | Docker, Docker Compose |
| Deployment | Render |
| Testing | Pytest, FastAPI TestClient |
| Code Quality | ESLint |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

---

## 🌐 Live Deployment

**Live Application:** [Smart Parking System](https://multi-storey-parking-system-1.onrender.com)

The application is deployed on Render using separate frontend and backend services.

### Deployment Architecture

| Service | Hosting |
|---|---|
| React frontend | Render Static Site |
| FastAPI backend | Render Web Service |
| Administrator database | SQLite |
| Public demo database | Separate SQLite database |
| C++ fee engine | Compiled and integrated with backend |

### Developer Resources

- [Backend API Documentation — FastAPI Swagger UI](https://multi-storey-parking-system.onrender.com/docs)
- [GitHub Repository](https://github.com/tenali28/Multi-Storey-Parking-System)

**Hosting note:** The application uses Render's free hosting tier. The backend may take some time to respond after periods of inactivity. The hosted SQLite data is subject to the hosting environment's filesystem persistence and may reset after service restarts or redeployments.

---

## ⚙️ Run Locally

### Prerequisites

Install the following:

- Python 3.12
- Node.js 22 or later
- npm
- A C++ compiler such as `g++`
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/tenali28/Multi-Storey-Parking-System.git

cd Multi-Storey-Parking-System
```

### 2. Build the C++ Fee Engine

Create the build directory:

```bash
mkdir -p cpp-engine/build
```

Compile the C++ shared library on Linux:

```bash
g++ -shared -fPIC -Icpp-engine/include \
cpp-engine/src/ParkingEngineAPI.cpp \
-o cpp-engine/build/libparking_engine.so
```

The backend loads this compiled library through Python `ctypes`.

### 3. Set Up the Backend

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r backend/requirements.txt
```

For local development, configure the environment:

```env
APP_ENV=development
FRONTEND_URL=http://localhost:5173
ADMIN_PASSWORD=your-local-admin-password
JWT_SECRET=your-local-development-secret
```

Start the backend from the repository root:

```bash
uvicorn backend.main:app --reload
```

Backend API:

```text
http://localhost:8000
```

Swagger API documentation:

```text
http://localhost:8000/docs
```

### 4. Set Up the Frontend

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

### 5. Run with Docker Compose

The repository also includes Dockerfiles for the frontend and backend, along with a Docker Compose configuration.

Configure the environment variables required by `docker-compose.yml`:

```env
JWT_SECRET=replace-with-a-long-random-secret
ADMIN_PASSWORD=your-secure-admin-password
FRONTEND_URL=http://localhost:5173
```

Then start the application:

```bash
docker compose up --build
```

The application services are exposed on:

| Service | Local URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

**Security:** Use strong, private credentials and a randomly generated JWT secret for production. Do not commit `.env` files, passwords, or production secrets to GitHub.

---

## 🔌 API Overview

The FastAPI backend exposes endpoints for authentication, vehicle management, parking operations, and public demo access.

### Administrator API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/login` | Administrator login |
| GET | `/auth/me` | Retrieve authenticated user |
| GET | `/parking-slots` | Retrieve parking slots |
| POST | `/vehicles` | Register a vehicle |
| GET | `/vehicles` | Retrieve registered vehicles |
| POST | `/parking` | Park a vehicle |
| POST | `/checkout` | Checkout and generate receipt |
| GET | `/active-parking` | Retrieve active parking sessions |
| GET | `/parking-history` | Retrieve completed transactions |
| GET | `/health` | Backend health check |

Administrator parking endpoints require authentication where applicable.

### Public Demo API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/demo/dashboard` | Retrieve public demo dashboard |
| POST | `/demo/parking` | Register and park a demo vehicle |
| POST | `/demo/checkout` | Checkout a demo vehicle |

The public demo endpoints are designed for anonymous access and operate on the separate demo database.

For request and response schemas, use the [interactive Swagger documentation](https://multi-storey-parking-system.onrender.com/docs).

---

## 🧪 Testing and Continuous Integration

The project includes automated backend tests and frontend quality checks.

### Backend Testing

The backend test suite uses:

- Pytest
- FastAPI TestClient
- Isolated test databases
- API response assertions
- Parking workflow tests
- Authentication tests
- Demo database isolation tests

The public demo tests verify that:

- Demo dashboard access does not require administrator login.
- The initial demo environment contains 15 slots and sample vehicles.
- Demo vehicle parking and checkout work.
- Completed demo transactions appear in history.
- Demo operations do not modify administrator parking-slot data.

### Frontend Checks

- ESLint validation.
- Production build verification.

### GitHub Actions CI

The GitHub Actions workflow runs backend and frontend checks.

| CI Job | Validation |
|---|---|
| Backend | Python dependency installation and automated tests |
| C++ | Shared library compilation |
| Frontend | ESLint and production build |

These checks help catch integration and build issues before changes are merged into the main branch.

---

## 🔒 Security and Configuration Notes

- Administrator endpoints use JWT authentication.
- Passwords are stored as PBKDF2-HMAC-SHA256 hashes with salts.
- Production mode requires a configured JWT secret with at least 32 bytes.
- Administrator credentials are configurable through environment variables.
- Pydantic validates incoming request data.
- SQL queries use parameterized values.
- Public demo data is stored separately from administrator data.

The public demo is intended for evaluation and demonstration. It should not be treated as a production payment-processing platform or as a multi-tenant service with private per-visitor data.

---

## 🚀 Possible Future Enhancements

The current project implements the core parking workflow. Potential future improvements include:

- Role-based access for multiple staff members.
- PostgreSQL for production-oriented persistence.
- Database migrations and schema versioning.
- Real payment gateway integration.
- QR-code-based vehicle entry and checkout.
- Reservation and advance-booking functionality.
- Parking occupancy reports and exportable analytics.
- Automated deployment and monitoring improvements.
- Per-visitor demo sessions or resettable demo environments.

---

## 🎯 What This Project Demonstrates

This project brings together several important software engineering concepts:

- Designing and developing a full-stack application.
- Building REST APIs with FastAPI.
- Structuring backend data access using repository classes.
- Designing relational database tables and relationships.
- Managing parking operations with database transactions.
- Integrating a compiled C++ library into Python.
- Implementing JWT-based authentication.
- Separating public demo data from administrator data.
- Writing automated API tests.
- Building and deploying containerized services.
- Using GitHub Actions for continuous integration.

It is a practical demonstration of how multiple technologies can work together to solve a real-world management problem.

---

## 👨‍💻 Author

**Pandu**

GitHub: [@tenali28](https://github.com/tenali28)

---

<p align="center">

**Smart Parking System**

*Designed and developed as a full-stack software engineering project.*

</p>
