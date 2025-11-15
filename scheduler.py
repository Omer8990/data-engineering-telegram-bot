import asyncio
import random
import logging
from datetime import datetime, timedelta, time
from typing import List
import openai
from config import OPENAI_API_KEY

class LessonScheduler:
    def __init__(self, bot):
        self.bot = bot
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
        self.logger = logging.getLogger(__name__)
        self.is_running = False
        
    async def start_scheduling(self):
        self.is_running = True
        self.logger.info("Starting lesson scheduler...")
        
        while self.is_running:
            try:
                next_send_time = await self.calculate_next_send_time()
                self.logger.info(f"Next lesson scheduled for: {next_send_time}")
                
                sleep_duration = (next_send_time - datetime.now()).total_seconds()
                if sleep_duration > 0:
                    await asyncio.sleep(sleep_duration)
                
                if self.is_running:
                    await self.bot.send_lesson()
                    
            except Exception as e:
                self.logger.error(f"Scheduler error: {e}")
                await asyncio.sleep(3600)
    
    async def calculate_next_send_time(self) -> datetime:
        try:
            current_time = datetime.now()
            
            prompt = f"""
            You are an intelligent scheduling system for educational content delivery.
            
            Current time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}
            Day of week: {current_time.strftime('%A')}
            
            Determine the best time to send the next bite-sized data engineering lesson.
            Consider:
            1. Optimal engagement times (avoid late night/very early morning)
            2. Spacing between lessons (not too frequent, not too sparse)
            3. Work days vs weekends
            4. Learning psychology (spaced repetition)
            
            Return ONLY a number representing hours from now (between 2 and 48).
            Examples: 4.5, 12, 24, 36
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                temperature=0.3
            )
            
            hours_from_now = float(response.choices[0].message.content.strip())
            hours_from_now = max(2, min(48, hours_from_now))
            
        except Exception as e:
            self.logger.error(f"AI scheduling failed, using fallback: {e}")
            hours_from_now = self._get_fallback_interval()
        
        return datetime.now() + timedelta(hours=hours_from_now)
    
    def _get_fallback_interval(self) -> float:
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()
        
        if current_day >= 5:
            base_hours = random.uniform(8, 16)
        else:
            if current_hour < 8 or current_hour > 20:
                base_hours = random.uniform(10, 14)
            else:
                base_hours = random.uniform(4, 8)
        
        return base_hours
    
    def stop(self):
        self.is_running = False
        self.logger.info("Scheduler stopped.")