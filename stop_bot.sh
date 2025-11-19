#!/bin/bash

echo "🛑 Stopping Data Engineering Bot..."

# Find and kill the bot process
BOT_PID=$(pgrep -f "python main.py")

if [ -z "$BOT_PID" ]; then
    echo "✅ Bot is not running."
    exit 0
fi

echo "📋 Found bot process: $BOT_PID"
kill $BOT_PID

# Wait a moment for graceful shutdown
sleep 2

# Check if it's still running
if pgrep -f "python main.py" > /dev/null; then
    echo "⚠️  Bot didn't stop gracefully, force killing..."
    pkill -9 -f "python main.py"
    sleep 1
fi

# Final check
if pgrep -f "python main.py" > /dev/null; then
    echo "❌ Failed to stop bot"
    exit 1
else
    echo "✅ Bot stopped successfully!"
    echo "💰 No more API costs (OpenAI calls stopped)"
    echo "🚀 Restart with: ./start_bot.sh"
fi