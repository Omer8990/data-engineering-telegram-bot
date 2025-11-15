#!/bin/bash

echo "🚀 Deploying Data Engineer Bot to AWS..."

# Check if serverless is installed
if ! command -v serverless &> /dev/null; then
    echo "📦 Installing Serverless Framework..."
    npm install -g serverless
    npm install -g serverless-python-requirements
fi

# Create deployment package
echo "📦 Creating deployment package..."
cp requirements_aws.txt requirements.txt

# Ensure environment variables are set
if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ -z "$OPENAI_API_KEY" ] || [ -z "$CHAT_ID" ]; then
    echo "❌ Missing environment variables. Make sure .env is loaded:"
    echo "   export TELEGRAM_BOT_TOKEN=your_token"
    echo "   export OPENAI_API_KEY=your_key"
    echo "   export CHAT_ID=your_chat_id"
    echo ""
    echo "Loading from .env file..."
    if [ -f .env ]; then
        export $(cat .env | grep -v '^#' | xargs)
        echo "✅ Environment variables loaded from .env"
    else
        echo "❌ .env file not found!"
        exit 1
    fi
fi

# Deploy to AWS
echo "🚀 Deploying to AWS..."
serverless deploy --verbose

echo ""
echo "✅ Deployment complete!"
echo ""
echo "💰 Estimated monthly cost: ~$2-3 USD"
echo "📱 Your bot is now running on AWS!"
echo ""
echo "🧪 To test immediately:"
echo "curl -X POST https://[your-api-gateway-url]/dev/send-lesson"
echo ""
echo "📊 Monitor your deployment:"
echo "- AWS Lambda Console: https://console.aws.amazon.com/lambda"
echo "- DynamoDB Console: https://console.aws.amazon.com/dynamodb"
echo "- CloudWatch Logs: https://console.aws.amazon.com/cloudwatch"