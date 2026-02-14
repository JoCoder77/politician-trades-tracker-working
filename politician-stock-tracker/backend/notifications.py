import requests
import os
from typing import List, Dict

DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")

def send_discord_alert(trades: List[Dict]):
    """
    Sends a formatted alert to Discord for a list of new trades/filings.
    """
    if not DISCORD_WEBHOOK_URL:
        print("DISCORD_WEBHOOK_URL not set. Skipping alert.")
        return

    if not trades:
        return

    # batching: Discord has character limits (2000 chars). 
    # specific limits for embeds exist too.
    # For now, we'll send one message with multiple embeds or a summary.

    embeds = []
    for trade in trades:
        # Determine color based on type (Purchase/Sale) if available, or just blue.
        color = 0x0099ff
        
        description = (
            f"**Politician:** {trade.get('politician_name', 'Unknown')}\n"
            f"**Filing:** {trade.get('filing_type', 'N/A')} ({trade.get('filing_date', 'N/A')})\n"
            f"**DocID:** [{trade.get('doc_id')}]({trade.get('doc_url', '#')})\n"
            f"**Asset:** {trade.get('asset_type', 'N/A')}\n"
            f"**Ticker:** {trade.get('ticker', 'N/A')}\n"
        )
        
        embed = {
            "title": "New Trade Filing Detected",
            "description": description,
            "color": color,
            "footer": {
                "text": "Politician Stock Tracker"
            }
        }
        embeds.append(embed)
        
        # Limit to 10 embeds per message (Discord limit)
        if len(embeds) >= 10:
            _send_batch(embeds)
            embeds = []
            
    if embeds:
        _send_batch(embeds)

def _send_batch(embeds):
    payload = {
        "content": "🚨 **New Financial Disclosures Found!**",
        "embeds": embeds
    }
    
    try:
        response = requests.post(DISCORD_WEBHOOK_URL, json=payload)
        response.raise_for_status()
        print("Discord alert sent successfully.")
    except Exception as e:
        print(f"Failed to send Discord alert: {e}")
