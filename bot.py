import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# የቦት ቶከን፣ የአድሚን ID እና የVIP ቻናል ID (በ Environment Variable ወይም እዚህ ጋር ይሙሉ)
BOT_TOKEN = os.environ.get(""8309205490:AAHmYQhlQWMHHgL6GR6nWlJlRQwsYX5Py2c "YOUR_BOT_TOKEN_HERE")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "123456789"))  # የእርስዎን የቴሌግራም ID ያስገቡ
VIP_CHANNEL_ID = int(os.environ.get("VIP_CHANNEL_ID", "-1001234567890"))  # የVIP ቻናል ID ያስገቡ

bot = telebot.TeleBot(BOT_TOKEN)

# 1. /start ትዕዛዝ ሲላክ
@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = InlineKeyboardMarkup()
    markup.row_width = 1
    markup.add(
        InlineKeyboardButton("💎 የVIP አባል ለመሆን (ይመዝገቡ)", callback_data="join_vip"),
        InlineKeyboardButton("ℹ️ ስለ VIP አገልግሎት መረጃ", callback_data="vip_info"),
        InlineKeyboardButton("📞 አድሚንን ለማግኘት", url="https://t.me")
    )
    welcome_text = (
        f"ሰላም {message.from_user.first_name}! 👋\n\n"
        "ወደ **Fikir VIP Bot** እንኳን በደህና መጡ።\n"
        "የVIP ቻናላችንን ለመቀላቀል ከታች ያለውን ቁልፍ ይጫኑ፦"
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode="Markdown", reply_markup=markup)

# 2. ቁልፎች ሲጫኑ (Callback Query)
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    if call.data == "join_vip":
        payment_text = (
            "💳 **የክፍያ አማራጭ**\n\n"
            "• **ቴሌብር (Telebirr):** `0902411357`\n\n"
            "📌 **መጠን:** 300 ብር\n\n"
            "✅ ክፍያውን እንደፈጸሙ **የደረሰኙን ፎቶ (Screenshot)** ወይም **የትራንዛክሽን ቁጥሩን (Ref No)** እዚሁ ላይ ይላኩ።"
        )
        bot.send_message(call.message.chat.id, payment_text, parse_mode="Markdown")

    elif call.data == "vip_info":
        info_text = (
            "🌟 **የVIP ቻናል ጥቅሞች**\n\n"
            "✔️ ልዩ እና ወቅታዊ መረጃዎችን በየቀኑ ያገኛሉ\n"
            "✔️ 24 ሰዓት ቀጥታ ድጋፍ\n"
            "✔️ ልዩ ትምህርቶች እና ፋይሎች"
        )
        bot.send_message(call.message.chat.id, info_text, parse_mode="Markdown")

    # አድሚን ክፍያውን ሲያጸድቅ ወይም ውድቅ ሲያደርግ
    elif call.data.startswith("approve_"):
        user_id = int(call.data.split("_")[1])
        try:
            # ለአንድ ሰው ብቻ የሚያገለግል የVIP ቻናል ሊንክ መፍጠር
            invite = bot.create_chat_invite_link(VIP_CHANNEL_ID, member_limit=1)
            bot.send_message(
                user_id,
                f"🎉 እንኳን ደስ አለዎት! ክፍያዎ ተረጋግጧል።\n\n"
                f"ወደ VIP ቻናሉ ለመግባት ይህን ሊንክ ይጫኑ (ለ1 ጊዜ ብቻ የሚያገለግል)፦\n{invite.invite_link}"
            )
            if call.message.photo:
                bot.edit_message_caption(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    caption=call.message.caption + "\n\n✅ **ጸድቋል (Approved)**"
                )
            else:
                bot.edit_message_text(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=call.message.text + "\n\n✅ **ጸድቋል (Approved)**"
                )
        except Exception as e:
            bot.send_message(ADMIN_ID, f"ሊንክ መፍጠር አልተቻለም (ቦቱ በቻናሉ ውስጥ Admin መሆኑን ያረጋግጡ)፦ {e}")

    elif call.data.startswith("reject_"):
        user_id = int(call.data.split("_")[1])
        bot.send_message(user_id, "❌ ይቅርታ፣ የላኩት የክፍያ መረጃ ትክክል አይደለም። እባክዎ ትክክለኛውን ደረሰኝ እንደገና ይላኩ።")
        if call.message.photo:
            bot.edit_message_caption(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                caption=call.message.caption + "\n\n❌ **ውድቅ ተደርጓል (Rejected)**"
            )
        else:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=call.message.text + "\n\n❌ **ውድቅ ተደርጓል (Rejected)**"
            )

# 3. ተጠቃሚው ፎቶ (ደረሰኝ) ሲልክ ወደ አድሚን ማስተላለፍ
@bot.message_handler(content_types=['photo'])
def handle_receipt_photo(message):
    user = message.from_user
    bot.reply_to(message, "⏳ የክፍያ ደረሰኝዎ ደርሶናል። አድሚኑ እንዳረጋገጠው የVIP ሊንክ ይላክልዎታል።")

    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("✅ አጽድቅ (Approve)", callback_data=f"approve_{user.id}"),
        InlineKeyboardButton("❌ ውድቅ አድርግ (Reject)", callback_data=f"reject_{user.id}")
    )

    caption = (
        f"📩 **አዲስ የክፍያ ደረሰኝ (ፎቶ)**\n\n"
        f"👤 ስም፦ {user.first_name}\n"
        f"🆔 User ID: `{user.id}`\n"
        f"🔗 Username: @{user.username if user.username else 'የለውም'}"
    )
    bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=caption, parse_mode="Markdown", reply_markup=markup)

# 4. ተጠቃሚው የቴሌብር ደረሰኝ ጽሑፍ ወይም Ref No ሲልክ ወደ አድሚን ማስተላለፍ
@bot.message_handler(func=lambda message: True)
def handle_receipt_text(message):
    user = message.from_user
    bot.reply_to(message, "⏳ የክፍያ መረጃዎ ደርሶናል። አድሚኑ እንዳረጋገጠው የVIP ሊንክ ይላክልዎታል።")

    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("✅ አጽድቅ (Approve)", callback_data=f"approve_{user.id}"),
        InlineKeyboardButton("❌ ውድቅ አድርግ (Reject)", callback_data=f"reject_{user.id}")
    )

    text_msg = (
        f"📩 **አዲስ የክፍያ መረጃ (ጽሑፍ)**\n\n"
        f"👤 ስም፦ {user.first_name}\n"
        f"🆔 User ID: `{user.id}`\n"
        f"🔗 Username: @{user.username if user.username else 'የለውም'}\n\n"
        f"📝 **የተላከ መልዕክት፦**\n{message.text}"
    )
    bot.send_message(ADMIN_ID, text_msg, parse_mode="Markdown", reply_markup=markup)

# ቦቱን ማስጀመር
print("Bot is running...")
bot.infinity_polling()
