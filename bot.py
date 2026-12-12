import os, random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatMemberStatus

TOKEN = os.environ.get("BOT_TOKEN")
active = {}
current_q = {}
user_map = {}

QURAN = ["﴿ أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ ﴾","﴿ إِنَّ مَعَ الْعُسْرِ يُسْرًا ﴾","﴿ وَقُل رَّبِّ زِدْنِي عِلْمًا ﴾","﴿ وَتَوَكَّلْ عَلَى اللَّهِ ۚ وَكَفَىٰ بِاللَّهِ وَكِيلًا ﴾"]
AZKAR = ["أستغفر الله وأتوب إليه","سبحان الله وبحمده سبحان الله العظيم","لا إله إلا الله وحده لا شريك له","اللهم صل على محمد"]
HADITH = ["قال ﷺ: خيركم من تعلم القرآن وعلمه","قال ﷺ: الدال على الخير كفاعله","قال ﷺ: تبسمك في وجه أخيك صدقة"]
DUA = ["اللهم إنك عفو تحب العفو فاعف عنا","ربنا آتنا في الدنيا حسنة وفي الآخرة حسنة وقنا عذاب النار"]
QUESTIONS = [
    ("كم عدد سور القرآن؟", "114"),
    ("ما أول سورة في القرآن؟", "الفاتحة"),
    ("كم عدد أركان الإسلام؟", "5"),
    ("من هو أول الخلفاء الراشدين؟", "ابو بكر"),
    ("كم عدد أبواب الجنة؟", "8"),
    ("ما أطول سورة في القرآن؟", "البقرة"),
    ("كم سنة دعا نوح قومه؟", "950"),
    ("ما أول غزوة؟", "بدر"),
]

def kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📖 قرآن", callback_data="quran"), InlineKeyboardButton("📿 ذكر", callback_data="azkar")],
        [InlineKeyboardButton("📜 حديث", callback_data="hadith"), InlineKeyboardButton("🤲 دعاء", callback_data="dua")],
        [InlineKeyboardButton("❓ سؤال", callback_data="quiz"), InlineKeyboardButton("🎮 لعبة", callback_data="game")],
        [InlineKeyboardButton("🏆 تفاعل", callback_data="top")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("هلا فيك في بوت زورو ⚔️🤲\n\nاكتب:\nتفاعل - تفاعلي - سؤال - لعبة - قرآن - ذكر - حديث - دعاء\n\nوللطرد: @فلان طرد\nولتفاعل شخص: رد على رسالته واكتب تفاعله", reply_markup=kb())

async def is_admin(update, user_id):
    m = await update.effective_chat.get_member(user_id)
    return m.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]

def get_target(update):
    if update.message.reply_to_message:
        return update.message.reply_to_message.from_user.id, update.message.reply_to_message.from_user.first_name
    if update.message.entities:
        for e in update.message.entities:
            if e.type == "text_mention" and e.user:
                return e.user.id, e.user.first_name
    return None, None

def find_name_by_mention(update, txt):
    # يدور على اسم في قائمة التفاعل من المنشن
    data = active.get(update.effective_chat.id, {})
    for name in data:
        if name in txt:
            return name
    return None

async def do_ban(update, name, uid):
    try:
        await update.effective_chat.ban_member(uid)
        await update.message.reply_text(f"تم طرد {name} بواسطة زورو ⚔️✅")
    except:
        await update.message.reply_text("ما قدرت أطرده، تأكد اني مشرف")

async def do_mute(update, name, uid):
    from datetime import datetime, timedelta, timezone
    until = datetime.now(timezone.utc) + timedelta(hours=1)
    await update.effective_chat.restrict_member(uid, permissions=None, until_date=until)
    await update.message.reply_text(f"تم كتم {name} ساعة 🔇")

async def quiz_cmd(message):
    qq, ans = random.choice(QUESTIONS)
    current_q[message.chat.id] = ans
    await message.reply_text(f"❓ سؤال:\n{qq}\n\nجاوب في الشات!")

async def game_cmd(message):
    n = random.randint(1,10)
    current_q[message.chat.id] = str(n)
    await message.reply_text("🎮 خمنت رقم من 1 لـ 10، وش هو؟")

async def top_cmd(message):
    data = active.get(message.chat.id, {})
    if not data:
        await message.reply_text("لسا ما فيه تفاعل 🏆")
        return
    top = sorted(data.items(), key=lambda x: x[1], reverse=True)[:20]
    medals = ["🥇","🥈","🥉"]
    txt = "🏆 قائمة التفاعل من 1 إلى 20 - زورو ⚔️:\n\n"
    for i,(name,count) in enumerate(top):
        m = medals[i] if i < 3 else f"{i+1}."
        txt += f"{m} {name} - {count} رسالة\n"
    await message.reply_text(txt)

async def show_user_top(message, name):
    data = active.get(message.chat.id, {})
    count = data.get(name, 0)
    s = sorted(data.items(), key=lambda x: x[1], reverse=True)
    rank = next((i+1 for i,(n,c) in enumerate(s) if n==name), 0)
    if count == 0:
        await message.reply_text(f"😅 {name} ما عنده تفاعل للحين")
        return
    await message.reply_text(f"📊 تفاعل {name}:\n\nرسائله: {count}\nترتيبه: {rank} من {len(data)}")

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "quran":
        await q.message.reply_text(random.choice(QURAN))
    elif q.data == "azkar":
        await q.message.reply_text("📿 " + random.choice(AZKAR))
    elif q.data == "hadith":
        await q.message.reply_text("📜 " + random.choice(HADITH))
    elif q.data == "dua":
        await q.message.reply_text("🤲 " + random.choice(DUA))
    elif q.data == "top":
        await top_cmd(q.message)
    elif q.data == "quiz":
        await quiz_cmd(q.message)
    elif q.data == "game":
        await game_cmd(q.message)

async def count_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    chat = update.effective_chat.id
    name = update.effective_user.first_name
    active.setdefault(chat, {})
    active[chat][name] = active[chat].get(name, 0) + 1
    txt = update.message.text.strip()
    low = txt.lower()

    # طرد / حظر
    if "طرد" in low or "حظر" in low or "اطرد" in low or "احظر" in low:
        if not await is_admin(update, update.effective_user.id):
            await update.message.reply_text("هذا للمشرفين بس ❌")
            return
        uid, tname = get_target(update)
        if uid:
            await do_ban(update, tname, uid)
            return
        await update.message.reply_text("منشن الشخص صح - اضغط على اسمه لين يصير أزرق بعدين اكتب طرد")
        return

    # كتم
    if "كتم" in low or "اكتم" in low:
        if not await is_admin(update, update.effective_user.id):
            return
        uid, tname = get_target(update)
        if uid:
            await do_mute(update, tname, uid)
            return

    # تفاعل شخص ثاني - بالمنشن او بالرد
    if "تفاعله" in low or "تفاعلها" in low:
        # 1- بالرد على رسالته
        if update.message.reply_to_message:
            tname = update.message.reply_to_message.from_user.first_name
            await show_user_top(update.message, tname)
            return
        # 2- بالمنشن باسمه
        found = find_name_by_mention(update, txt)
        if found:
            await show_user_top(update.message, found)
            return
        await update.message.reply_text("منشن الشخص او رد على رسالته واكتب تفاعله")
        return

    # تفاعل
    if txt in ["تفاعل", "قايمه", "قائمة", "المتفاعلين"]:
        await top_cmd(update.message)
        return
    if txt in ["تفاعلي", "نقاطي"]:
        await show_user_top(update.message, name)
        return
    if txt in ["سؤال", "سوال"]:
        await quiz_cmd(update.message)
        return
    if txt in ["لعبة"]:
        await game_cmd(update.message)
        return
    if txt in ["قرآن", "قران"]:
        await update.message.reply_text(random.choice(QURAN))
        return
    if txt in ["ذكر", "اذكار", "أذكار"]:
        await update.message.reply_text("📿 " + random.choice(AZKAR))
        return
    if txt in ["حديث"]:
        await update.message.reply_text("📜 " + random.choice(HADITH))
        return
    if txt in ["دعاء"]:
        await update.message.reply_text("🤲 " + random.choice(DUA))
        return

    ans = current_q.get(chat)
    if ans and txt == ans:
        await update.message.reply_text(f"صح عليك {name}! 🎉")
        current_q.pop(chat, None)

async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        if member.id == context.bot.id:
            await update.message.reply_text("هلا فيكم! أنا زورو ⚔️🤲\nاكتب: تفاعل - سؤال - لعبة - قرآن", reply_markup=kb())
        else:
            await update.message.reply_text(f"نورت القروب {member.first_name} 👋")

async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, count_msg))
    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
