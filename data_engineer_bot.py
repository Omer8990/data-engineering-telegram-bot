import asyncio
import logging
import random
from datetime import datetime, timedelta
from telegram import Bot
from telegram.error import TelegramError
import openai
from config import TELEGRAM_BOT_TOKEN, OPENAI_API_KEY, CHAT_ID
from lesson_manager import LessonManager
from scheduler import LessonScheduler

class DataEngineerBot:
    def __init__(self):
        self.bot = Bot(token=TELEGRAM_BOT_TOKEN)
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
        self.chat_id = CHAT_ID
        self.lesson_manager = LessonManager()
        self.scheduler = LessonScheduler(self)
        self.logger = logging.getLogger(__name__)
        
    async def start(self):
        self.logger.info("Starting Data Engineer Bot...")
        try:
            await self.bot.get_me()
            self.logger.info("Bot connected successfully!")
            await self.scheduler.start_scheduling()
        except TelegramError as e:
            self.logger.error(f"Failed to connect to Telegram: {e}")
            
    async def generate_lesson(self):
        max_attempts = 3
        
        for attempt in range(max_attempts):
            try:
                lesson_context = self.lesson_manager.get_lesson_context()
                recent_topics = self.lesson_manager.get_recent_topics()
                recent_content = self.lesson_manager.get_recent_lessons_content(7)
                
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
                
                if not self.lesson_manager.is_lesson_too_similar(lesson):
                    self.lesson_manager.save_lesson(lesson)
                    self.logger.info(f"Generated unique lesson on attempt {attempt + 1}")
                    return lesson
                else:
                    self.logger.warning(f"Lesson too similar to recent content (attempt {attempt + 1})")
                    
            except Exception as e:
                self.logger.error(f"Failed to generate lesson on attempt {attempt + 1}: {e}")
        
        self.logger.warning("Using fallback lesson after max attempts")
        return self._get_fallback_lesson()
    
    async def send_lesson(self):
        try:
            lesson = await self.generate_lesson()
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=lesson,
                parse_mode='Markdown'
            )
            self.logger.info("Lesson sent successfully!")
            
        except Exception as e:
            self.logger.error(f"Failed to send lesson: {e}")
    
    def _get_fallback_lesson(self):
        fallbacks = [
            "🔧 **Data Engineering Tip**: Always version your data schemas! Use tools like Apache Avro or Protobuf to ensure backward compatibility when your data structure evolves.",
            "⚡ **Quick Fact**: Apache Kafka can handle over 1 million messages per second. It's the backbone of real-time data streaming at companies like LinkedIn and Netflix!",
            "🏗️ **Architecture Insight**: The Lambda Architecture combines batch and stream processing. Think of it as having both a slow, thorough cook and a fast chef in your data kitchen!"
        ]
        return random.choice(fallbacks)