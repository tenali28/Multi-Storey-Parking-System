# 🚗 Smart Parking System

### Full-Stack Parking Management Platform with React, FastAPI, C++, SQLite & Docker

A modern full-stack parking management system designed to automate vehicle entry, parking-slot allocation, EV parking management, checkout, billing, transaction tracking, and parking analytics through a web-based dashboard.



This project evolves a traditional C++ console-based parking application into a complete software system with a **React frontend, FastAPI backend, SQLite database, C++ fee-calculation engine, JWT authentication, automated testing, and Docker-based deployment**.

---

## 📌 Why This Project?

Traditional parking applications often rely on manual tracking or basic console interfaces.



This project demonstrates how a parking system can be transformed into a maintainable full-stack application with:

- 🌐 Web-based dashboard
- 🔐 Authentication and protected APIs
- 🚘 Automated vehicle management
- 🅿️ Intelligent parking-slot allocation
- ⚡ Dedicated EV parking
- 💳 Automatic billing
- 📊 Parking and revenue analytics
- 🗄️ Persistent database storage
- 🔗 C++ and Python integration
- 🧪 Automated testing
- 🐳 Dockerized deployment

The goal is not just to build a UI, but to demonstrate **backend engineering, database design, API development, native-code integration, testing, and deployment practices in one project**.

---

# ✨ Key Features

## 🔐 Authentication & Security

- JWT-based authentication
- Protected API endpoints
- Secure password hashing using PBKDF2-HMAC-SHA256
- Configurable administrator credentials
- Environment-variable based secrets
- Request validation using Pydantic
- Parameterized SQL queries

---

## 🚘 Vehicle Management

The system supports:

- Vehicle registration
- License plate validation and normalization
- Regular cars
- Electric vehicles
- Duplicate active-vehicle prevention
- Vehicle search
- Vehicle history

Example:
```
Vehicle
├── License Plate
├── Vehicle Type
└── Parking Status
```

---

## 🌐 Live Demo & Deployment

The public application opens on a welcome screen with two separate ways to enter:

| Access | Link | What it provides |
|---|---|---|
| 🚀 **Live Demo** | [Explore the Smart Parking Demo](https://multi-storey-parking-system-1.onrender.com) | Anonymous access to an interactive sample parking environment. No account or password required. |
| 🔐 **Admin Login** | [Open Administrator Sign-In](https://multi-storey-parking-system-1.onrender.com) | Separate protected administrator sign-in. Requires administrator credentials. |
| 📘 **API Documentation** | [FastAPI Swagger UI](https://multi-storey-parking-system.onrender.com/docs) | Interactive API reference. |

### What recruiters can explore

- 3 parking floors with 15 sample slots.
- Regular car and electric vehicle registration.
- Automatic compatible-slot allocation.
- Live occupancy and active-parking status.
- Vehicle checkout and fee calculation through the C++ engine.
- Parking receipts and completed parking history.

### Demo data isolation

Public demo operations use a separate SQLite database from administrator parking records. Demo visitors can register, park, and check out sample vehicles without modifying the administrator's parking data. Demo records are disposable and may reset when the hosting service restarts or redeploys.

The administrator dashboard continues to use the existing authenticated API endpoints. Administrator credentials are not published in this repository.

### Deployment architecture

The application is deployed using **Render**, with the frontend and backend hosted as separate services.

| Component | Deployment |
|---|---|
| React Frontend | Render Static Site |
| FastAPI Backend | Render Web Service |
| Administrator Database | SQLite |
| Public Demo Database | Separate SQLite database |
| C++ Fee Calculation Engine | Integrated with FastAPI Backend |

**Hosting note:** The application uses Render's free hosting tier. The backend may take some time to start after periods of inactivity.
