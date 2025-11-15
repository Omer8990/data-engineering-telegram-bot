import boto3
import json
import logging
from datetime import datetime, timedelta
import random
import openai
import os

logger = logging.getLogger(__name__)

class AWSScheduler:
    def __init__(self):
        self.events_client = boto3.client('events')
        self.lambda_client = boto3.client('lambda')
        self.client = openai.OpenAI(api_key=os.environ['OPENAI_API_KEY'])
        self.rule_name = 'data-engineer-lesson-scheduler'
        self.function_name = os.environ.get('AWS_LAMBDA_FUNCTION_NAME', 'data-engineer-bot')
        
    async def schedule_next_lesson(self):
        try:
            next_send_time = await self.calculate_next_send_time()
            logger.info(f"Scheduling next lesson for: {next_send_time}")
            
            # Delete existing rule
            await self._delete_existing_rule()
            
            # Create new scheduled rule
            await self._create_scheduled_rule(next_send_time)
            
        except Exception as e:
            logger.error(f"Failed to schedule next lesson: {e}")
    
    async def calculate_next_send_time(self) -> datetime:
        try:
            current_time = datetime.now()
            
            prompt = f"""
            Current time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}
            Day of week: {current_time.strftime('%A')}
            
            Determine optimal hours from now to send next data engineering lesson.
            Consider learning psychology and engagement.
            Return ONLY a number between 8 and 72 (hours).
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=5,
                temperature=0.3
            )
            
            hours_text = response.choices[0].message.content.strip()
            # Extract just the number
            import re
            numbers = re.findall(r'\d+\.?\d*', hours_text)
            if numbers:
                hours_from_now = float(numbers[0])
                hours_from_now = max(8, min(72, hours_from_now))
            else:
                raise ValueError("No number found in response")
            
        except Exception as e:
            logger.error(f"AI scheduling failed, using fallback: {e}")
            hours_from_now = self._get_fallback_interval()
        
        return datetime.now() + timedelta(hours=hours_from_now)
    
    async def _delete_existing_rule(self):
        try:
            # Remove targets first
            self.events_client.remove_targets(
                Rule=self.rule_name,
                Ids=['1']
            )
            
            # Delete rule
            self.events_client.delete_rule(Name=self.rule_name)
            logger.info(f"Deleted existing rule: {self.rule_name}")
            
        except self.events_client.exceptions.ResourceNotFoundException:
            logger.info("No existing rule to delete")
        except Exception as e:
            logger.error(f"Error deleting rule: {e}")
    
    async def _create_scheduled_rule(self, schedule_time: datetime):
        try:
            # Create CloudWatch Events rule
            cron_expression = self._datetime_to_cron(schedule_time)
            
            self.events_client.put_rule(
                Name=self.rule_name,
                ScheduleExpression=cron_expression,
                Description='Trigger for data engineering lesson bot',
                State='ENABLED'
            )
            
            # Add Lambda as target
            lambda_arn = f"arn:aws:lambda:{boto3.Session().region_name}:{boto3.client('sts').get_caller_identity()['Account']}:function:{self.function_name}"
            
            self.events_client.put_targets(
                Rule=self.rule_name,
                Targets=[
                    {
                        'Id': '1',
                        'Arn': lambda_arn
                    }
                ]
            )
            
            logger.info(f"Created scheduled rule for {schedule_time}")
            
        except Exception as e:
            logger.error(f"Failed to create scheduled rule: {e}")
            raise
    
    def _datetime_to_cron(self, dt: datetime) -> str:
        # Convert datetime to AWS CloudWatch Events cron format
        # Format: cron(minutes hours day month year)
        return f"cron({dt.minute} {dt.hour} {dt.day} {dt.month} ? {dt.year})"
    
    def _get_fallback_interval(self) -> float:
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()
        
        if current_day >= 5:  # Weekend
            base_hours = random.uniform(12, 24)
        else:  # Weekday
            if current_hour < 8 or current_hour > 20:
                base_hours = random.uniform(12, 18)
            else:
                base_hours = random.uniform(8, 16)
        
        return base_hours