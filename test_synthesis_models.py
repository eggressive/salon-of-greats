#!/usr/bin/env python3
"""
Test different GPT-5 family models for synthesis quality.
Runs a salon discussion and compares synthesis outputs.
"""

import os
import sys
import configparser
import time
from openai import OpenAI

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from personas import create_marcus, create_davinci, create_socrates
from tinytroupe.agent import TinyPerson


def setup():
    """Load config and create OpenAI client."""
    config = configparser.ConfigParser()
    config.read("config.ini")
    api_key = config.get("OpenAI", "OPENAI_API_KEY")
    os.environ["OPENAI_API_KEY"] = api_key
    return OpenAI(api_key=api_key)


def run_discussion(topic: str, rounds: int = 3) -> str:
    """Run a salon discussion and return transcript."""
    print(f"\n🏛️  Running discussion: {topic}")
    print(f"📊 Rounds: {rounds}")
    print("-" * 50)
    
    agents = [create_marcus(), create_davinci(), create_socrates()]
    
    # Prime agents
    for agent in agents:
        agent.listen(f"""
            You are in a salon with other great thinkers across time.
            A topic has been presented for discussion: "{topic}"
            Respond naturally, in character, referencing your background and beliefs.
            Keep responses conversational (2-4 sentences typically).
            Address other speakers by name when responding to them.
        """)
    
    transcript = f"Topic: {topic}\n\n"
    
    import random
    for round_num in range(1, rounds + 1):
        print(f"\n📢 Round {round_num}/{rounds}")
        random.shuffle(agents)
        
        for agent in agents:
            if round_num == 1:
                context = "Please share your initial thoughts on this topic."
            else:
                context = "Please respond to what has been said, or share your next thought."
            
            agent.listen(context)
            actions = agent.act(until_done=False, n=3, return_actions=True)
            
            # Extract TALK content
            response = None
            for action_wrapper in actions:
                if isinstance(action_wrapper, dict):
                    action = action_wrapper.get("action", action_wrapper)
                    if action.get("type") == "TALK":
                        response = action.get("content", "")
                        break
            
            if response:
                transcript += f"{agent.name}: {response}\n\n"
                print(f"💬 {agent.name}: {response[:60]}...")
    
    return transcript


def generate_synthesis(client: OpenAI, model: str, transcript: str) -> tuple[str, float]:
    """Generate synthesis with a specific model. Returns (synthesis, time_taken)."""
    prompt = f"""You are the narrator of a philosophical salon where great minds from history discuss ideas.

The following discussion just took place:

{transcript}

Write a brief synthesis (3-4 sentences) that:
1. Captures the key insight or theme that emerged
2. Notes where the thinkers agreed or built on each other's ideas
3. Highlights any beautiful metaphors or particularly profound points
4. Ends with a thought-provoking reflection

Write in an elegant, contemplative style. Do not use bullet points. Begin with "The salon reflects..."
"""
    
    start = time.time()
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_completion_tokens=300,
            temperature=0.7
        )
        elapsed = time.time() - start
        return response.choices[0].message.content.strip(), elapsed
    except Exception as e:
        return f"ERROR: {e}", time.time() - start


def main():
    topic = sys.argv[1] if len(sys.argv) > 1 else "Is love eternal?"
    rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    
    client = setup()
    
    # Run discussion
    transcript = run_discussion(topic, rounds)
    
    print("\n" + "=" * 60)
    print("📜 TRANSCRIPT")
    print("=" * 60)
    print(transcript)
    
    # Models to test
    models = [
        "gpt-5-nano",
        "gpt-5-mini", 
        "gpt-5",
        "gpt-5.2",
        "o3-mini",
    ]
    
    print("\n" + "=" * 60)
    print("🧪 SYNTHESIS COMPARISON")
    print("=" * 60)
    
    results = {}
    for model in models:
        print(f"\n⏳ Testing {model}...")
        synthesis, elapsed = generate_synthesis(client, model, transcript)
        results[model] = {"synthesis": synthesis, "time": elapsed}
        print(f"✅ {model} ({elapsed:.2f}s)")
    
    # Display results
    print("\n" + "=" * 60)
    print("📊 RESULTS")
    print("=" * 60)
    
    for model, data in results.items():
        print(f"\n{'─' * 50}")
        print(f"🤖 {model} ({data['time']:.2f}s)")
        print(f"{'─' * 50}")
        print(data['synthesis'])
    
    print("\n✅ Test complete!")


if __name__ == "__main__":
    main()
