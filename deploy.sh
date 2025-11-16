#!/bin/bash

echo "🚀 Direct AWS Deployment (No Serverless Framework needed)..."

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ Environment variables loaded from .env"
else
    echo "❌ .env file not found!"
    exit 1
fi

# Check AWS CLI is configured
if ! aws sts get-caller-identity > /dev/null 2>&1; then
    echo "❌ AWS CLI not configured. Run: aws configure"
    exit 1
fi

echo "✅ AWS CLI configured"

# Get AWS account info
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
AWS_REGION=$(aws configure get region)
if [ -z "$AWS_REGION" ]; then
    AWS_REGION="us-east-1"
fi

echo "📋 Deploying to Account: $AWS_ACCOUNT_ID, Region: $AWS_REGION"

# Create DynamoDB table
echo "📊 Creating DynamoDB table..."
aws dynamodb create-table \
    --table-name data-engineer-lessons \
    --attribute-definitions AttributeName=lesson_id,AttributeType=S \
    --key-schema AttributeName=lesson_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region $AWS_REGION \
    --tags Key=Project,Value=DataEngineerBot > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo "✅ DynamoDB table created"
else
    echo "⚠️  DynamoDB table might already exist"
fi

# Create deployment package
echo "📦 Creating Lambda deployment package..."
rm -rf lambda_package
mkdir lambda_package
cp aws_lambda_handler.py aws_lesson_manager.py aws_scheduler.py lambda_package/

# Install dependencies in package
cd lambda_package
pip install python-telegram-bot==20.7 openai==1.3.0 boto3==1.35.0 -t .
cd ..

# Create ZIP file
cd lambda_package
zip -r ../lambda_function.zip . > /dev/null
cd ..

echo "✅ Lambda package created"

# Create IAM role for Lambda
ROLE_NAME="data-engineer-bot-role"
LAMBDA_FUNCTION_NAME="data-engineer-bot"

echo "🔐 Creating IAM role..."

# Trust policy for Lambda
cat > trust-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

# Create role
aws iam create-role \
    --role-name $ROLE_NAME \
    --assume-role-policy-document file://trust-policy.json > /dev/null 2>&1

# Attach basic Lambda execution policy
aws iam attach-role-policy \
    --role-name $ROLE_NAME \
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

# Create custom policy for DynamoDB and Events
cat > lambda-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:Scan",
        "dynamodb:Query",
        "dynamodb:UpdateItem",
        "dynamodb:DeleteItem",
        "dynamodb:DescribeTable"
      ],
      "Resource": "arn:aws:dynamodb:$AWS_REGION:$AWS_ACCOUNT_ID:table/data-engineer-lessons"
    },
    {
      "Effect": "Allow",
      "Action": [
        "events:PutRule",
        "events:DeleteRule",
        "events:PutTargets",
        "events:RemoveTargets",
        "events:DescribeRule"
      ],
      "Resource": "*"
    }
  ]
}
EOF

# Create and attach custom policy
aws iam create-policy \
    --policy-name data-engineer-bot-policy \
    --policy-document file://lambda-policy.json > /dev/null 2>&1

aws iam attach-role-policy \
    --role-name $ROLE_NAME \
    --policy-arn arn:aws:iam::$AWS_ACCOUNT_ID:policy/data-engineer-bot-policy

echo "✅ IAM role created"

# Wait for role to propagate
echo "⏳ Waiting for IAM role to propagate..."
sleep 10

# Create Lambda function
echo "🔧 Creating Lambda function..."
aws lambda create-function \
    --function-name $LAMBDA_FUNCTION_NAME \
    --runtime python3.9 \
    --role arn:aws:iam::$AWS_ACCOUNT_ID:role/$ROLE_NAME \
    --handler aws_lambda_handler.lambda_handler \
    --zip-file fileb://lambda_function.zip \
    --timeout 30 \
    --memory-size 256 \
    --environment Variables="{TELEGRAM_BOT_TOKEN=$TELEGRAM_BOT_TOKEN,OPENAI_API_KEY=$OPENAI_API_KEY,CHAT_ID=$CHAT_ID}" \
    --region $AWS_REGION > /dev/null

if [ $? -eq 0 ]; then
    echo "✅ Lambda function created"
else
    echo "⚠️  Updating existing Lambda function..."
    aws lambda update-function-code \
        --function-name $LAMBDA_FUNCTION_NAME \
        --zip-file fileb://lambda_function.zip > /dev/null
    
    aws lambda update-function-configuration \
        --function-name $LAMBDA_FUNCTION_NAME \
        --environment Variables="{TELEGRAM_BOT_TOKEN=$TELEGRAM_BOT_TOKEN,OPENAI_API_KEY=$OPENAI_API_KEY,CHAT_ID=$CHAT_ID}" > /dev/null
fi

# Cleanup temporary files
rm -rf lambda_package lambda_function.zip trust-policy.json lambda-policy.json

echo ""
echo "🎉 DEPLOYMENT SUCCESSFUL!"
echo ""
echo "✅ Resources created:"
echo "   - Lambda Function: $LAMBDA_FUNCTION_NAME"
echo "   - DynamoDB Table: data-engineer-lessons"
echo "   - IAM Role: $ROLE_NAME"
echo ""
echo "💰 Estimated monthly cost: ~$2-3 USD"
echo ""
echo "🧪 Test your bot:"
echo "aws lambda invoke --function-name $LAMBDA_FUNCTION_NAME --payload '{}' response.json && cat response.json"
echo ""
echo "📊 Monitor your bot:"
echo "aws logs tail /aws/lambda/$LAMBDA_FUNCTION_NAME --follow"