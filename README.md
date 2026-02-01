# 🏛️ Salon of Greats

A Discord bot that hosts philosophical discussions between historical figures using AI-powered personas.

## What is it?

Imagine Marcus Aurelius, Leonardo da Vinci, and Socrates sitting in a room discussing "Is love eternal?" — that's exactly what this project does. It uses [TinyTroupe](https://github.com/microsoft/TinyTroupe) for agent simulation and Discord webhooks to bring the conversation to life.

## Features

- **Historical Personas**: Marcus Aurelius, Leonardo da Vinci, Socrates (more coming)
- **Natural Discussion Flow**: Agents respond to each other, building on ideas
- **Discord Integration**: Discussions appear in real-time via webhooks
- **Configurable Rounds**: Choose discussion depth (default: 3 rounds)
- **AI Synthesis**: GPT-5.2 generates a thoughtful conclusion

## Usage

In your Discord channel:

```
discuss: Is free will an illusion?
discuss: What makes a life worth living? (6 rounds)
```

Commands:
- `!help` - Show usage
- `discuss: [topic]` - Start a discussion
- `discuss: [topic] (N rounds)` - Custom round count

## Setup

1. **Clone & install**
   ```bash
   git clone https://github.com/yourusername/salon-of-greats.git
   cd salon-of-greats
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure**
   ```bash
   cp config.ini.template config.ini
   # Edit config.ini with your API keys and webhooks
   ```

3. **Run**
   ```bash
   # One-off discussion
   python main.py "What is justice?"
   
   # Discord listener (background service)
   python listener.py
   ```

## Configuration

Copy `config.ini.template` to `config.ini` and fill in:
- OpenAI API key
- Discord webhook URLs (one per persona)
- Discord bot token (for listener)

## Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Discord   │───▶│  Listener   │───▶│  TinyTroupe │
│   Channel   │◀───│   (Bot)     │◀───│   Agents    │
└─────────────┘    └─────────────┘    └─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │   GPT-5.2   │
                   │  Synthesis  │
                   └─────────────┘
```

## License

MIT
