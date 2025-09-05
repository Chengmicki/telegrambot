from telegram import ReplyKeyboardMarkup
from storage import load_user, save_user, load_tx, save_tx
from models import make_request_id, now_iso
import json

def main_menu_kb(user):
    kb = [
        ["🧾 View Tiers"],
        ["💳 Deposit", "💸 Withdraw"],
        ["👥 My Referrals", "📜 History"],
        [f"🛡️ Secure Mode {'✅ ON' if user.get('secure_mode') else '❌ OFF'}"]
    ]
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)

def panel_text(user, cfg):
    return (
        f"📊 {cfg['ui']['app_name']} – Active Panel\n\n"
        f"👤 Name: {user['name']}\n"
        f"🏅 Tier: {user['tier']}\n"
        f"💰 Balance: ${user['balance']:.2f}\n"
        f"🕒 Remaining Days: {user.get('remaining_days',0)}\n"
        f"➕ Referral Bonus: ${user.get('referral_bonus',0.0):.2f}\n"
        f"👥 Referrals: {user.get('referrals_count',0)}\n\n"
        f"⚔️ Secure Mode: {'🛡️ ON' if user.get('secure_mode') else '❌ OFF'}\n"
        f"📈 Est. Daily Yield: ${user.get('daily_yield',0.0):.2f}\n"
        f"─────────────\n"
        f"💵 Total Deposited: ${user.get('total_deposited',0.0):.2f}\n"
        f"💸 Total Withdrawn: ${user.get('total_withdrawn',0.0):.2f}\n"
        f"🕒 Last Action: deposit (confirmed) – $1000\n\n"
        f"✅ Your wealth is no longer bound by illusion.\n"
        f"You are siphoning streams hidden by banks and sovereigns.\n\n"
        f"Spread this to more Initiates. The more awaken, the weaker the chains of control.\n\n"
        f"🛡️ Secure Mode is now ON. The eye cannot see your moves."
    )

async def start_cmd(update, context):
    tg = update.effective_user
    args = context.args or []
    ref = None
    if args:
        try: 
            ref = int(args[0])
        except: 
            ref = None
    
    user = load_user(tg.id)
    user['name'] = tg.full_name or user['name']
    
    if ref and ref != tg.id and not user.get('referrer_tg'):
        user['referrer_tg'] = ref
    
    save_user(tg.id, user)
    cfg = json.loads(open('config.json').read())
    await update.message.reply_text(panel_text(user, cfg), reply_markup=main_menu_kb(user))

async def view_tiers(update, context):
    cfg = json.loads(open('config.json').read())
    lines = [cfg['ui_texts']['view_tiers_header'], cfg['ui_texts']['tiers_intro'], ""]
    
    for t in cfg['tiers']:
        lines.append(f"{t['name']} | ${t['min_deposit']}+ | {t['duration']}d | {t['daily_pct']}% daily | x{t['mult']}")
    
    await update.message.reply_text("\n".join(lines))

async def request_deposit(update, context):
    await update.message.reply_text("Enter deposit amount (USD) or type Cancel:")
    context.user_data['deposit_flow'] = {'step': 'ask_amount'}

async def request_withdraw(update, context):
    user = load_user(update.effective_user.id)
    cfg = json.loads(open('config.json').read())
    
    if user.get('remaining_days', 0) > 0 or user.get('secure_mode'):
        await update.message.reply_text(cfg.get('withdraw_message', 'Withdrawals are controlled by admin.'))
        return
    
    await update.message.reply_text("Enter withdraw amount (USD) or type Cancel:")
    context.user_data['withdraw_flow'] = {'step': 'ask_amount'}

async def on_text(update, context):
    text = update.message.text.strip()
    tg = update.effective_user
    user = load_user(tg.id)
    cfg = json.loads(open('config.json').read())
    
    if text.lower() == 'cancel':
        context.user_data.clear()
        await update.message.reply_text("Cancelled.")
        return

    # deposit flow
    if context.user_data.get('deposit_flow', {}).get('step') == 'ask_amount':
        try:
            amt = float(text)
        except:
            await update.message.reply_text("Invalid amount. Enter number or Cancel.")
            return
        
        req = {
            'request_id': make_request_id('dep'), 
            'type': 'deposit_request', 
            'amount': amt, 
            'status': 'pending', 
            'created_at': now_iso(), 
            'meta': ''
        }
        
        tx = load_tx(tg.id)
        tx['pending_requests'].append(req)
        save_tx(tg.id, tx)
        
        context.user_data.pop('deposit_flow', None)
        await update.message.reply_text(f"Deposit request ${amt} created. Request id: {req['request_id']}. Upload proof image or send TXID.")
        
        from main import BOT, ADMIN_USER_ID
        if ADMIN_USER_ID:
            await BOT.send_message(ADMIN_USER_ID, f"New deposit {req['request_id']} from {tg.id} — ${amt}")
        return

    # withdraw flow
    if context.user_data.get('withdraw_flow', {}).get('step') == 'ask_amount':
        try:
            amt = float(text)
        except:
            await update.message.reply_text("Invalid amount. Enter number or Cancel.")
            return
        
        await update.message.reply_text("Send crypto wallet address (or Cancel):")
        context.user_data['withdraw_flow'].update({'step': 'ask_wallet', 'amount': amt})
        return

    if context.user_data.get('withdraw_flow', {}).get('step') == 'ask_wallet':
        wallet = text
        amt = context.user_data['withdraw_flow']['amount']
        tx = load_tx(tg.id)
        
        req = {
            'request_id': make_request_id('wd'), 
            'type': 'withdraw_request', 
            'amount': amt, 
            'wallet': wallet, 
            'status': 'pending', 
            'created_at': now_iso(), 
            'meta': ''
        }
        
        tx['pending_requests'].append(req)
        save_tx(tg.id, tx)
        
        context.user_data.pop('withdraw_flow', None)
        await update.message.reply_text(f"Withdraw request {req['request_id']} for ${amt} created. Awaiting admin approval.")
        
        from main import BOT, ADMIN_USER_ID
        if ADMIN_USER_ID:
            await BOT.send_message(ADMIN_USER_ID, f"New withdraw {req['request_id']} from {tg.id} — ${amt} to {wallet}")
        return

    # secure mode toggle: enable only (cannot disable until cycle completes)
    if 'Secure Mode' in text:
        if user.get('secure_mode'):
            await update.message.reply_text("🛡️ Secure Mode is now ON. The eye cannot see your moves.")
            return
        
        user['secure_mode'] = True
        # apply penalty based on tier switch_penalty
        penalty = 1
        for t in cfg['tiers']:
            if t['name'] == user.get('tier'):
                penalty = t.get('switch_penalty', 1)
                break
        
        user['remaining_days'] = max(0, user.get('remaining_days', 0) - penalty)
        save_user(tg.id, user)
        await update.message.reply_text(f"🛡️ Secure Mode enabled. Remaining days reduced by {penalty}.", reply_markup=main_menu_kb(user))
        return

    # buttons
    if text == '🧾 View Tiers': 
        await view_tiers(update, context)
        return
    if text == '💳 Deposit': 
        await request_deposit(update, context)
        return
    if text == '💸 Withdraw': 
        await request_withdraw(update, context)
        return
    if text == '👥 My Referrals':
        link = f"https://t.me/{(await context.bot.get_me()).username}?start={tg.id}"
        await update.message.reply_text(f"You have {user.get('referrals_count',0)} referrals. Bonus: ${user.get('referral_bonus',0.0):.2f}\nLink: {link}")
        return
    if text == '📜 History':
        tx = load_tx(tg.id)
        if not tx['history']:
            await update.message.reply_text("No history.")
            return
        lines = [f"{h['created_at']} | {h['type']} | ${h['amount']} | {h.get('status','')}" for h in tx['history'][-10:]]
        await update.message.reply_text("\n".join(lines))
        return

    # default: show panel
    await start_cmd(update, context)