import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "8883236836:AAHuAR6Bd3_g-E4BAto5cXgelwx6hBUgO1I"

STUDENTS_DB = {
    "34325806": {
        "password": "KGyTZHz2",
        "name": "رشاد عاتي",
        "result_image": "result.jpg",
        "cert_image": "certificate.jpg"
    }
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    keyboard = [
        [InlineKeyboardButton("📊 استخراج كشف النقاط والشهادة", callback_data="get_docs")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "أهلاً بك في خدمات مديرية التربية لولاية قسنطينة 🏫\nالرجاء اختيار الخدمة المطلوبة:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "get_docs":
        context.user_data['step'] = 'waiting_for_name'
        await query.message.reply_text("الرجاء إدخال اسم ولقب التلميذ 👤:")
        
    elif query.data.startswith("show_cert_"):
        reg_number = query.data.replace("show_cert_", "")
        if reg_number in STUDENTS_DB:
            student = STUDENTS_DB[reg_number]
            cert_path = student["cert_image"]
            
            if os.path.exists(cert_path):
                with open(cert_path, "rb") as file:
                    await query.message.reply_photo(photo=file, caption=f"📜 شهادة الطالب: {student['name']}")
            else:
                await query.message.reply_text("⚠️ عذراً، صورة الشهادة غير موجودة في المجلد.")
        else:
            await query.message.reply_text("❌ حدث خطأ في البيانات.")

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get('step')
    text = update.message.text
    
    if step == 'waiting_for_name':
        context.user_data['name'] = text
        context.user_data['step'] = 'waiting_for_reg_number'
        await update.message.reply_text("ممتاز. الآن أرسل رقم التسجيل الخاص بك 🔢:")
        
    elif step == 'waiting_for_reg_number':
        context.user_data['reg_number'] = text
        context.user_data['step'] = 'waiting_for_password'
        await update.message.reply_text("جيد. الآن أرسل كلمة المرور 🔑:")
        
    elif step == 'waiting_for_password':
        input_name = context.user_data.get('name').strip()
        input_reg = context.user_data.get('reg_number').strip()
        input_pass = text.strip()
        
        await update.message.reply_text("جاري التحقق من البيانات... ⏳")
        
        if input_reg in STUDENTS_DB:
            student = STUDENTS_DB[input_reg]
            if student["password"] == input_pass and student["name"] == input_name:
                await update.message.reply_text(f"✅ أهلاً بك يا {input_name}، بياناتك صحيحة.")
                
                res_path = student["result_image"]
                keyboard = [
                    [InlineKeyboardButton(f"📜 عرض شهادة الطالب: {input_name}", callback_data=f"show_cert_{input_reg}")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                if os.path.exists(res_path):
                    with open(res_path, "rb") as file:
                        await update.message.reply_photo(
                            photo=file, 
                            caption=f"📊 كشف النقاط الخاص بالتلميذ: {input_name}\n\nاضغط على الزر أدناه لعرض الشهادة 👇",
                            reply_markup=reply_markup
                        )
                else:
                    await update.message.reply_text("⚠️ صورة كشف النقاط (result.jpg) غير موجودة في المجلد.")
            else:
                await update.message.reply_text("❌ اسم المستخدم أو كلمة المرور غير صحيحة.")
        else:
            await update.message.reply_text("❌ رقم التسجيل غير موجود.")


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("البوت يعمل الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()

    from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "I am alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

if __name__ == "__main__":
    keep_alive()