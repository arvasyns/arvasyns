import yt_dlp
import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# --- KİŞİSELLEŞTİRİLMİŞ AYARLAR ---
TOKEN = "8657983048:AAGFLj6cWtXKMyucz06AxkkIm0bnXy259_0"
# Senin bilgisayarındaki özel FFmpeg yolu:
FFMPEG_PATH = r'C:\Users\sarva\Desktop\ffmpeg-8.1.1-essentials_build\ffmpeg-8.1.1-essentials_build\bin'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Selam! Pinterest İndirme Botuna Hoş Geldin.\n\n"
        "Herhangi bir Pinterest video linkini buraya gönder, senin için en yüksek kalitede hazırlayıp geri göndereyim."
    )

async def video_indir_ve_gonder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    
    # Link kontrolü
    if "pin.it" not in url and "pinterest.com" not in url:
        await update.message.reply_text("❌ Bu geçerli bir Pinterest linki değil gibi görünüyor.")
        return

    durum_mesaji = await update.message.reply_text("🔍 Video analiz ediliyor ve en yüksek kalite (HD) indiriliyor...")
    
    # Dosya adını her kullanıcı için benzersiz yapalım
    output_filename = f"video_{update.message.chat_id}.mp4"

    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'outtmpl': output_filename,
        'merge_output_format': 'mp4',
        'ffmpeg_location': FFMPEG_PATH,
        'nocheckcertificate': True,
        'quiet': True,
    }

    try:
        # İndirme işlemi
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            await asyncio.to_thread(ydl.download, [url])
        
        await durum_mesaji.edit_text("🚀 Video indirildi, şimdi sana gönderiliyor...")
        
        # Videoyu Telegram'a yükle
        with open(output_filename, 'rb') as video_file:
            await update.message.reply_video(
                video=video_file, 
                caption="✅ İşte videon hazır! En yüksek kalitede indirildi."
            )
        
        # İşlem bittikten sonra bilgisayarda yer kaplamaması için videoyu sil
        if os.path.exists(output_filename):
            os.remove(output_filename)
        
        await durum_mesaji.delete()

    except Exception as e:
        await update.message.reply_text(f"❌ Bir hata oluştu. Linkin video olduğundan emin ol.\nHata detayı: {str(e)}")
        if os.path.exists(output_filename):
            os.remove(output_filename)

def main():
    print("--- Pinterest Botu Başlatıldı ---")
    print("Bilgisayarın açık olduğu sürece telefondan botu kullanabilirsin.")
    
    app = Application.builder().token(TOKEN).build()
    
    # Komutlar ve mesaj dinleyicileri
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, video_indir_ve_gonder))
    
    # Botu çalıştır
    app.run_polling()

if __name__ == '__main__':
    main()