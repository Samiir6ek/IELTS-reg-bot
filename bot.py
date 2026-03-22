import asyncio
import logging
from aiogram import Bot, Dispatcher

from config import BOT_TOKEN
from handlers import start, document_flow, review_flow

# Basic logging
logging.basicConfig(level=logging.INFO)

async def main():
    # Initialize Bot and Dispatcher
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    # Include routers
    dp.include_router(start.router)
    dp.include_router(document_flow.router)
    dp.include_router(review_flow.router)
    
    # Start polling
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
