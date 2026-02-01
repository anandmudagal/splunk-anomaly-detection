"""Module for sending Slack notifications."""

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from typing import List, Dict
from config import SLACK_TOKEN, SLACK_CHANNEL

class SlackNotifier:
    """Send anomaly alerts to Slack."""
    
    def __init__(self, token: str = SLACK_TOKEN, channel: str = SLACK_CHANNEL):
        """
        Initialize Slack notifier.
        
        Args:
            token: Slack bot token
            channel: Default channel to send messages
        """
        self.token = token
        self.channel = channel
        
        if not token:
            print("⚠ Warning: SLACK_BOT_TOKEN not configured. Slack alerts will be disabled.")
            self.client = None
        else:
            self.client = WebClient(token=token)
    
    def send_alert(self, anomaly: Dict, channel: str = None) -> bool:
        """
        Send a single anomaly alert to Slack.
        
        Args:
            anomaly: Anomaly data dictionary
            channel: Target channel (uses default if not provided)
            
        Returns:
            bool: True if sent successfully
        """
        if not self.client:
            print("✗ Slack client not configured")
            return False
        
        target_channel = channel or self.channel
        
        try:
            log = anomaly.get('log', {})
            confidence = anomaly.get('confidence', 0)
            reason = anomaly.get('reason', 'Unknown')
            
            # Create formatted message
            blocks = [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": "🚨 Anomaly Detected"
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Confidence:*\n{confidence:.1%}"
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Severity:*\n{anomaly.get('severity', 'Unknown')}"
                        }
                    ]
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Reason:*\n{reason}"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Log Details:*\n```{str(log)[:500]}```"
                    }
                }
            ]
            
            response = self.client.chat_postMessage(
                channel=target_channel,
                blocks=blocks
            )
            
            print(f"✓ Alert sent to {target_channel}")
            return True
            
        except SlackApiError as e:
            print(f"✗ Slack API error: {e.response['error']}")
            return False
        except Exception as e:
            print(f"✗ Error sending Slack alert: {e}")
            return False
    
    def send_batch_alert(self, anomalies: List[Dict], channel: str = None) -> int:
        """
        Send batch anomaly alerts to Slack.
        
        Args:
            anomalies: List of anomalies
            channel: Target channel (uses default if not provided)
            
        Returns:
            int: Number of alerts sent successfully
        """
        if not self.client:
            print("✗ Slack client not configured")
            return 0
        
        target_channel = channel or self.channel
        sent_count = 0
        
        # Send summary alert
        if anomalies:
            try:
                summary_blocks = [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": f"🔔 Anomaly Detection Report - {len(anomalies)} Issues Found"
                        }
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"Detected *{len(anomalies)}* anomalies in Splunk logs"
                        }
                    }
                ]
                
                self.client.chat_postMessage(
                    channel=target_channel,
                    blocks=summary_blocks
                )
                sent_count += 1
                print(f"✓ Summary alert sent to {target_channel}")
                
            except Exception as e:
                print(f"✗ Error sending summary alert: {e}")
        
        # Send individual alerts
        for anomaly in anomalies:
            if self.send_alert(anomaly, target_channel):
                sent_count += 1
        
        return sent_count
    
    def test_connection(self) -> bool:
        """Test Slack connection."""
        if not self.client:
            return False
        
        try:
            self.client.auth_test()
            print("✓ Slack connection successful")
            return True
        except SlackApiError as e:
            print(f"✗ Slack connection failed: {e.response['error']}")
            return False
        except Exception as e:
            print(f"✗ Error testing Slack connection: {e}")
            return False

if __name__ == "__main__":
    notifier = SlackNotifier()
    notifier.test_connection()
