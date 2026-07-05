cat << 'EOF' > bot.py
import telebot
import time
from datetime import datetime, timedelta

API_TOKEN = '7957621144:AAF8_qOP_vx8Sd5sA15iiaGEEXadc1V-5jM'
bot = telebot.TeleBot(API_TOKEN)
GROUP_CHAT_ID = -1004376763636  

is_running = False

def number_to_emoji(num_str):
    d = {'0':'0️⃣','1':'1️⃣','2':'2️⃣','3':'3️⃣','4':'4️⃣','5':'5️⃣','6':'6️⃣','7':'7️⃣','8':'8️⃣','9':'9️⃣'}
    return "".join(d.get(c, c) for c in str(num_str))

def get_current_period_and_time():
    now = datetime.now()
    base_time = now.replace(hour=5, minute=30, second=0, microsecond=0)
    if now < base_time:
        base_time -= timedelta(days=1)
    diff_seconds = int((now - base_time).total_seconds())
    period_number = (diff_seconds // 30) + 1
    if period_number > 2880:
        period_number = ((period_number - 1) % 2880) + 1
    return now.minute, period_number

def calculate_exact_logic(next_minute, last_period):
    # 1. വരാൻ പോകുന്ന മിനിറ്റിന്റെ തുക കാണുന്നു
    m_str = f"{next_minute:02d}"
    s_min = int(m_str[0]) + int(m_str[1])
    while s_min >= 10:
        s_min = sum(int(x) for x in str(s_min))
        
    # 2. തൊട്ടുമുമ്പത്തെ പിരീഡ് നമ്പറിന്റെ അവസാന രണ്ടക്കങ്ങളുടെ തുക കാണുന്നു
    p_str = str(last_period)
    l_two = p_str[-2:].zfill(2)
    s_per = int(l_two[0]) + int(l_two[1])
    while s_per >= 10:
        s_per = sum(int(x) for x in str(s_per))
        
    # 3. രണ്ടും കൂടി കൂട്ടുന്നു
    tot = s_min + s_per
    while tot >= 10:
        tot = sum(int(x) for x in str(tot))
        
    res = "BIG" if tot in [5,6,7,8,9] else "SMALL"
    col = "🔴" if tot in [0,2,4,6,8] else "🟢"
    return tot, res, col

@bot.message_handler(commands=['start'])
def start_prediction(message):
    global is_running
    if is_running:
        bot.reply_to(message, "Prediction is already running! 🚀")
        return
    is_running = True
    bot.reply_to(message, "🔮 JEET VIP Custom-Logic Prediction Started! 🔮")
    
    last_processed_period = -1

    while is_running:
        current_min, current_period = get_current_period_and_time()
        
        # പുതിയ ഒരു പിരീഡ് സെക്കൻഡ് തുടങ്ങുമ്പോൾ (തൊട്ടുമുമ്പത്തെ പിരീഡ് അവസാനിക്കുമ്പോൾ)
        if current_period != last_processed_period and last_processed_period != -1:
            
            # കറക്റ്റ് ഗെയിം ടൈമിംഗും വരാൻ പോകുന്ന പിരീഡും സെറ്റ് ചെയ്യുന്നു
            next_period = current_period
            last_period = current_period - 1
            
            # നമ്മൾ തീരുമാനിച്ച കൃത്യമായ ലോജിക് പ്രകാരം കണക്കുകൂട്ടുന്നു
            f_num, r_txt, c_txt = calculate_exact_logic(current_min, last_period)
            
            formatted_period = f"{next_period:04d}"
            em_p = number_to_emoji(formatted_period)
            em_f_num = number_to_emoji(str(f_num))
            
            # മെസ്സേജുകൾ തമ്മിൽ സ്ക്രീനിൽ അകലം പാലിക്കാൻ താഴെ പ്രത്യേക ബ്ലാങ്ക് സ്പേസ് ചേർത്തിട്ടുണ്ട്
            msg = (
                "🏆🏆 **JEET VIP PREDICTION** 🏆🏆\n"
                "     🏆 **WINGO 30 SECOND** 🏆\n\n"
                f"🌈  **PERIOD** {em_p}\n\n"
                f"📌  **{r_txt}**\n\n"
                f"📌  {c_txt}\n\n"
                f"📌  {em_f_num}\n"
                "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
                "‌‌ \n"
                "‌‌ \n"
                "‌‌ "
            )
            try:
                bot.send_message(GROUP_CHAT_ID, msg, parse_mode="Markdown")
                last_processed_period = current_period
            except Exception as e:
                print(f"Telegram Send Error: {e}")
                time.sleep(1)
                continue
                
        elif last_processed_period == -1:
            # ബോട്ട് ആദ്യമായി സ്റ്റാർട്ട് ചെയ്യുമ്പോൾ കറന്റ് പിരീഡ് ട്രാക്ക് ചെയ്യാൻ മാത്രം
            last_processed_period = current_period
            
        time.sleep(0.1)

if __name__ == '__main__':
    print("Bot is starting with your personal logic & gap spacing...")
    while True:
        try:
            bot.polling(none_stop=True, timeout=60, long_polling_timeout=60)
        except Exception as e:
            time.sleep(5)
EOF
