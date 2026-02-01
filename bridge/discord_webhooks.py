"""Discord webhook bridge for Salon of Greats."""

import requests
import time
from typing import Dict, Optional

# Avatar URLs - set these in Discord webhook settings for reliability
# Server Settings → Integrations → Webhooks → Edit → Upload avatar
AVATARS = {
    "Marcus Aurelius": None,
    "Leonardo da Vinci": None,
    "Socrates": None
}


class DiscordBridge:
    """Bridge between TinyTroupe agents and Discord webhooks."""
    
    def __init__(self, webhooks: Dict[str, str], rate_limit_delay: float = 1.0):
        """
        Initialize the Discord bridge.
        
        Args:
            webhooks: Dict mapping agent names to webhook URLs
            rate_limit_delay: Seconds to wait between messages (avoid rate limits)
        """
        self.webhooks = webhooks
        self.rate_limit_delay = rate_limit_delay
        self._last_send_time = 0
    
    def send_message(self, agent_name: str, content: str) -> bool:
        """
        Send a message to Discord via the agent's webhook.
        
        Args:
            agent_name: Name of the agent (must match webhook key)
            content: Message content to send
            
        Returns:
            True if successful, False otherwise
        """
        if agent_name not in self.webhooks:
            print(f"⚠️  No webhook configured for {agent_name}")
            return False
        
        # Rate limiting
        elapsed = time.time() - self._last_send_time
        if elapsed < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - elapsed)
        
        webhook_url = self.webhooks[agent_name]
        avatar_url = AVATARS.get(agent_name)
        
        payload = {
            "content": content,
            "username": agent_name,
        }
        if avatar_url:
            payload["avatar_url"] = avatar_url
        
        try:
            response = requests.post(webhook_url, json=payload)
            self._last_send_time = time.time()
            
            if response.status_code == 204:
                return True
            elif response.status_code == 429:
                # Rate limited - wait and retry
                retry_after = response.json().get("retry_after", 5)
                print(f"⏳ Rate limited, waiting {retry_after}s...")
                time.sleep(retry_after)
                return self.send_message(agent_name, content)
            else:
                print(f"❌ Discord error: {response.status_code} - {response.text}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Network error: {e}")
            return False
    
    def send_system_message(self, content: str, webhook_name: Optional[str] = None) -> bool:
        """
        Send a system/narrator message.
        
        Uses the first webhook with a different username if no specific webhook given.
        """
        # Use first available webhook for system messages
        if webhook_name and webhook_name in self.webhooks:
            webhook_url = self.webhooks[webhook_name]
        else:
            webhook_url = next(iter(self.webhooks.values()))
        
        payload = {
            "content": content,
            "username": "📜 The Salon",
            "avatar_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Smiley.svg/200px-Smiley.svg.png"
        }
        
        try:
            response = requests.post(webhook_url, json=payload)
            self._last_send_time = time.time()
            return response.status_code == 204
        except requests.RequestException:
            return False
    
    def test_webhooks(self) -> Dict[str, bool]:
        """Test all configured webhooks."""
        results = {}
        for name in self.webhooks:
            results[name] = self.send_message(name, f"*{name} enters the salon...*")
            time.sleep(0.5)
        return results
