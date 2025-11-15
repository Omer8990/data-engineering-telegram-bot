# 🤖 Data Engineering Telegram Bot

An AI-powered Telegram bot that sends bite-sized, engaging data engineering lessons at optimal times. Built with OpenAI GPT-4 and designed for ultra-low AWS costs (~$2-3/month).

## 🎯 Features

- **🧠 AI-Generated Lessons**: GPT-4 creates unique, practical data engineering content
- **📅 Smart Scheduling**: AI determines optimal lesson timing based on learning psychology  
- **🔄 Duplicate Prevention**: Advanced similarity detection prevents repetitive content
- **💾 Progress Tracking**: SQLite/DynamoDB stores lessons and learning history
- **☁️ AWS Deployment**: Serverless architecture optimized for minimal costs
- **🔧 Local Testing**: Full local development environment included

## 💰 Cost Breakdown

### AWS Infrastructure (~$2-3/month)
- **Lambda**: ~$0.20-0.50 (2-4 invocations/day)
- **DynamoDB**: ~$1.25 (pay-per-request pricing)
- **CloudWatch**: ~$0.50 (logs and events)

### OpenAI API (~$2.60/month)
- **GPT-4**: ~$2.50/month (lesson generation)
- **GPT-3.5-turbo**: ~$0.10/month (scheduling)

**Total: ~$4.60-5.60/month**

## 🚀 Quick Start

### Local Development

1. **Clone and Install**
```bash
git clone https://github.com/yourusername/data-engineering-bot
cd data-engineering-bot
pip install -r requirements.txt
```

2. **Setup Environment**
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. **Test Locally**
```bash
python test_bot.py          # Run full test suite
python send_now.py          # Send immediate lesson
python main.py              # Start scheduling bot
```

### AWS Deployment

1. **Configure AWS CLI**
```bash
aws configure  # Enter your AWS credentials
```

2. **Deploy**
```bash
./deploy.sh
```

3. **Destroy (when done)**
```bash
./destroy.sh  # Complete cleanup, stops all billing
```

## 📁 Project Structure

```
├── main.py                 # Local bot entry point
├── data_engineer_bot.py    # Core bot logic
├── lesson_manager.py       # Local lesson storage (SQLite)
├── scheduler.py           # Local scheduling system
├── aws_lambda_handler.py  # AWS Lambda entry point
├── aws_lesson_manager.py  # AWS lesson storage (DynamoDB)
├── aws_scheduler.py       # AWS scheduling (CloudWatch Events)
├── test_bot.py           # Testing utilities
├── send_now.py           # Immediate lesson sender
├── deploy.sh             # AWS deployment script
├── destroy.sh            # AWS cleanup script
├── serverless.yml        # AWS infrastructure config
└── requirements.txt      # Python dependencies
```

## ⚙️ Configuration

### Required Environment Variables

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
OPENAI_API_KEY=your_openai_api_key_here  
CHAT_ID=your_telegram_chat_id_here
```

### Getting Your Credentials

1. **Telegram Bot Token**
   - Message [@BotFather](https://t.me/botfather)
   - Send `/newbot` and follow instructions
   - Copy the token

2. **Chat ID**
   - Start chat with your bot
   - Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
   - Find your chat ID in response

3. **OpenAI API Key**
   - Visit [OpenAI Platform](https://platform.openai.com)
   - Generate API key and add billing

## 🧠 How It Works

### Lesson Generation
- GPT-4 creates engaging, bite-sized lessons (max 200 words)
- Topics include: pipelines, ETL, Kafka, Airflow, Spark, monitoring, etc.
- Each lesson has emoji title, concept explanation, real example, and practical tip

### Duplicate Prevention
- **Topic Tracking**: Avoids recently covered topics (7-day window)
- **Content Similarity**: 70% Jaccard similarity threshold
- **Retry Logic**: Up to 3 attempts with increasing creativity
- **Fallback System**: Pre-written lessons ensure reliability

### Smart Scheduling  
- AI analyzes optimal timing based on:
  - Time of day and learning psychology
  - Weekday vs weekend patterns
  - Spaced repetition principles
- Typical intervals: 8-72 hours between lessons

## 🔧 Development

### Local Testing
```bash
# Full test suite
python test_bot.py

# Send lesson immediately  
python send_now.py

# Test mode (3 lessons, 2-min intervals)
python quick_test_mode.py

# Start normal scheduling
python main.py
```

### AWS Testing
```bash
# Deploy and test
./deploy.sh

# Manual trigger via API
curl -X POST https://[your-api-url]/dev/send-lesson

# Check logs
aws logs tail /aws/lambda/data-engineer-bot-dev-lesson_sender --follow
```

## 📊 Monitoring

### AWS Console Links
- **Lambda Functions**: [AWS Lambda Console](https://console.aws.amazon.com/lambda)
- **Database**: [DynamoDB Console](https://console.aws.amazon.com/dynamodb)  
- **Logs**: [CloudWatch Console](https://console.aws.amazon.com/cloudwatch)
- **Billing**: [AWS Billing Console](https://console.aws.amazon.com/billing)

### Cost Optimization Features
- Pay-per-request DynamoDB (no minimum charges)
- Minimal Lambda memory allocation (256MB)
- Auto-cleanup of old data (1-year TTL)
- US East region deployment (cheapest)
- Efficient scheduling to minimize invocations

## 🛡️ Security

- Environment variables encrypted in AWS Lambda
- IAM roles with minimal required permissions
- No public database access
- Automatic data cleanup
- Input validation and error handling

## 🔄 Architecture

### Local Mode
```
User -> main.py -> data_engineer_bot.py -> OpenAI API
                 ↓
            lesson_manager.py (SQLite)
                 ↓  
            scheduler.py -> Telegram API
```

### AWS Mode
```
CloudWatch Events -> Lambda -> OpenAI API
                      ↓
                 DynamoDB
                      ↓
                 Telegram API
```

## 📝 Sample Lesson Output

```
🚀 **Data Pipeline Magic** 🚀

Data pipelines are like assembly lines for your data! They automatically move and transform information from source to destination.

**Real Example**: Netflix uses pipelines to process 15+ billion events daily - from what you watch to recommendations you see next!

**Pro Tip**: Always include data validation checks in your pipelines. Better to catch bad data early than debug mysterious issues later.

Think of it as quality control for your data factory! 🏭
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

Monitor your AWS and OpenAI usage to avoid unexpected charges. The cost estimates are based on typical usage patterns and may vary.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/data-engineering-bot/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/data-engineering-bot/discussions)

---

**Built with ❤️ for aspiring data engineers**