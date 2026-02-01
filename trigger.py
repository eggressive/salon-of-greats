#!/usr/bin/env python3
"""
Quick trigger for salon discussions.
Usage: python trigger.py "topic" [rounds]
"""

import sys
import subprocess

def main():
    if len(sys.argv) < 2:
        print("Usage: python trigger.py 'topic' [rounds]")
        sys.exit(1)
    
    topic = sys.argv[1]
    rounds = sys.argv[2] if len(sys.argv) > 2 else "3"
    
    cmd = [
        sys.executable, "main.py",
        "--rounds", rounds,
        topic
    ]
    
    subprocess.run(cmd)

if __name__ == "__main__":
    main()
