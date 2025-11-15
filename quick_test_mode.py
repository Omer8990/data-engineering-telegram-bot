import asyncio
import logging
from datetime import datetime, timedelta
from data_engineer_bot import DataEngineerBot

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def test_mode():
    print("🧪 Starting quick test mode - lessons every 2 minutes")
    bot = DataEngineerBot()
    
    # Override the scheduler for testing
    bot.scheduler.is_running = False
    
    for i in range(3):
        print(f"\n📤 Sending test lesson {i+1}/3...")
        try:
            await bot.send_lesson()
            print(f"✅ Test lesson {i+1} sent!")
            if i < 2:  # Don't wait after the last lesson
                print("⏳ Waiting 2 minutes for next lesson...")
                await asyncio.sleep(120)  # 2 minutes
        except Exception as e:
            print(f"❌ Failed to send lesson {i+1}: {e}")
    
    print("\n🎉 Test mode completed!")

if __name__ == '__main__':
    asyncio.run(test_mode())