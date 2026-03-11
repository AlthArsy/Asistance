import anthropic
import speech_recognition as sr
import pyttsx3
import subprocess
import os
import sys

client = anthropic.Anthropic(api_key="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")
engine = pyttsx3.init()
engine.setProperty('rate', 160)  # Kecepatan bicara
engine.setProperty('volume', 1.0)

recognizer = sr.Recognizer()
history = []  # Memori percakapan

# ===== DAFTAR APLIKASI =====
APPS = {
    "chrome":    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "notepad":   "notepad.exe",
    "kalkulator": "calc.exe",
    "explorer":  "explorer.exe",
    "youtube":   "https://youtube.com",
    "spotify":   "C:/Users/Public/Desktop/Spotify.lnk",
}

# ===== FUNGSI BICARA =====
def bicara(teks):
    print(f"🤖 Robot: {teks}")
    engine.say(teks)
    engine.runAndWait()

# ===== FUNGSI DENGAR =====
def dengar():
    with sr.Microphone() as source:
        print(" Mendengarkan...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=5)
            teks = recognizer.recognize_google(audio, language="id-ID")
            print(f" Kamu: {teks}")
            return teks.lower()
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""

# ===== BUKA APLIKASI =====
def buka_app(perintah):
    for nama, path in APPS.items():
        if nama in perintah:
            bicara(f"Baik, membuka {nama} sekarang!")
            if path.startswith("http"):
                import webbrowser
                webbrowser.open(path)
            else:
                subprocess.Popen(path, shell=True)
            return True
    return False

# ===== TANYA KE AI =====
def tanya_ai(pertanyaan):
    history.append({"role": "user", "content": pertanyaan})
    
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
        system="""Kamu adalah asisten robot pintar bernama Zee. 
        Jawab dalam Bahasa Indonesia, singkat dan jelas (maksimal 3 kalimat).
        Kamu bisa membantu pengguna bicara, memberi petunjuk, informasi, dan kamu harus 
        jujur tidak boleh ada kebohongan.""",
        messages=history
    )
    
    jawaban = response.content[0].text
    history.append({"role": "assistant", "content": jawaban})
    return jawaban

# ===== LOOP UTAMA =====
def main():
    bicara("Halo! Saya Zee, asisten robot Anda. Ada yang bisa saya bantu?")
    
    while True:
        perintah = dengar()
        
        if not perintah:
            continue
        
        # Perintah keluar
        if any(x in perintah for x in ["keluar", "tutup", "matikan", "exit"]):
            bicara("Sampai jumpa! Selamat tinggal.")
            break
        
        # Cek perintah buka aplikasi
        if any(x in perintah for x in ["buka", "jalankan", "aktifkan"]):
            if not buka_app(perintah):
                bicara("Maaf, aplikasi itu tidak ada dalam daftar saya.")
            continue
        
        # Tanya ke AI
        jawaban = tanya_ai(perintah)
        bicara(jawaban)

if __name__ == "__main__":
    main()
