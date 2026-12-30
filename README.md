
# Student Management System

## Project Overview

A web-based Student Management System developed as a
Cloud Computing and DevOps semester project.

The project demonstrates end-to-end web application
deployment using DevOps tools and Microsoft Azure.

## Features

- Add new students
- View student records
- Search students
- Edit student information
- Delete student records
- Duplicate roll number validation
- Automated testing
- Application health check

## Technology Stack

### Application
- Python
- Flask
- HTML
- CSS
- SQLite

### DevOps Tools
- Git
- GitHub
- Docker
- Docker Hub
- Jenkins
- GitHub Actions
- Microsoft Azure

## Local Installation

Create a virtual environment:

    python -m venv .venv

Activate the virtual environment on Windows:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Initialize the database:

    python database.py

Run the application:

    python app.py

Open in your browser:

    http://127.0.0.1:5000

## Automated Testing

Run the automated test suite:

    python -m pytest -v

The application currently includes 10 automated tests.

## Health Check

    http://127.0.0.1:5000/health

## Project Status

- [x] Application development
- [x] SQLite database integration
- [x] CRUD operations
- [x] Automated testing
- [ ] GitHub collaboration
- [ ] Docker containerization
- [ ] Docker Hub publishing
- [ ] Jenkins CI/CD
- [ ] GitHub Actions CI/CD
- [ ] Microsoft Azure deployment
- [ ] Monitoring and rollback

## Team Members

- Yawar Ahmed
- Team Member 2
- Team Member 3

## Disclaimer

This application is an educational prototype.
Use fictional student records only.
