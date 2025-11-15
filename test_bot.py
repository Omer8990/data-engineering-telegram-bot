import asyncio
import logging
from data_engineer_bot import DataEngineerBot

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def test_lesson_generation():
    print("🤖 Testing lesson generation...")
    bot = DataEngineerBot()
    
    try:
        lesson = await bot.generate_lesson()
        print("✅ Generated lesson:")
        print("-" * 50)
        print(lesson)
        print("-" * 50)
        return True
    except Exception as e:
        print(f"❌ Failed to generate lesson: {e}")
        return False

async def test_bot_connection():
    print("📡 Testing Telegram bot connection...")
    bot = DataEngineerBot()
    
    try:
        bot_info = await bot.bot.get_me()
        print(f"✅ Connected to bot: {bot_info.first_name} (@{bot_info.username})")
        return True
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return False

async def test_send_lesson():
    print("📤 Testing lesson sending...")
    bot = DataEngineerBot()
    
    try:
        await bot.send_lesson()
        print("✅ Lesson sent successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to send lesson: {e}")
        return False

async def main():
    print("🚀 Starting Data Engineering Bot Tests")
    print("=" * 50)
    
    tests = [
        ("Bot Connection", test_bot_connection),
        ("Lesson Generation", test_lesson_generation),
        ("Send Lesson", test_send_lesson)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        result = await test_func()
        results.append((test_name, result))
    
    print("\n📊 Test Results:")
    print("=" * 30)
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    all_passed = all(result[1] for result in results)
    if all_passed:
        print("\n🎉 All tests passed! Your bot is ready to use.")
    else:
        print("\n⚠️  Some tests failed. Check your configuration.")

if __name__ == '__main__':
    asyncio.run(main())