import os
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path

from telegram.ext import Application, CommandHandler, MessageHandler, filters
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from dotenv import load_dotenv

from handlers.user import start_cmd, on_text
from handlers.admin import (
    admin_list_pending, admin_deposit_confirm, admin_withdraw_confirm, 
    admin_config_update, admin_help, ADMIN_ID
)
import handlers.admin as admin_module
from storage import load_user, save_user

# Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', '0')) if os.getenv('ADMIN_USER_ID') else None
DEBUG_TICK = os.getenv('DEBUG_TICK', 'false').lower() == 'true'

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global variables
BOT = None
scheduler = None

async def daily_tick():
    """Daily tick to process yields and update user balances"""
    logger.info("Running daily tick...")
    
    try:
        cfg = json.loads(open('config.json').read())
        users_dir = Path('data/users')
        
        if not users_dir.exists():
            return
        
        for user_file in users_dir.glob('*.user.json'):
            try:
                tg_id = int(user_file.stem.split('.')[0])
                user = load_user(tg_id)
                
                # Skip if no remaining days or secure mode off
                if user.get('remaining_days', 0) <= 0:
                    continue
                
                # Calculate daily yield based on tier
                tier_name = user.get('tier', '🌟 Initiate')
                daily_pct = 3.73  # default
                
                for tier in cfg['tiers']:
                    if tier['name'] == tier_name:
                        daily_pct = tier['daily_pct']
                        break
                
                # Calculate yield
                daily_yield = user['balance'] * (daily_pct / 100)
                user['balance'] += daily_yield
                user['daily_yield'] = daily_yield
                user['remaining_days'] = max(0, user['remaining_days'] - 1)
                user['accrued_profit'] = user.get('accrued_profit', 0) + daily_yield
                
                save_user(tg_id, user)
                logger.info(f"Updated user {tg_id}: +${daily_yield:.2f}, {user['remaining_days']} days left")
                
            except Exception as e:
                logger.error(f"Error processing user {user_file}: {e}")
    
    except Exception as e:
        logger.error(f"Error in daily tick: {e}")

async def error_handler(update, context):
    """Log Errors caused by Updates."""
    logger.warning('Update "%s" caused error "%s"', update, context.error)

def main():
    global BOT, scheduler
    
    if not BOT_TOKEN:
        print("ERROR: BOT_TOKEN not set in environment variables!")
        print("Create a .env file with your bot token:")
        print("BOT_TOKEN=your_bot_token_here")
        print("ADMIN_USER_ID=your_telegram_user_id")
        return
    
    # Set admin ID globally
    admin_module.ADMIN_ID = ADMIN_USER_ID
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    BOT = application.bot
    
    # Add handlers
    application.add_handler(CommandHandler("start", start_cmd))
    application.add_handler(CommandHandler("admin_list_pending", admin_list_pending))
    application.add_handler(CommandHandler("admin_deposit_confirm", admin_deposit_confirm))
    application.add_handler(CommandHandler("admin_withdraw_confirm", admin_withdraw_confirm))
    application.add_handler(CommandHandler("admin_config_update", admin_config_update))
    application.add_handler(CommandHandler("admin_help", admin_help))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    # Set up scheduler for daily ticks
    scheduler = AsyncIOScheduler()
    
    if DEBUG_TICK:
        # For testing: run every minute
        scheduler.add_job(daily_tick, 'interval', minutes=1, id='daily_tick')
        logger.info("DEBUG MODE: Daily tick running every minute")
    else:
        # Production: run daily at midnight UTC
        scheduler.add_job(daily_tick, 'cron', hour=0, minute=0, id='daily_tick')
        logger.info("Daily tick scheduled for midnight UTC")
    
    scheduler.start()
    
    # Start the bot
    logger.info("Starting Veiled Ledger Bot...")
    application.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()