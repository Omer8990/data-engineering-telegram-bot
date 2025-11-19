#!/bin/bash

echo "📊 Data Engineering Bot Status Check"
echo "=================================="

# Check if bot is running
BOT_PID=$(pgrep -f "python main.py")

if [ -z "$BOT_PID" ]; then
    echo "🔴 Status: STOPPED"
    echo "💰 Cost: $0/month (no API calls)"
    echo "🚀 Start with: ./start_bot.sh"
else
    echo "🟢 Status: RUNNING"
    echo "📋 Process ID: $BOT_PID"
    echo "💰 Cost: ~$3.24/month (OpenAI API)"
    echo "📱 Sending 2-6 lessons per day"
    echo "🛑 Stop with: ./stop_bot.sh"
    
    # Show recent logs if available
    if [ -f bot.log ]; then
        echo ""
        echo "📄 Recent activity:"
        echo "-------------------"
        tail -5 bot.log | sed 's/^/   /'
    fi
fi

echo ""
echo "📁 Available commands:"
echo "   ./start_bot.sh  - Start the bot locally"
echo "   ./stop_bot.sh   - Stop the bot" 
echo "   ./status_bot.sh - Check bot status"
echo "   tail -f bot.log - Watch live logs"