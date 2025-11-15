# Data Engineering Telegram Bot Setup Guide

## Prerequisites
1. Python 3.8 or higher
2. Telegram account
3. OpenAI API account

## Setup Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create Telegram Bot
1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot` and follow instructions
3. Copy the bot token you receive

### 3. Get Your Chat ID
1. Start a chat with your new bot
2. Send any message
3. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. Find your chat ID in the response

### 4. Get OpenAI API Key
1. Visit [OpenAI Platform](https://platform.openai.com)
2. Create account and generate API key
3. Add credits to your account

### 5. Configure Environment
1. Copy `.env.example` to `.env`
2. Fill in your credentials:
```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
OPENAI_API_KEY=your_openai_api_key_here
CHAT_ID=your_telegram_chat_id_here
```

### 6. Run the Bot
```bash
python main.py
```

## Features
- 🤖 AI-generated data engineering lessons
- 📅 Smart scheduling based on optimal learning times
- 📊 Progress tracking and topic management
- 🎯 Personalized content based on learning history
- 💾 SQLite database for lesson storage

## Testing
The bot will automatically start sending lessons based on the intelligent scheduling algorithm. Check your Telegram for messages!