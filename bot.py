import os, random, time
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatMemberStatus

TOKEN = os.environ.get("BOT_TOKEN")
warns = {}
scores = {}
game = {}

AZKAR = ["سبحان الله وبحمده", "استغفر الله العظيم", "لا اله الا الله", "الحمد لله"]
QURAN = ["الا بذكر الله تطمئن القلوب", "ان مع العسر يسرا", "وقل ربي زدني علما"]
QUESTIONS = [
    ("من هو ملك القراصنة في ون بيس؟", "لوفي"),
    ("كم عدد اركان الاسلام؟", "5"),
    ("ما هي عاصمة السعودية؟", "الرياض"),
    ("كم عدد سور القران؟", "114"),
]

async def is_admin(update, user_id):
    try:
        m = await update.effective_chat.get_member(user_id)
        return m.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]
    except:
        return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("هلا فيك في بوت القروب\nاكتب /help عشان تشوف كل الاوامر")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "اوامر الاعضاء:\n"
        "/اذكار - اذكار\n/قران - اية\n/دعاء - دعاء\n/نكتة - نكتة\n/ايدي - معلوماتك\n"
        "/سؤال - لعبة اسئلة\n/لعبة - لعبة اسرع واحد\n/نقاطي - نقاطك\n"
        "\nاوامر المشرفين:\n"
        "/كتم - رد على رسالة الشخص\n/الغاء_كتم - رد عليه\n/حظر - رد عليه\n/الغاء_حظر - رد عليه\n/تحذير - رد عليه\n/تثبيت - رد على رسالة"
    )

async def azkar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(AZKAR))
async def quran(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(QURAN))
async def dua(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("اللهم ارزقنا راحة البال وطول العمر")
async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ليه الكمبيوتر راح للدكتور؟ عشان فيه فيروس 😂")
async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    await update.message.reply_text(f"اسمك: {u.first_name}\nايديك: {u.id}\nنقاطك: {scores.get(u.id,0)}")

# العاب
async def ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q, a = random.choice(QUESTIONS)
    game[update.effective_chat.id] = a
    await update.message.reply_text(f"سؤال: {q}\nاكتب الجواب بسرعة!")

async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    n = random.randint(1, 10)
    game[update.effective_chat.id] = str(n)
    await update.message.reply_text("لعبة: خمنت رقم من 1 الى 10، من يجيبه اول؟")

async def points(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"نقاطك: {scores.get(update.effective_user.id,0)}")

# ادارة القروب - كتم وحظر
async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.effective_user.id):
        await update.message.reply_text("هذا للمشرفين بس")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص اللي تبي تكتمه")
        return
    target = update.message.reply_to_message.from_user
    try:
        await update.effective_chat.restrict_member(target.id, permissions=None)
        await update.message.reply_text(f"تم كتم {target.first_name} 🔇")
    except:
        await update.message.reply_text("ما قدرت اكتمه، خلي البوت مشرف اول")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.effective_user.id):
        return
    if not update.message.reply_to_message:
        return
    target = update.message.reply_to_message.from_user
    from telegram import ChatPermissions
    try:
        await update.effective_chat.restrict_member(target.id, ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True))
        await update.message.reply_text(f"تم الغاء كتم {target.first_name} 🔊")
    except:
        await update.message.reply_text("ما قدرت")

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.effective_user.id):
        await update.message.reply_text("هذا للمشرفين بس")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص")
        return
    target = update.message.reply_to_message.from_user
    try:
        await update.effective_chat.ban_member(target.id)
        await update.message.reply_text(f"تم حظر {target.first_name} 🚫")
    except:
        await update.message.reply_text("ما قدرت احظره، خلي البوت مشرف")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.effective_user.id):
        return
    if not update.message.reply_to_message:
        return
    target = update.message.reply_to_message.from_user
    try:
        await update.effective_chat.unban_member(target.id)
        await update.message.reply_text(f"تم الغاء حظر {target.first_name}")
    except:
        pass

async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.effective_user.id):
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص")
        return
    target = update.message.reply_to_message.from_user
    warns[target.id] = warns.get(target.id, 0) + 1
    if warns[target.id] >= 3:
        try:
            await update.effective_chat.restrict_member(target.id, permissions=None)
            await update.message.reply_text(f"{target.first_name} وصل 3 تحذيرات وتم كتمه 🔇")
            warns[target.id] = 0
        except:
            await update.message.reply_text("ما قدرت اكتمه")
    else:
        await update.message.reply_text(f"تحذير {warns[target.id]}/3 لـ {target.first_name} ⚠️")

async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for m in update.message.new_chat_members:
        await update.message.reply_text(f"هلا والله نورت القروب يا {m.first_name} 🔥")

async def reply_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.lower()
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    # جواب اللعبة
    if chat_id in game:
        if txt.strip() == game[chat_id].lower():
            scores[user_id] = scores.get(user_id, 0) + 10
            await update.message.reply_text(f"صح عليك يا {update.effective_user.first_name} 🎉 +10 نقاط")
            del game[chat_id]
            return
    if "هلا" in txt or "السلام" in txt:
        await update.message.reply_text("هلا والله نورت 🔥")
    elif "لوفي" in txt:
        await update.message.reply_text("لوفي ملك القراصنة 🏴‍☠️")
    elif "بوت" in txt:
        await update.message.reply_text("نعم؟ اكتب /help")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("اذكار", azkar))
app.add_handler(CommandHandler("قران", quran))
app.add_handler(CommandHandler("دعاء", dua))
app.add_handler(CommandHandler("نكتة", joke))
app.add_handler(CommandHandler("ايدي", myid))
app.add_handler(CommandHandler("سؤال", ask))
app.add_handler(CommandHandler("لعبة", play))
app.add_handler(CommandHandler("نقاطي", points))
app.add_handler(CommandHandler("كتم", mute))
app.add_handler(CommandHandler("الغاء_كتم", unmute))
app.add_handler(CommandHandler("حظر", ban))
app.add_handler(CommandHandler("الغاء_حظر", unban))
app.add_handler(CommandHandler("تحذير", warn))
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_text))
print("البوت شغال...")
app.run_polling()
