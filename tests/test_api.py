from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)

@patch("app.main.scraper.get_email", new_callable=AsyncMock)
def test_get_email(mock_get_email):
    mock_get_email.return_value = "test@example.com"
    response = client.get("/api/email")
    assert response.status_code == 200
    assert response.json() == {"email": "test@example.com"}

@patch("app.main.scraper.get_inbox", new_callable=AsyncMock)
def test_get_inbox(mock_get_inbox):
    mock_inbox_data = [
        {"id": "1", "sender": "Sender 1", "subject": "Subject 1", "time": "10:00"},
        {"id": "2", "sender": "Sender 2", "subject": "Subject 2", "time": "10:15"}
    ]
    mock_get_inbox.return_value = mock_inbox_data
    response = client.get("/api/inbox")
    assert response.status_code == 200
    assert response.json() == mock_inbox_data

@patch("app.main.scraper.get_email_by_id", new_callable=AsyncMock)
def test_get_email_by_id_found(mock_get_email_by_id):
    mock_email_data = {
        "id": "1",
        "sender": "Sender 1",
        "subject": "Subject 1",
        "time": "10:00",
        "body": "Hello World"
    }
    mock_get_email_by_id.return_value = mock_email_data
    response = client.get("/api/email/1")
    assert response.status_code == 200
    assert response.json() == mock_email_data

@patch("app.main.scraper.get_email_by_id", new_callable=AsyncMock)
def test_get_email_by_id_not_found(mock_get_email_by_id):
    mock_get_email_by_id.return_value = None
    response = client.get("/api/email/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Email not found"}

@patch("app.main.scraper.refresh_email", new_callable=AsyncMock)
def test_refresh_email(mock_refresh_email):
    mock_refresh_email.return_value = "new@example.com"
    response = client.post("/api/email/refresh")
    assert response.status_code == 200
    assert response.json() == {"email": "new@example.com"}

@patch("app.main.scraper.get_email", new_callable=AsyncMock)
def test_get_email_internal_error(mock_get_email):
    mock_get_email.side_effect = Exception("Browser crashed")
    response = client.get("/api/email")
    assert response.status_code == 500
    assert response.json() == {"detail": "Failed to retrieve email address"}
