from storage import load_tx, save_tx, load_user, save_user
from models import now_iso, make_tx_id
from telegram import Update
import json
from pathlib import Path

ADMIN_ID = None

async def is_admin(update: Update):
    return update.effective_user and update.effective_user.id == ADMIN_ID

async def admin_list_pending(update, context):
    if not await is_admin(update): 
        await update.message.reply_text('Unauthorized.')
        return
    
    p = Path('data/transactions')
    out = []
    
    for f in p.glob('*.tx.json'):
        uid = int(f.stem.split('.')[0])
        tx = load_tx(uid)
        for pr in tx.get('pending_requests', []):
            if pr.get('status') == 'pending':
                out.append(f"{pr['request_id']} | user:{uid} | {pr['type']} | ${pr['amount']}")
    
    if not out: 
        await update.message.reply_text('No pending requests.')
        return
    
    await update.message.reply_text("\n".join(out))

async def admin_deposit_confirm(update, context):
    if not await is_admin(update): 
        await update.message.reply_text('Unauthorized.')
        return
    
    try: 
        reqid = context.args[0]
    except: 
        await update.message.reply_text('Usage: /admin_deposit_confirm <request_id>')
        return
    
    p = Path('data/transactions')
    
    for f in p.glob('*.tx.json'):
        uid = int(f.stem.split('.')[0])
        tx = load_tx(uid)
        
        for pr in tx['pending_requests']:
            if pr['request_id'] == reqid and pr['status'] == 'pending':
                pr['status'] = 'approved'
                tx['history'].append({
                    'tx_id': make_tx_id(),
                    'type': 'deposit',
                    'amount': pr['amount'],
                    'status': 'confirmed',
                    'created_at': now_iso()
                })
                save_tx(uid, tx)
                
                user = load_user(uid)
                user['balance'] += pr['amount']
                user['total_deposited'] = user.get('total_deposited', 0) + pr['amount']
                
                # referral bonus: 5% of deposit to referrer (configurable)
                cfg = json.loads(open('config.json').read())
                ref_percent = cfg.get('referral_percent', 5.0) / 100.0
                
                if user.get('referrer_tg'):
                    ref_user = load_user(user['referrer_tg'])
                    bonus = pr['amount'] * ref_percent
                    ref_user['referral_bonus'] = ref_user.get('referral_bonus', 0) + bonus
                    ref_user['referrals_count'] = ref_user.get('referrals_count', 0) + 1
                    save_user(user['referrer_tg'], ref_user)
                
                save_user(uid, user)
                await update.message.reply_text(f"Deposit confirmed: {reqid}")
                
                from main import BOT
                await BOT.send_message(uid, f"✅ Deposit of ${pr['amount']} confirmed!")
                return
    
    await update.message.reply_text(f"Request {reqid} not found or already processed.")

async def admin_withdraw_confirm(update, context):
    if not await is_admin(update): 
        await update.message.reply_text('Unauthorized.')
        return
    
    try: 
        reqid = context.args[0]
    except: 
        await update.message.reply_text('Usage: /admin_withdraw_confirm <request_id>')
        return
    
    p = Path('data/transactions')
    
    for f in p.glob('*.tx.json'):
        uid = int(f.stem.split('.')[0])
        tx = load_tx(uid)
        
        for pr in tx['pending_requests']:
            if pr['request_id'] == reqid and pr['status'] == 'pending':
                pr['status'] = 'approved'
                tx['history'].append({
                    'tx_id': make_tx_id(),
                    'type': 'withdraw',
                    'amount': pr['amount'],
                    'status': 'confirmed',
                    'created_at': now_iso()
                })
                save_tx(uid, tx)
                
                user = load_user(uid)
                user['balance'] -= pr['amount']
                user['total_withdrawn'] = user.get('total_withdrawn', 0) + pr['amount']
                save_user(uid, user)
                
                await update.message.reply_text(f"Withdraw confirmed: {reqid}")
                
                from main import BOT
                await BOT.send_message(uid, f"✅ Withdraw of ${pr['amount']} confirmed and processed!")
                return
    
    await update.message.reply_text(f"Request {reqid} not found or already processed.")

async def admin_config_update(update, context):
    if not await is_admin(update): 
        await update.message.reply_text('Unauthorized.')
        return
    
    if len(context.args) < 2:
        await update.message.reply_text('Usage: /admin_config_update <key> <value>')
        return
    
    key = context.args[0]
    value = ' '.join(context.args[1:])
    
    try:
        cfg = json.loads(open('config.json').read())
        
        # Handle nested keys with dot notation
        if '.' in key:
            keys = key.split('.')
            current = cfg
            for k in keys[:-1]:
                if k not in current:
                    current[k] = {}
                current = current[k]
            current[keys[-1]] = value
        else:
            cfg[key] = value
        
        with open('config.json', 'w') as f:
            json.dump(cfg, f, indent=2)
        
        await update.message.reply_text(f"Config updated: {key} = {value}")
    
    except Exception as e:
        await update.message.reply_text(f"Error updating config: {str(e)}")

async def admin_help(update, context):
    if not await is_admin(update): 
        await update.message.reply_text('Unauthorized.')
        return
    
    help_text = """
Admin Commands:
/admin_list_pending - List all pending requests
/admin_deposit_confirm <request_id> - Confirm a deposit
/admin_withdraw_confirm <request_id> - Confirm a withdrawal
/admin_config_update <key> <value> - Update config (use dot notation for nested keys)
/admin_help - Show this help
    """
    
    await update.message.reply_text(help_text.strip())