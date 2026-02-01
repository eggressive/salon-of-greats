#!/usr/bin/env python3
"""
Salon of Greats - Discord Listener

Watches #salon for "discuss: [topic]" messages and triggers the simulation.
Runs as a background service.

Usage:
    python listener.py
"""

import discord
import subprocess
import re
import os
import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/tmp/salon-listener.log')
    ]
)
logger = logging.getLogger(__name__)

# Configuration
BOT_TOKEN = os.environ.get('DISCORD_BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError("DISCORD_BOT_TOKEN environment variable is required")
SALON_CHANNEL_ID = 1467317452487524640
PROJECT_DIR = Path(__file__).parent.absolute()

# Discord client setup
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


@client.event
async def on_ready():
    logger.info(f'Salon listener connected as {client.user}')
    logger.info(f'Watching channel ID: {SALON_CHANNEL_ID}')


@client.event
async def on_message(message):
    # Only watch #salon
    if message.channel.id != SALON_CHANNEL_ID:
        return
    
    # Ignore bot messages
    if message.author.bot:
        return
    
    content_lower = message.content.lower().strip()
    
    # Help command
    if content_lower in ['!help', '!salon', '?', 'help']:
        await message.reply(
            "**🏛️ Salon of Greats - Usage**\n"
            "`discuss: [topic]` - Start a 3-round discussion\n"
            "`discuss: [topic] (N rounds)` - Custom rounds (e.g. 5 rounds)\n\n"
            "**Examples:**\n"
            "• `discuss: Is love eternal?`\n"
            "• `discuss: What is justice? (6 rounds)`"
        )
        return
    
    # Detect common typos
    TYPO_PATTERNS = ['discus:', 'dicuss:', 'disucss:', 'discuess:', 'dicsuss:', 'disscuss:', 'discss:']
    for typo in TYPO_PATTERNS:
        if content_lower.startswith(typo):
            await message.add_reaction('❓')
            await message.reply(f"Did you mean `discuss:`? Type `!help` for usage.")
            return
    
    # Handle empty topic
    if re.match(r'discuss:\s*$', content_lower):
        await message.add_reaction('❓')
        await message.reply("Please provide a topic: `discuss: [your question]`")
        return
    
    # Check for "discuss:" pattern
    # Supports: "discuss: topic" or "discuss: topic (N rounds)"
    match = re.match(
        r'discuss:\s*(.+?)(?:\s*\((\d+)\s*rounds?\))?\s*$', 
        message.content, 
        re.IGNORECASE
    )
    
    if not match:
        return
    
    topic = match.group(1).strip()
    rounds = match.group(2) or "3"
    
    logger.info(f'Triggered by {message.author}: "{topic}" ({rounds} rounds)')
    
    # Send acknowledgment
    await message.add_reaction('🏛️')
    
    # Run the simulation in background
    try:
        env = os.environ.copy()
        cmd = [
            sys.executable, 
            str(PROJECT_DIR / 'main.py'),
            '--rounds', rounds,
            topic
        ]
        
        subprocess.Popen(
            cmd,
            cwd=str(PROJECT_DIR),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        logger.info(f'Simulation started for: {topic}')
        
    except Exception as e:
        logger.error(f'Failed to start simulation: {e}')
        await message.add_reaction('❌')


if __name__ == '__main__':
    logger.info('Starting Salon listener...')
    client.run(BOT_TOKEN)
