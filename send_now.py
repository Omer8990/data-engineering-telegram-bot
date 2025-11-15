import asyncio
import logging
from data_engineer_bot import DataEngineerBot

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def send_immediate_lesson():
    print("🚀 Sending lesson immediately for testing...")
    bot = DataEngineerBot()
    
    try:
        await bot.send_lesson()
        print("✅ Lesson sent successfully!")
    except Exception as e:
        print(f"❌ Failed to send lesson: {e}")

if __name__ == '__main__':
    asyncio.run(send_immediate_lesson())