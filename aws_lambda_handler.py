import json
import asyncio
import logging
import os
from datetime import datetime
from telegram import Bot
from telegram.error import TelegramError
import openai
from aws_lesson_manager import AWSLessonManager
from aws_scheduler import AWSScheduler

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class AWSDataEngineerBot:
    def __init__(self):
        self.bot = Bot(token=os.environ['TELEGRAM_BOT_TOKEN'])
        self.client = openai.OpenAI(api_key=os.environ['OPENAI_API_KEY'])
        self.chat_id = os.environ['CHAT_ID']
        self.lesson_manager = AWSLessonManager()
        self.scheduler = AWSScheduler()
        
    async def generate_lesson(self):
        max_attempts = 3
        
        for attempt in range(max_attempts):
            try:
                lesson_context = await self.lesson_manager.get_lesson_context()
                recent_topics = await self.lesson_manager.get_recent_topics()
                recent_content = await self.lesson_manager.get_recent_lessons_content(7)
                
                prompt = f"""
                You are an expert data engineer creating bite-sized, engaging lessons for someone learning data engineering.
                
                Context: {lesson_context}
                
                Create a short, fun, and informative lesson (max 200 words) about a data engineering concept. 
                Make it practical and include:
                1. A catchy title with an emoji
                2. Key concept explanation
                3. Real-world example or use case
                4. One practical tip
                
                Keep it conversational and engaging, like a "fun fact" that makes the reader want to learn more.
                Focus on topics like: data pipelines, ETL/ELT, data warehousing, stream processing, 
                data quality, monitoring, cloud platforms, tools (Airflow, Kafka, Spark, etc.), 
                best practices, architecture patterns.
                
                IMPORTANT - Avoid topics recently covered: {recent_topics}
                
                Also avoid content similar to these recent lessons:
                {recent_content[:3]}
                
                Make sure your lesson is UNIQUE and covers a different aspect of data engineering.
                """
                
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=300,
                    temperature=0.8 + (attempt * 0.1)
                )
                
                lesson = response.choices[0].message.content.strip()
                
                if not await self.lesson_manager.is_lesson_too_similar(lesson):
                    await self.lesson_manager.save_lesson(lesson)
                    logger.info(f"Generated unique lesson on attempt {attempt + 1}")
                    return lesson
                else:
                    logger.warning(f"Lesson too similar to recent content (attempt {attempt + 1})")
                    
            except Exception as e:
                logger.error(f"Failed to generate lesson on attempt {attempt + 1}: {e}")
        
        logger.warning("Using fallback lesson after max attempts")
        return self._get_fallback_lesson()
    
    async def send_lesson(self):
        try:
            lesson = await self.generate_lesson()
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=lesson,
                parse_mode='Markdown'
            )
            logger.info("Lesson sent successfully!")
            
            # Schedule next lesson
            await self.scheduler.schedule_next_lesson()
            
        except Exception as e:
            logger.error(f"Failed to send lesson: {e}")
    
    def _get_fallback_lesson(self):
        import random
        fallbacks = [
            "🔧 **Data Engineering Tip**: Always version your data schemas! Use tools like Apache Avro or Protobuf to ensure backward compatibility when your data structure evolves.",
            "⚡ **Quick Fact**: Apache Kafka can handle over 1 million messages per second. It's the backbone of real-time data streaming at companies like LinkedIn and Netflix!",
            "🏗️ **Architecture Insight**: The Lambda Architecture combines batch and stream processing. Think of it as having both a slow, thorough cook and a fast chef in your data kitchen!"
        ]
        return random.choice(fallbacks)

def lambda_handler(event, context):
    """AWS Lambda entry point"""
    
    async def async_handler():
        try:
            bot = AWSDataEngineerBot()
            
            # Check if this is a scheduled event or manual trigger
            if event.get('source') == 'aws.events':
                logger.info("Triggered by CloudWatch Events - sending scheduled lesson")
                await bot.send_lesson()
            else:
                logger.info("Manual trigger - sending immediate lesson")
                await bot.send_lesson()
            
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'message': 'Lesson sent successfully',
                    'timestamp': datetime.now().isoformat()
                })
            }
            
        except Exception as e:
            logger.error(f"Lambda handler error: {e}")
            return {
                'statusCode': 500,
                'body': json.dumps({
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
            }
    
    return asyncio.get_event_loop().run_until_complete(async_handler())