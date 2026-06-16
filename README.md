# Temp Mail Scraper API (FastAPI)

A REST API wrapper around `tempail.com` using FastAPI and Playwright.

## Setup & Running

### Requirements
- Python 3.10+
- Node.js (for Playwright dependencies, if running without docker)

### Local installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Install Playwright browser:
   ```bash
   playwright install chromium
   ```
4. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
5. Run the FastAPI development server:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 5000
   ```

### Running with Docker
1. Build and start the container:
   ```bash
   docker compose up --build
   ```

### Running Tests
Execute the test suite using pytest:
```bash
pytest
```

---

## API Endpoints

All responses are returned as JSON.

### Get Current Temporary Email
- **Method:** `GET`
- **Endpoint:** `/api/email`
- **Response Example:**
  ```json
  {
    "email": "example@tempail.com"
  }
  ```

### Get Inbox
- **Method:** `GET`
- **Endpoint:** `/api/inbox`
- **Response Example:**
  ```json
  [
    {
      "id": "abc123xyz",
      "sender": "noreply@github.com",
      "subject": "Verification code",
      "time": "10:15"
    }
  ]
  ```

### Get Email Details
- **Method:** `GET`
- **Endpoint:** `/api/email/<id>`
- **Response Example:**
  ```json
  {
    "id": "abc123xyz",
    "sender": "noreply@github.com",
    "subject": "Verification code",
    "time": "10:15",
    "body": "Your code is 123456"
  }
  ```

### Refresh Email
- **Method:** `POST`
- **Endpoint:** `/api/email/refresh`
- **Response Example:**
  ```json
  {
    "email": "new_address@tempail.com"
  }
  ```
