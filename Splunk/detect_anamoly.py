"""Module for anomaly detection using Ollama and Mistral."""

import json
import requests
from typing import List, Dict, Tuple
from config import OLLAMA_HOST, OLLAMA_MODEL, ANOMALY_THRESHOLD

class AnomalyDetector:
    """Anomaly detection using Ollama with Mistral model."""
    
    def __init__(self, model: str = OLLAMA_MODEL, host: str = OLLAMA_HOST):
        """
        Initialize the anomaly detector.
        
        Args:
            model: Ollama model to use (default: mistral)
            host: Ollama host URL (default: localhost:11434)
        """
        self.model = model
        self.host = host
        self.endpoint = f"{host}/api/generate"
        self._check_model_availability()
    
    def _check_model_availability(self):
        """Check if the specified model is available in Ollama."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            response.raise_for_status()
            models = response.json().get('models', [])
            model_names = [m.get('name', '') for m in models]
            
            if any(self.model in name for name in model_names):
                print(f"✓ Model '{self.model}' is available")
            else:
                print(f"⚠ Model '{self.model}' not found. Available models: {model_names}")
                print(f"  Run: ollama pull {self.model}")
        except Exception as e:
            print(f"⚠ Could not verify model availability: {e}")
    
    def analyze_log(self, log_entry: Dict) -> Tuple[bool, float, str]:
        """
        Analyze a single log entry for anomalies using LLM.
        
        Args:
            log_entry: Log entry dictionary
            
        Returns:
            Tuple of (is_anomaly, confidence, explanation)
        """
        # Extract key fields
        event = log_entry.get('_raw', str(log_entry))
        
        prompt = f"""Is this log an error or security issue? Answer with JSON only.
Log: {event[:300]}

{{"is_anomaly": true/false, "confidence": 0.0-1.0, "reason": "brief"}}"""
        
        try:
            response = requests.post(
                self.endpoint,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.3
                },
                timeout=30  # Faster timeout for quick model
            )
            response.raise_for_status()
            
            result = response.json()
            response_text = result.get('response', '').strip()

            if not response_text:
                print("⚠ Empty LLM response")
                return (False, 0.0, "Empty LLM response")
            
            # Parse JSON response
            analysis = json.loads(response_text)
            
            def _to_float(value, default=0.0):
                try:
                    return float(value)
                except (TypeError, ValueError):
                    return default

            return (
                analysis.get('is_anomaly', False),
                _to_float(analysis.get('confidence', 0.0)),
                analysis.get('reason', 'No explanation provided')
            )
            
        except json.JSONDecodeError as e:
            print(f"⚠ Failed to parse LLM response: {e}")
            return (False, 0.0, "Error parsing LLM response")
        except requests.RequestException as e:
            print(f"✗ Error connecting to Ollama: {e}")
            return (False, 0.0, f"Ollama connection error: {str(e)}")
        except Exception as e:
            print(f"✗ Unexpected error in log analysis: {e}")
            return (False, 0.0, f"Analysis error: {str(e)}")
    
    def batch_analyze(self, log_entries: List[Dict]) -> List[Dict]:
        """
        Analyze multiple log entries and return anomalies.
        
        Args:
            log_entries: List of log entry dictionaries
            
        Returns:
            List of detected anomalies with analysis
        """
        anomalies = []
        
        for i, log_entry in enumerate(log_entries):
            print(f"Analyzing log {i+1}/{len(log_entries)}...", end='\r')
            
            is_anomaly, confidence, reason = self.analyze_log(log_entry)
            
            # Only return high-confidence anomalies
            if is_anomaly and confidence >= ANOMALY_THRESHOLD:
                anomalies.append({
                    'log': log_entry,
                    'is_anomaly': is_anomaly,
                    'confidence': confidence,
                    'reason': reason
                })
        
        print(f"\n✓ Analysis complete. Found {len(anomalies)} anomalies")
        return anomalies

if __name__ == "__main__":
    # Test example
    detector = AnomalyDetector()
    
    test_log = {
        "timestamp": "2026-01-31T10:30:00",
        "level": "ERROR",
        "message": "Failed authentication attempt from 192.168.1.100",
        "user": "unknown",
        "ip": "192.168.1.100"
    }
    
    is_anomaly, confidence, reason = detector.analyze_log(test_log)
    print(f"\nTest Analysis:")
    print(f"Is Anomaly: {is_anomaly}")
    print(f"Confidence: {confidence:.2%}")
    print(f"Reason: {reason}")
