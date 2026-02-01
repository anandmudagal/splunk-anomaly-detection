"""Module to fetch logs from Splunk."""

import json
import splunklib.client as client
from config import SPLUNK_URL, SPLUNK_USERNAME, SPLUNK_PASSWORD, SPLUNK_QUERY

def fetch_logs():
    """
    Fetch logs from Splunk using Splunk SDK.
    
    Returns:
        dict: Parsed logs, or None if error occurs
    """
    try:
        # Connect to Splunk
        splunk_client = client.connect(
            host=SPLUNK_URL.replace('https://', '').replace('http://', '').split(':')[0],
            port=8089,
            username=SPLUNK_USERNAME,
            password=SPLUNK_PASSWORD,
            scheme='https'
        )
        
        # Execute search
        print(f"Executing query: {SPLUNK_QUERY}")
        response = splunk_client.jobs.export(
            SPLUNK_QUERY,
            output_mode='json',
            count=0
        )
        
        # Read response and parse as JSON lines
        response_text = response.read().decode('utf-8')
        lines = response_text.strip().split('\n')
        
        # First line contains metadata, rest contain results
        results = []
        for line in lines[1:]:  # Skip first line (metadata)
            if line.strip():
                try:
                    result = json.loads(line)
                    results.append(result)
                except json.JSONDecodeError:
                    continue
        
        print(f"✓ Successfully fetched {len(results)} logs from Splunk")
        return {'results': results}
        
    except Exception as e:
        print(f"✗ Error fetching logs from Splunk: {e}")
        import traceback
        traceback.print_exc()
        return None

def parse_logs(logs_response):
    """
    Parse Splunk logs response into structured format.
    
    Args:
        logs_response (dict): Raw response from Splunk
        
    Returns:
        list: List of log entries
    """
    if not logs_response:
        return []
    
    results = logs_response.get('results', [])
    return results

if __name__ == "__main__":
    logs = fetch_logs()
    if logs:
        parsed = parse_logs(logs)
        print(f"Parsed {len(parsed)} log entries")
        if parsed:
            print(json.dumps(parsed[:1], indent=2))