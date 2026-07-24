# Urja Meter Ops API Service

A modern RESTful API wrapper built over the legacy "Urja Meter Ops" internal web portal.

## Quickstart

### 1. Requirements
- Python 3.10+

### 2. Setup & Execution
```bash
git clone [https://github.com/yourusername/flock-urja-api.git](https://github.com/yourusername/flock-urja-api.git)
cd flock-urja-api

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000