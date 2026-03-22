import os
import uuid
import logging
from aiogram import Bot

logger = logging.getLogger(__name__)

# Create a local temp directory inside the project space
TEMP_DIR = os.path.join(os.getcwd(), "temp")
os.makedirs(TEMP_DIR, exist_ok=True)

async def download_file(bot: Bot, file_id: str) -> str:
    """
    Downloads a file from Telegram servers by its file_id.
    Saves it using a short-lived random UUID name to preserve privacy and prevent overrides.
    Returns the absolute path to the downloaded file.
    """
    try:
        file = await bot.get_file(file_id)
        # Guess extension from telegram file path, fallback to .jpg
        file_ext = file.file_path.split('.')[-1] if '.' in file.file_path else 'jpg'
        temp_filename = f"{uuid.uuid4().hex}.{file_ext}"
        target_path = os.path.join(TEMP_DIR, temp_filename)
        
        await bot.download_file(file.file_path, target_path)
        logger.info(f"Downloaded file {file_id} safely to {target_path}")
        return target_path
    
    except Exception as e:
        logger.error(f"Failed to download file_id {file_id}: {e}")
        raise

def cleanup_files(file_paths: list[str]) -> None:
    """
    Takes a list of absolute file paths and strictly removes them from the filesystem.
    This guarantees no sensitive photo data is persisted on the local server after parsing/delivery.
    """
    for file_path in file_paths:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Strict cleanup: Removed temporary file {file_path}")
            except OSError as e:
                logger.error(f"Error while cleaning up temp file {file_path}: {e}")
