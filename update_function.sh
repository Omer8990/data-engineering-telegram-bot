#!/bin/bash

echo "🔄 Updating Lambda function with simplified handler..."

# Create simple deployment package
rm -rf simple_package
mkdir simple_package
cp simple_aws_handler.py simple_package/

# Create ZIP file  
cd simple_package
zip -r ../simple_function.zip . > /dev/null
cd ..

# Update Lambda function
aws lambda update-function-code \
    --function-name data-engineer-bot \
    --zip-file fileb://simple_function.zip > /dev/null

# Update handler
aws lambda update-function-configuration \
    --function-name data-engineer-bot \
    --handler simple_aws_handler.lambda_handler > /dev/null

# Cleanup
rm -rf simple_package simple_function.zip

echo "✅ Lambda function updated successfully!"
echo ""
echo "🧪 Test the updated function:"
echo "aws lambda invoke --function-name data-engineer-bot --payload '{}' response.json && cat response.json"