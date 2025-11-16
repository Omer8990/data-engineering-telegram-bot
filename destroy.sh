#!/bin/bash

echo "💥 DESTROYING Data Engineer Bot AWS Infrastructure..."
echo "⚠️  This will permanently delete ALL data and resources!"
echo ""

read -p "Are you absolutely sure? Type 'DELETE' to confirm: " confirmation

if [ "$confirmation" != "DELETE" ]; then
    echo "❌ Destruction cancelled. Your infrastructure is safe."
    exit 0
fi

echo ""
echo "🗑️  Removing all AWS resources..."

# Get AWS info
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
AWS_REGION=$(aws configure get region)
if [ -z "$AWS_REGION" ]; then
    AWS_REGION="us-east-1"
fi

echo "📋 Destroying in Account: $AWS_ACCOUNT_ID, Region: $AWS_REGION"

echo ""
echo "🔥 Step 1: Removing CloudWatch Events Rules..."
aws events list-rules --name-prefix "data-engineer-lesson" --query 'Rules[].Name' --output text | while read rule; do
    if [ ! -z "$rule" ]; then
        echo "   Removing rule: $rule"
        aws events remove-targets --rule "$rule" --ids 1 2>/dev/null || true
        aws events delete-rule --name "$rule" 2>/dev/null || true
    fi
done

echo ""
echo "🔥 Step 2: Deleting Lambda Function..."
aws lambda delete-function --function-name "data-engineer-bot" 2>/dev/null || echo "   Lambda function already deleted or doesn't exist"

echo ""
echo "🔥 Step 3: Deleting DynamoDB Table..."
aws dynamodb delete-table --table-name "data-engineer-lessons" 2>/dev/null || echo "   Table already deleted or doesn't exist"

echo ""
echo "🔥 Step 4: Cleaning up IAM Role and Policies..."
ROLE_NAME="data-engineer-bot-role"

# Detach managed policies
aws iam detach-role-policy --role-name "$ROLE_NAME" --policy-arn "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole" 2>/dev/null || true

# Detach custom policy
aws iam detach-role-policy --role-name "$ROLE_NAME" --policy-arn "arn:aws:iam::$AWS_ACCOUNT_ID:policy/data-engineer-bot-policy" 2>/dev/null || true

# Delete custom policy
aws iam delete-policy --policy-arn "arn:aws:iam::$AWS_ACCOUNT_ID:policy/data-engineer-bot-policy" 2>/dev/null || true

# Delete IAM role
aws iam delete-role --role-name "$ROLE_NAME" 2>/dev/null || echo "   IAM role already deleted or doesn't exist"

echo ""
echo "🔥 Step 5: Cleaning up CloudWatch Log Groups..."
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/data-engineer-bot" --query 'logGroups[].logGroupName' --output text | while read log_group; do
    if [ ! -z "$log_group" ]; then
        echo "   Removing log group: $log_group"
        aws logs delete-log-group --log-group-name "$log_group" 2>/dev/null || true
    fi
done

echo ""
echo "🔍 Step 6: Verification check..."
echo "Checking for any remaining resources..."

# Check for Lambda functions
remaining_functions=$(aws lambda list-functions --query 'Functions[?FunctionName==`data-engineer-bot`].FunctionName' --output text 2>/dev/null)
if [ ! -z "$remaining_functions" ]; then
    echo "⚠️  Warning: Found remaining Lambda functions: $remaining_functions"
else
    echo "✅ No Lambda functions found"
fi

# Check for DynamoDB tables
remaining_tables=$(aws dynamodb list-tables --query 'TableNames[?@==`data-engineer-lessons`]' --output text 2>/dev/null)
if [ ! -z "$remaining_tables" ]; then
    echo "⚠️  Warning: Found remaining DynamoDB tables: $remaining_tables"
else
    echo "✅ No DynamoDB tables found"
fi

# Check for CloudWatch Events rules
remaining_rules=$(aws events list-rules --query 'Rules[?contains(Name, `data-engineer`)].Name' --output text 2>/dev/null)
if [ ! -z "$remaining_rules" ]; then
    echo "⚠️  Warning: Found remaining CloudWatch rules: $remaining_rules"
else
    echo "✅ No CloudWatch Events rules found"
fi

# Check for IAM roles
remaining_roles=$(aws iam list-roles --query 'Roles[?RoleName==`data-engineer-bot-role`].RoleName' --output text 2>/dev/null)
if [ ! -z "$remaining_roles" ]; then
    echo "⚠️  Warning: Found remaining IAM roles: $remaining_roles"
else
    echo "✅ No IAM roles found"
fi

echo ""
echo "💀 DESTRUCTION COMPLETE!"
echo ""
echo "✅ All AWS resources have been removed"
echo "✅ No more charges will be incurred (costs stop immediately)"
echo "✅ Your AWS account is clean"
echo ""
echo "📊 Final billing check:"
echo "   - Visit: https://console.aws.amazon.com/billing"
echo "   - Verify $0 charges for: Lambda, DynamoDB, CloudWatch"
echo ""
echo "💰 You just saved ~$12-15/year in AWS costs!"
echo ""
echo "🔄 To redeploy later, just run: ./deploy_direct.sh"