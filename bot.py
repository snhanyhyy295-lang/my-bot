import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatMemberStatus

TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً! أنا بوت زورو 🤖\nاكتب /help لعرض الأوامر")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/start - تشغيل\n"
        "/help - المساعدة\n"
        "/ban - حظر (رد على رسالة)\n"
        "/kick - طرد (رد على رسالة)\n"
        "/mute - كتم (رد على رسالة)\n"
        "/unmute - فك الكتم\n"
        "/ask سؤالك - اسألني\n"
        "اكتب 'زورو' وأنا أرد عليك ❤️"
    )

async def is_admin(update, user_id):
    member = await update.effective_chat.get_member(user_id)
    return member.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص عشان تحظره")
        return
    if not await is_admin(update, update.effective_user.id):
        await update.message.reply_text("لازم تكون مشرف")
        return
    target = update.message.reply_to_message.from_user
    await update.effective_chat.ban_member(target.id)
    await update.message.reply_text(f"تم حظر {target.first_name} 🚫")

async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص عشان تطرده")
        return
    if not await is_admin(update, update.effective_user.id):
        await update.message.reply_text("لازم تكون مشرف")
        return
    target = update.message.reply_to_message.from_user
    await update.effective_chat.ban_member(target.id)
    await update.effective_chat.unban_member(target.id)
    await update.message.reply_text(f"تم طرد {target.first_name} 👋")

async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص عشان تكتمه")
        return
    if not await is_admin(update, update.effective_user.id):
        await update.message.reply_text("لازم تكون مشرف")
        return
    from telegram import ChatPermissions
    target = update.message.reply_to_message.from_user
    await update.effective_chat.restrict_member(target.id, ChatPermissions(can_send_messages=False))
    await update.message.reply_text(f"تم كتم {target.first_name} 🔇")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص")
        return
    if not await is_admin(update, update.effective_user.id):
        await update.message.reply_text("لازم تكون مشرف")
        return
    from telegram import ChatPermissions
    target = update.message.reply_to_message.from_user
    await update.effective_chat.restrict_member(target.id, ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True))
    await update.message.reply_text(f"تم فك كتم {target.first_name} 🔊")

async def ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = " ".join(context.args)
    if not q:
        await update.message.reply_text("اكتب: /ask سؤالك")
        return
    await update.message.reply_text(f"سؤالك حلو! 🤔\n'{q}'\nأنا زورو، اسألني أي شي في القروب وأنا أجاوبك.")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if "زورو" in text:
        await update.message.reply_text("نعم؟ أنا هنا يا بطل! 😎")
    elif "هلا" in text or "السلام" in text:
        await update.message.reply_text("هلاااا والله نورت ❤️")
    elif "احبك" in text:
        await update.message.reply_text("وأنا أحبك أكثر ❤️")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("kick", kick))
    app.add_handler(CommandHandler("mute", mute))
    app.add_handler(CommandHandler("unmute", unmute))
    app.add_handler(CommandHandler("ask", ask))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app.run_polling()

if __name__ == "__main__":
    main()
