"""Configuration module for Splunk anomaly detection system."""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Splunk Configuration
SPLUNK_URL = os.getenv('SPLUNK_URL', 'https://localhost:8089')
SPLUNK_USERNAME = os.getenv('SPLUNK_USERNAME', 'admin')
SPLUNK_PASSWORD = os.getenv('SPLUNK_PASSWORD', 'password')
SPLUNK_INDEX = os.getenv('SPLUNK_INDEX', 'app_logs')
SPLUNK_QUERY = os.getenv('SPLUNK_QUERY', 'search index=app_logs error OR exception | head 200')

# Ollama Configuration
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'mistral')
OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')

# Slack Configuration
SLACK_TOKEN = os.getenv('SLACK_BOT_TOKEN', '')
SLACK_CHANNEL = os.getenv('SLACK_CHANNEL', '#alerts')

# Anomaly Detection Configuration
ANOMALY_THRESHOLD = float(os.getenv('ANOMALY_THRESHOLD', '0.7'))  # 0-1 confidence threshold
LOG_BATCH_SIZE = int(os.getenv('LOG_BATCH_SIZE', '10'))
