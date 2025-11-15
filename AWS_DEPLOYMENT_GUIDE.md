# 🚀 AWS Deployment Guide

## Cost Breakdown (Monthly)
- **Lambda**: ~$0.20-0.50 (2-4 invocations/day)
- **DynamoDB**: ~$1.25 (pay-per-request, minimal usage)
- **CloudWatch**: ~$0.50 (logs and events)
- **Total**: ~$2-3/month + OpenAI costs (~$2.60/month)

## Prerequisites
1. **AWS CLI** installed and configured
2. **Node.js** installed (for Serverless Framework)
3. **AWS Account** with admin permissions

## Setup AWS CLI (First Time Only)
```bash
# Install AWS CLI
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /

# Configure with your AWS credentials
aws configure
```

## Deploy to AWS
```bash
# Make sure your .env file has the correct values
./deploy.sh
```

## Monitor Your Bot
- **AWS Lambda**: https://console.aws.amazon.com/lambda
- **DynamoDB**: https://console.aws.amazon.com/dynamodb  
- **CloudWatch Logs**: https://console.aws.amazon.com/cloudwatch
- **Billing**: https://console.aws.amazon.com/billing

## Test Your Deployed Bot
The deploy script will give you an API Gateway URL. Test it:
```bash
curl -X POST https://[your-api-gateway-url]/dev/send-lesson
```

## Complete Destruction (No Trace Left)
```bash
./destroy.sh
```
**WARNING**: This permanently deletes ALL data and stops all charges.

## Architecture
- **Lambda Function**: Runs your bot code (pay per execution)
- **DynamoDB**: Stores lessons and prevents duplicates (pay per request)
- **CloudWatch Events**: Smart scheduling system
- **API Gateway**: Manual trigger endpoint for testing

## Security Features
- Environment variables encrypted in Lambda
- IAM roles with minimal permissions
- Auto-delete old lessons after 1 year (TTL)
- No public access to database

## Troubleshooting
1. **Deployment fails**: Check AWS credentials with `aws sts get-caller-identity`
2. **Bot not sending**: Check CloudWatch logs in AWS Console
3. **High costs**: Monitor usage in AWS Billing dashboard

## Ultra-Cheap Optimizations Applied
- Pay-per-request DynamoDB (no minimum charges)
- Minimal Lambda memory (256MB)
- Auto-cleanup of old data
- No redundant services
- US East region (cheapest)