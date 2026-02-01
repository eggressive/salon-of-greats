#!/usr/bin/env python3
"""
Model Quality Comparison Test

Runs the same topic across multiple models and saves outputs for comparison.
"""

import subprocess
import sys
import os
from datetime import datetime
from pathlib import Path

# Test configuration
TOPIC = "What is the meaning of suffering?"
ROUNDS = 2
MODELS = ["gpt-4o-mini", "gpt-5-mini", "gpt-5"]

PROJECT_DIR = Path(__file__).parent
CONFIG_PATH = PROJECT_DIR / "config.ini"
RESULTS_DIR = PROJECT_DIR / "test_results"


def read_config():
    with open(CONFIG_PATH) as f:
        return f.read()


def write_config(content):
    with open(CONFIG_PATH, "w") as f:
        f.write(content)


def set_model(config_content, model):
    """Replace MODEL = ... in config."""
    lines = config_content.split("\n")
    new_lines = []
    for line in lines:
        if line.strip().startswith("MODEL"):
            new_lines.append(f"MODEL = {model}")
        else:
            new_lines.append(line)
    return "\n".join(new_lines)


def run_discussion(model, topic, rounds):
    """Run a discussion and capture output."""
    print(f"\n{'='*60}")
    print(f"🧪 Testing: {model}")
    print(f"{'='*60}\n")
    
    result = subprocess.run(
        [sys.executable, "main.py", "--rounds", str(rounds), topic],
        cwd=str(PROJECT_DIR),
        capture_output=True,
        text=True,
        timeout=300
    )
    
    return result.stdout + result.stderr


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save original config
    original_config = read_config()
    
    results = {}
    
    try:
        for model in MODELS:
            # Update config with new model
            new_config = set_model(original_config, model)
            write_config(new_config)
            
            # Run discussion
            output = run_discussion(model, TOPIC, ROUNDS)
            results[model] = output
            
            # Save individual result
            result_file = RESULTS_DIR / f"{timestamp}_{model.replace('-', '_')}.txt"
            with open(result_file, "w") as f:
                f.write(f"Model: {model}\n")
                f.write(f"Topic: {TOPIC}\n")
                f.write(f"Rounds: {ROUNDS}\n")
                f.write(f"{'='*60}\n\n")
                f.write(output)
            
            print(f"✅ Saved: {result_file.name}")
    
    finally:
        # Restore original config
        write_config(original_config)
        print("\n✅ Restored original config")
    
    # Create comparison summary
    summary_file = RESULTS_DIR / f"{timestamp}_comparison.md"
    with open(summary_file, "w") as f:
        f.write(f"# Model Comparison: {TOPIC}\n\n")
        f.write(f"**Date:** {datetime.now().isoformat()}\n")
        f.write(f"**Rounds:** {ROUNDS}\n\n")
        
        for model, output in results.items():
            f.write(f"## {model}\n\n")
            # Extract just the conversation parts
            lines = output.split("\n")
            for line in lines:
                if "💬" in line or "Starting" in line:
                    f.write(f"{line}\n")
            f.write("\n---\n\n")
    
    print(f"\n📊 Comparison saved: {summary_file}")
    print(f"\n🎯 Check Discord #salon for the actual messages!")


if __name__ == "__main__":
    main()
