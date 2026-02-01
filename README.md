# Splunk Anomaly Detection System

An intelligent system for detecting anomalies in Splunk logs using Ollama (Mistral LLM) with Slack notifications on your local PC.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  Splunk         │────▶│  Anomaly         │────▶│  Slack           │
│  Logs           │     │  Detector        │     │  Notifications   │
│  (fetch_logs)   │     │  (detect_anamoly)│     │  (slack_alert)   │
└─────────────────┘     └──────────────────┘     └──────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │  Ollama/Mistral  │
                        │  (Local LLM)     │
                        └──────────────────┘
```

## Features

- ✅ Fetch logs from Splunk using REST API
- ✅ Analyze logs with Ollama + Mistral for intelligent anomaly detection
- ✅ Send formatted alerts to Slack
- ✅ Configurable thresholds and models
- ✅ Batch processing support
- ✅ Easy testing and debugging

## Prerequisites

1. **Python 3.8+**
2. **Splunk Instance** (local or remote)
3. **Ollama** with Mistral model installed
4. **Slack Bot Token**

## Setup Instructions

### 1. Install Ollama

- Download from [ollama.ai](https://ollama.ai)
- Run: `ollama pull mistral`
- Start Ollama service (should run on `http://localhost:11434`)

### 2. Create Virtual Environment

```bash
cd c:\AIOPS
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r Splunk/requirement.txt
```

### 4. Configure Environment

Copy and edit the configuration file:

```bash
copy .env.example .env
```

Edit `.env` with your settings:

```
# Splunk settings
SPLUNK_URL=https://your-splunk-url:8089
SPLUNK_USERNAME=admin
SPLUNK_PASSWORD=your-password

# Slack settings
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_CHANNEL=#security-alerts

# Ollama (usually works with defaults)
OLLAMA_MODEL=mistral
OLLAMA_HOST=http://localhost:11434
```

### 5. Get Slack Bot Token

1. Go to [Slack API Apps](https://api.slack.com/apps)
2. Create New App
3. Enable Bot Scopes: `chat:write`
4. Install to workspace
5. Copy Bot Token

## Usage

### Run Full Pipeline

```bash
python Splunk/main.py
```

### Test Slack Connection

```bash
python Splunk/main.py --test-slack
```

### Test Ollama Connection

```bash
python Splunk/main.py --test-ollama
```

### Dry Run (no Slack alerts)

```bash
python Splunk/main.py --dry-run
```

### Individual Components

**Fetch logs only:**
```bash
python Splunk/fetch_logs.py
```

**Test anomaly detection:**
```bash
python Splunk/detect_anamoly.py
```

**Test Slack integration:**
```bash
python Splunk/slack_alert.py
```

## File Structure

```
Splunk/
├── main.py                 # Main orchestration script
├── fetch_logs.py           # Splunk log fetching
├── detect_anamoly.py       # LLM-based anomaly detection
├── slack_alert.py          # Slack notifications
├── config.py               # Configuration management
├── requirement.txt         # Python dependencies
└── llm_analysis/           # (Reserved for analysis outputs)

.env                        # Your local configuration (not in git)
.env.example                # Example configuration
README.md                   # This file
```

## Configuration Details

### Anomaly Detection Settings

- `ANOMALY_THRESHOLD`: Confidence level (0.0-1.0) to flag anomalies (default: 0.7)
- `LOG_BATCH_SIZE`: Number of logs to process per batch
- `OLLAMA_MODEL`: Model to use (default: mistral)

### Splunk Query

Edit `SPLUNK_QUERY` in config or `.env` to customize what logs to analyze:

```
search index=app_logs error OR exception | head 200
```

## Troubleshooting

### "Ollama connection error"
- Ensure Ollama is running: `ollama serve`
- Check `OLLAMA_HOST` setting

### "Slack API error: invalid_auth"
- Verify your `SLACK_BOT_TOKEN` is correct
- Check bot has `chat:write` scope

### "Error fetching logs from Splunk"
- Verify Splunk URL and credentials
- Check network connectivity
- Ensure `verify=False` is appropriate for your setup (use proper certs in production)

### Empty results
- Adjust `SPLUNK_QUERY` to match your log format
- Check index name and retention

## Performance Tips

1. **Batch Processing**: Adjust `LOG_BATCH_SIZE` based on Ollama performance
2. **Model Selection**: Mistral is fast; for slower systems use `neural-chat`
3. **Caching**: Implement caching for duplicate logs
4. **Scheduling**: Use Windows Task Scheduler for regular runs

## Example Scheduled Task

Create `run_anomaly_detection.bat`:

```batch
@echo off
cd C:\AIOPS
call venv\Scripts\Activate.ps1
python Splunk/main.py
```

Then use Windows Task Scheduler to run this daily/hourly.

## Security Considerations

⚠️ **For Production:**
- Use proper SSL certificates (set `verify=True`)
- Store secrets in a secure vault (not in `.env`)
- Restrict Slack channel permissions
- Log all anomaly detections for audit
- Validate log sources and prevent injection

## Development

### Run Tests

```bash
python -m pytest tests/
```

### Add Custom Anomaly Rules

Edit the `analyze_log()` method in `detect_anamoly.py` to add domain-specific rules.

### Extend to Other Log Sources

The architecture supports adding other log sources (AWS CloudWatch, Azure Monitor, etc.). Create new fetchers following the `fetch_logs.py` pattern.

## License

This project is provided as-is for local use.

## Support

For issues or improvements:
1. Check configuration is correct
2. Run with `--dry-run` to debug
3. Check individual component logs
4. Verify Ollama model is properly installed
