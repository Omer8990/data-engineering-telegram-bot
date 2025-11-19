#!/bin/bash

echo "🤖 Starting Data Engineering Bot locally..."

# Check if bot is already running
if pgrep -f "python main.py" > /dev/null; then
    echo "⚠️  Bot is already running!"
    echo "Use ./stop_bot.sh to stop it first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Please create .env with your API keys first."
    exit 1
fi

# Check if requirements are installed
if ! python -c "import telegram, openai" 2>/dev/null; then
    echo "📦 Installing requirements..."
    pip install -r requirements.txt
fi

echo "🚀 Starting bot in background..."
nohup python main.py > bot.log 2>&1 &
BOT_PID=$!

# Wait a moment to see if it starts successfully
sleep 2

if pgrep -f "python main.py" > /dev/null; then
    echo "✅ Bot started successfully!"
    echo "📋 Process ID: $(pgrep -f 'python main.py')"
    echo "📄 Logs: tail -f bot.log"
    echo "🛑 Stop with: ./stop_bot.sh"
    echo ""
    echo "💰 Running cost: ~$3.24/month (OpenAI API only)"
    echo "📱 You'll receive 2-6 lessons per day"
else
    echo "❌ Failed to start bot. Check bot.log for errors:"
    cat bot.log
    exit 1
fi