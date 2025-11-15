import asyncio
import logging
from data_engineer_bot import DataEngineerBot

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def main():
    bot = DataEngineerBot()
    await bot.start()

if __name__ == '__main__':
    asyncio.run(main())
