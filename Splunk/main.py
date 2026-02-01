"""Main orchestration script for Splunk anomaly detection system."""

import sys
import argparse
from datetime import datetime
from fetch_logs import fetch_logs, parse_logs
from detect_anamoly import AnomalyDetector
from slack_alert import SlackNotifier

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Splunk Log Anomaly Detection with Ollama and Slack Alerts'
    )
    parser.add_argument(
        '--test-slack',
        action='store_true',
        help='Test Slack connection only'
    )
    parser.add_argument(
        '--test-ollama',
        action='store_true',
        help='Test Ollama connection only'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Fetch and analyze logs but do not send Slack alerts'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Splunk Anomaly Detection System")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Test Slack connection if requested
    if args.test_slack:
        notifier = SlackNotifier()
        notifier.test_connection()
        return 0
    
    # Test Ollama connection if requested
    if args.test_ollama:
        detector = AnomalyDetector()
        print("✓ Ollama initialized successfully")
        return 0
    
    # Normal execution: Fetch logs
    print("\n[1/3] Fetching logs from Splunk...")
    logs_response = fetch_logs()
    if not logs_response:
        print("✗ Failed to fetch logs. Exiting.")
        return 1
    
    logs = parse_logs(logs_response)
    if not logs:
        print("ℹ No logs found to analyze.")
        return 0
    
    # Analyze logs for anomalies
    print("\n[2/3] Analyzing logs for anomalies...")
    detector = AnomalyDetector()
    anomalies = detector.batch_analyze(logs)
    
    if not anomalies:
        print("✓ No anomalies detected. System is healthy.")
        return 0
    
    # Send alerts
    print(f"\n[3/3] Sending alerts for {len(anomalies)} anomalies...")
    
    if args.dry_run:
        print("(Dry-run mode: Skipping Slack notifications)")
        for i, anomaly in enumerate(anomalies, 1):
            print(f"\nAnomaly {i}:")
            print(f"  Confidence: {anomaly['confidence']:.1%}")
            print(f"  Reason: {anomaly['reason']}")
    else:
        notifier = SlackNotifier()
        sent = notifier.send_batch_alert(anomalies)
        print(f"✓ {sent} messages sent to Slack")
    
    print("\n" + "=" * 60)
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
