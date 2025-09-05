# Veiled Ledger Telegram Bot

## Overview
The Veiled Ledger is a sophisticated Telegram bot that models a fictional investment/trading platform with multiple tiers, referral bonuses, and secure mode functionality. Built with Python and the python-telegram-bot library, it provides a complete user experience matching the UI shown in the provided screenshots.

## Project Structure
```
├── main.py                 # Main bot application with scheduling
├── config.json            # Dynamic configuration (editable by admin)
├── storage.py             # JSON file storage utilities
├── models.py              # Data models and utilities
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── handlers/
│   ├── user.py           # User interaction handlers
│   └── admin.py          # Admin command handlers
└── data/
    ├── users/            # Per-user JSON files
    └── transactions/     # Per-user transaction files
```

## Current State
- ✅ Complete Telegram bot implementation
- ✅ Per-user JSON storage system
- ✅ Dynamic tier system configurable via admin commands
- ✅ Referral system with bonuses
- ✅ Deposit/withdraw request system with admin approval
- ✅ Secure mode functionality
- ✅ Daily yield calculations with automatic scheduling
- ✅ Admin panel for managing requests and configuration

## Key Features

### User Features
- **Multi-tier system**: 5 tiers from Initiate to Insider
- **Referral program**: 5% bonus on referred deposits
- **Secure Mode**: Toggle to protect user activities
- **Balance tracking**: Real-time balance and yield calculations
- **Transaction history**: Complete audit trail
- **Keyboard interface**: Custom Telegram keyboard matching the UI

### Admin Features
- **Request management**: Approve/deny deposits and withdrawals
- **Dynamic configuration**: Update all settings via commands
- **Real-time monitoring**: Get notified of new requests
- **Config updates**: Modify tiers, percentages, text via `/admin_config_update`

## Configuration
All bot behavior is controlled by `config.json`:
- **Tiers**: Minimum deposits, daily percentages, durations, multipliers
- **UI Text**: All messages and labels are customizable
- **Referral rates**: Configurable bonus percentages
- **Wallet addresses**: Crypto wallet information

## Environment Setup
Required environment variables (copy from `.env.example`):
- `BOT_TOKEN`: Telegram bot token from BotFather
- `ADMIN_USER_ID`: Telegram user ID for admin access
- `DEBUG_TICK`: Set to "true" for minute-based testing (default: daily)

## Recent Changes (2025-09-05)
- Created complete project structure
- Implemented all user interaction handlers
- Added comprehensive admin system
- Set up automatic daily yield processing
- Configured workflow for continuous operation

## Architecture Decisions
- **JSON Storage**: Simple file-based storage for easy backup and portability
- **Modular Handlers**: Separated user and admin functionality
- **Dynamic Config**: Runtime configuration updates without restart
- **Async Scheduling**: APScheduler for daily yield processing
- **Error Handling**: Comprehensive logging and error recovery

## Usage
1. Set up bot token and admin ID in `.env`
2. Run `python main.py`
3. Bot automatically starts polling for messages
4. Admin can manage via commands, users interact via keyboard

The bot is ready for production use and matches the UI specifications provided.