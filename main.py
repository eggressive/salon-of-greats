#!/usr/bin/env python3
"""
Salon of Greats - Main entry point.

A TinyTroupe simulation where historical figures discuss topics in Discord.

Usage:
    python main.py "What is the nature of wisdom?"
    python main.py --test  # Test webhooks only
    python main.py --rounds 3 "Is technology good for humanity?"
"""

import argparse
import configparser
import os
import sys


def load_config(config_path: str = "config.ini") -> configparser.ConfigParser:
    """Load configuration from INI file."""
    config = configparser.ConfigParser()
    
    if not os.path.exists(config_path):
        print(f"❌ Config file not found: {config_path}")
        print("   Copy config.ini.template to config.ini and add your API keys.")
        sys.exit(1)
    
    config.read(config_path)
    return config


def setup_openai(config: configparser.ConfigParser) -> None:
    """Set up OpenAI API key from config."""
    api_key = config.get("OpenAI", "OPENAI_API_KEY", fallback="")
    
    if not api_key or api_key == "sk-...":
        print("❌ OpenAI API key not configured in config.ini")
        sys.exit(1)
    
    os.environ["OPENAI_API_KEY"] = api_key
    
    # Optional: set model preference for TinyTroupe
    model = config.get("Simulation", "MODEL", fallback="gpt-4o-mini")
    os.environ["TINYTROUPE_MODEL"] = model


def get_webhooks(config: configparser.ConfigParser) -> dict:
    """Extract webhook URLs from config."""
    return {
        "Marcus Aurelius": config.get("Discord", "MARCUS_WEBHOOK"),
        "Leonardo da Vinci": config.get("Discord", "DAVINCI_WEBHOOK"),
        "Socrates": config.get("Discord", "SOCRATES_WEBHOOK"),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Salon of Greats - Historical figures discuss topics in Discord"
    )
    parser.add_argument(
        "topic",
        nargs="?",
        default="What makes a life worth living?",
        help="Topic or question for discussion"
    )
    parser.add_argument(
        "--rounds", "-r",
        type=int,
        default=None,
        help="Number of discussion rounds (overrides config)"
    )
    parser.add_argument(
        "--test", "-t",
        action="store_true",
        help="Test webhooks only, don't run simulation"
    )
    parser.add_argument(
        "--config", "-c",
        default="config.ini",
        help="Path to config file"
    )
    
    args = parser.parse_args()
    
    # Load config
    config = load_config(args.config)
    
    # Get webhooks
    webhooks = get_webhooks(config)
    
    # Import bridge (after config loaded)
    from bridge import DiscordBridge
    bridge = DiscordBridge(webhooks)
    
    # Test mode
    if args.test:
        print("🧪 Testing webhooks...")
        results = bridge.test_webhooks()
        for name, success in results.items():
            status = "✅" if success else "❌"
            print(f"   {status} {name}")
        return
    
    # Set up OpenAI
    setup_openai(config)
    
    # Import salon (after OpenAI configured)
    from salon import SalonWorld
    
    # Create salon and run discussion
    salon = SalonWorld(bridge)
    
    rounds = args.rounds or config.getint("Simulation", "ROUNDS", fallback=5)
    
    print("🏛️  Welcome to the Salon of Greats")
    print("=" * 50)
    
    salon.run_discussion(args.topic, rounds=rounds)


if __name__ == "__main__":
    main()
