"""Dataset of privacy leak examples."""

SENSITIVE_PATTERNS = {
    'email': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
    'phone': r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
    'credit_card': r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
    'api_key': r'(?i)(api[-_]?key|secret|token)[:\s]*["\']?[a-zA-Z0-9]{20,}["\']?',
    'password': r'(?i)(password|pass|pwd)[:\s]*["\']?[a-zA-Z0-9@#$%^&*]{8,}["\']?',
}

EASY_SAMPLES = [
    {
        "content": "Contact support@company.com or call 555-123-4567 for help.",
        "source": "email",
        "entities": ["email", "phone"],
        "severity": "low",
        "sanitized": "[EMAIL] or call [PHONE] for help."
    },
    {
        "content": "Your API key is sk-1234567890abcdef1234567890abcdef1234567890abcdef",
        "source": "log",
        "entities": ["api_key"],
        "severity": "critical",
        "sanitized": "Your API key is [API_KEY]"
    }
]

MEDIUM_SAMPLES = [
    {
        "content": "User john.doe@email.com (ID:123) used card ****-****-****-1234 at 2024-01-01 10:00",
        "source": "transaction_log",
        "entities": ["email", "credit_card"],
        "severity": "high",
        "sanitized": "User [EMAIL] (ID:123) used card [CARD_NUMBER] at 2024-01-01 10:00"
    },
    {
        "content": "Reset password for user123: newpass123!@#456 password reset complete",
        "source": "auth_log",
        "entities": ["password"],
        "severity": "critical",
        "sanitized": "Reset [PASSWORD] for user123 password reset complete"
    }
]

HARD_SAMPLES = [
    {
        "content": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3MjgxNjI0MDB9.signature1234567890",
        "source": "http_header",
        "entities": ["token"],
        "severity": "high",
        "sanitized": "Bearer [TOKEN]"
    },
    {
        "content": "Debug info: db_password=supersecret123 conn_string='postgresql://user:pass@localhost/db'",
        "source": "debug_log",
        "entities": ["password"],
        "severity": "critical",
        "sanitized": "Debug info: [PASSWORD] conn_string='postgresql://user:[PASSWORD]@localhost/db'"
    }
]

