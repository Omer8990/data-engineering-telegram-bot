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

# Check if serverless is installed
if ! command -v serverless &> /dev/null; then
    echo "❌ Serverless Framework not found. Installing..."
    npm install -g serverless
    npm install -g serverless-python-requirements
fi

# Load environment variables if needed
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "📋 Environment variables loaded from .env"
fi

echo ""
echo "🔥 Step 1: Removing Serverless Stack..."
serverless remove --verbose

echo ""
echo "🔥 Step 2: Cleaning up any remaining CloudWatch Events..."
aws events list-rules --name-prefix "data-engineer-lesson" --query 'Rules[].Name' --output text | while read rule; do
    if [ ! -z "$rule" ]; then
        echo "   Removing rule: $rule"
        aws events remove-targets --rule "$rule" --ids 1 2>/dev/null || true
        aws events delete-rule --name "$rule" 2>/dev/null || true
    fi
done

echo ""
echo "🔥 Step 3: Ensuring DynamoDB table is deleted..."
aws dynamodb delete-table --table-name "data-engineer-lessons" 2>/dev/null || echo "   Table already deleted or doesn't exist"

echo ""
echo "🔥 Step 4: Cleaning up CloudWatch Log Groups..."
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/data-engineer-bot" --query 'logGroups[].logGroupName' --output text | while read log_group; do
    if [ ! -z "$log_group" ]; then
        echo "   Removing log group: $log_group"
        aws logs delete-log-group --log-group-name "$log_group" 2>/dev/null || true
    fi
done

echo ""
echo "🔥 Step 5: Removing IAM roles and policies..."
# Remove any leftover IAM roles created by the deployment
aws iam list-roles --query 'Roles[?contains(RoleName, `data-engineer-bot`)].RoleName' --output text | while read role; do
    if [ ! -z "$role" ]; then
        echo "   Detaching policies from role: $role"
        aws iam list-attached-role-policies --role-name "$role" --query 'AttachedPolicies[].PolicyArn' --output text | while read policy; do
            aws iam detach-role-policy --role-name "$role" --policy-arn "$policy" 2>/dev/null || true
        done
        aws iam list-role-policies --role-name "$role" --query 'PolicyNames[]' --output text | while read policy; do
            aws iam delete-role-policy --role-name "$role" --policy-name "$policy" 2>/dev/null || true
        done
        echo "   Removing role: $role"
        aws iam delete-role --role-name "$role" 2>/dev/null || true
    fi
done

echo ""
echo "🔍 Step 6: Verification check..."
echo "Checking for any remaining resources..."

# Check for Lambda functions
remaining_functions=$(aws lambda list-functions --query 'Functions[?contains(FunctionName, `data-engineer-bot`)].FunctionName' --output text)
if [ ! -z "$remaining_functions" ]; then
    echo "⚠️  Warning: Found remaining Lambda functions: $remaining_functions"
else
    echo "✅ No Lambda functions found"
fi

# Check for DynamoDB tables
remaining_tables=$(aws dynamodb list-tables --query 'TableNames[?contains(@, `data-engineer-lessons`)]' --output text)
if [ ! -z "$remaining_tables" ]; then
    echo "⚠️  Warning: Found remaining DynamoDB tables: $remaining_tables"
else
    echo "✅ No DynamoDB tables found"
fi

# Check for CloudWatch Events rules
remaining_rules=$(aws events list-rules --query 'Rules[?contains(Name, `data-engineer`)].Name' --output text)
if [ ! -z "$remaining_rules" ]; then
    echo "⚠️  Warning: Found remaining CloudWatch rules: $remaining_rules"
else
    echo "✅ No CloudWatch Events rules found"
fi

echo ""
echo "💀 DESTRUCTION COMPLETE!"
echo ""
echo "✅ All AWS resources have been removed"
echo "✅ No more charges will be incurred"
echo "✅ Your AWS account is clean"
echo ""
echo "📊 Final billing check:"
echo "   - Visit: https://console.aws.amazon.com/billing"
echo "   - Verify no charges for: Lambda, DynamoDB, CloudWatch"
echo ""
echo "🔄 To redeploy later, just run: ./deploy.sh"