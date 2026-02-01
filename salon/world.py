"""Salon of Greats - TinyTroupe world simulation."""

import random
import os
import configparser
from typing import List, Optional
from openai import OpenAI
from tinytroupe.agent import TinyPerson
from tinytroupe.environment import TinyWorld

from personas import create_marcus, create_davinci, create_socrates
from bridge import DiscordBridge


class SalonWorld:
    """
    A salon where great minds discuss topics across time.
    
    Uses TinyTroupe for agent simulation and Discord webhooks for output.
    """
    
    def __init__(self, discord_bridge: DiscordBridge, config_path: str = "config.ini"):
        """
        Initialize the Salon.
        
        Args:
            discord_bridge: Configured Discord webhook bridge
            config_path: Path to config file
        """
        self.bridge = discord_bridge
        self.config_path = config_path
        
        # Load config for OpenAI client
        config = configparser.ConfigParser()
        config.read(config_path)
        self.api_key = config.get("OpenAI", "OPENAI_API_KEY")
        self.model = config.get("Simulation", "MODEL", fallback="gpt-5-mini")
        
        # Create OpenAI client for synthesis
        self.openai_client = OpenAI(api_key=self.api_key)
        
        # Create the agents
        self.marcus = create_marcus()
        self.leonardo = create_davinci()
        self.socrates = create_socrates()
        
        self.agents = [self.marcus, self.leonardo, self.socrates]
        
        # Create the TinyTroupe world
        self.world = TinyWorld(
            name="Salon of Greats",
            agents=self.agents
        )
        
        # Conversation history for context
        self.conversation_history: List[dict] = []
        self.topic: str = ""
    
    def introduce_topic(self, topic: str) -> None:
        """
        Introduce a topic to the salon.
        
        Args:
            topic: The topic or question to discuss
        """
        self.topic = topic
        
        self.bridge.send_system_message(
            f"**A new topic has been presented to the salon:**\n\n*\"{topic}\"*\n\n"
            "The great minds gather to discuss..."
        )
        
        # Prime each agent with the topic
        for agent in self.agents:
            agent.listen(f"""
                You are in a salon with other great thinkers across time.
                A topic has been presented for discussion: "{topic}"
                
                You will engage in a thoughtful conversation about this topic.
                Respond naturally, in character, referencing your background and beliefs.
                Keep responses conversational (2-4 sentences typically).
                You may agree, disagree, ask questions, or build on others' ideas.
                Address other speakers by name when responding to them.
            """)
        
        self.conversation_history = [{"role": "system", "topic": topic}]
    
    def _extract_talk_content(self, actions: list) -> Optional[str]:
        """Extract the TALK action content from a list of actions."""
        for action_wrapper in actions:
            if isinstance(action_wrapper, dict):
                action = action_wrapper.get("action", action_wrapper)
                if action.get("type") == "TALK":
                    return action.get("content", "")
        return None
    
    def _get_agent_response(self, agent: TinyPerson, context: str) -> Optional[str]:
        """Get a response from an agent given the conversation context."""
        # Build context from recent history
        history_context = ""
        for entry in self.conversation_history[-6:]:  # Last 6 exchanges
            if entry.get("role") == "agent":
                history_context += f"\n{entry['name']}: {entry['content']}"
        
        prompt = context
        if history_context:
            prompt = f"The conversation so far:{history_context}\n\n{context}\n\nRespond with ONE statement only, then stop."
        else:
            prompt = f"{context}\n\nRespond with ONE statement only, then stop."
            
        agent.listen(prompt)
        
        # Get up to 3 actions (THINK + TALK + maybe one more) to avoid infinite loops
        actions = agent.act(until_done=False, n=3, return_actions=True)
        
        # Extract the TALK content
        return self._extract_talk_content(actions)
    
    def run_round(self, round_num: int) -> None:
        """
        Run one round of discussion.
        
        Each agent gets a chance to speak, in randomized order.
        """
        # Randomize speaking order each round for variety
        speakers = self.agents.copy()
        random.shuffle(speakers)
        
        for agent in speakers:
            # Determine context/prompt for this turn
            if round_num == 1 and agent == speakers[0]:
                context = "Please share your initial thoughts on this topic."
            else:
                context = "Please respond to what has been said, or share your next thought."
            
            try:
                response = self._get_agent_response(agent, context)
                
                if response:
                    # Send to Discord
                    self.bridge.send_message(agent.name, response)
                    
                    # Record in history
                    self.conversation_history.append({
                        "role": "agent",
                        "name": agent.name,
                        "content": response
                    })
                    
                    print(f"💬 {agent.name}: {response[:80]}...")
                else:
                    print(f"⚠️  {agent.name} had no TALK action")
                
            except Exception as e:
                print(f"❌ Error getting response from {agent.name}: {e}")
    
    def generate_synthesis(self) -> str:
        """
        Generate a synthesis/conclusion of the discussion.
        
        Uses the LLM to summarize key insights from all participants.
        """
        # Build the full conversation transcript
        transcript = f"Topic: {self.topic}\n\n"
        for entry in self.conversation_history:
            if entry.get("role") == "agent":
                transcript += f"{entry['name']}: {entry['content']}\n\n"
        
        # Generate synthesis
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
        
        try:
            # Use gpt-5.2 for synthesis (best quality for summarization)
            response = self.openai_client.chat.completions.create(
                model="gpt-5.2",
                messages=[{"role": "user", "content": prompt}],
                max_completion_tokens=300,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"❌ Error generating synthesis: {e}")
            return "The salon falls into contemplative silence, each mind reflecting on what was shared..."
    
    def run_discussion(self, topic: str, rounds: int = 5) -> None:
        """
        Run a full discussion on a topic.
        
        Args:
            topic: The topic to discuss
            rounds: Number of discussion rounds
        """
        print(f"\n🏛️  Starting discussion: {topic}")
        print(f"📊 Rounds: {rounds}")
        print("-" * 50)
        
        self.introduce_topic(topic)
        
        for round_num in range(1, rounds + 1):
            print(f"\n📢 Round {round_num}/{rounds}")
            self.run_round(round_num)
        
        # Generate and post synthesis
        print("\n📜 Generating synthesis...")
        synthesis = self.generate_synthesis()
        
        self.bridge.send_system_message(
            f"**📜 The Salon Reflects...**\n\n*{synthesis}*"
        )
        
        print(f"📜 Synthesis: {synthesis[:100]}...")
        print("\n✅ Discussion complete!")
