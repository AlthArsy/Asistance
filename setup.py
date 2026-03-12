import os
import sys
import subprocess

def install_library():
    print("\n" + "="*50)
    print(" INSTALL LIBRARY ")
    print("="*50)
    libs = [
        "pygame",
        "opencv-python",
        "face_recognition",
        "SpeechRecognition",
        "pyttsx3",
        "pyaudio",
        "numpy",
    ]
    for lib in libs:
        print(f"Installing {lib}...")
        subprocess.run([sys.executable, "-m", "pip", "install", lib,
                        "--quiet", "--break-system-packages"])
    print("Semua library terinstall!")

def foto_wajah():
    print("\n" + "="*50)
    print(" DAFTAR WAJAH ")
    print("="*50)

    import cv2
    import face_recognition

    os.makedirs("wajah", exist_ok=True)

    nama = input("Masukkan nama kamu (tanpa spasi, contoh: Budi): ").strip()
    if not nama:
        print("Nama tidak boleh kosong!")
        return

    print(f"\n Membuka kamera...")
    print("Tekan SPASI untuk foto, ESC untuk batal\n")

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("Kamera tidak ditemukan!")
        return

    foto_diambil = False
    while True:
        ret, frame = cam.read()
        if not ret:
            break

        # Deteksi wajah live
        kecil = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)
        rgb   = cv2.cvtColor(kecil, cv2.COLOR_BGR2RGB)
        locs  = face_recognition.face_locations(rgb)

        # Kotak wajah
        for (top, right, bottom, left) in locs:
            top    *= 4; right  *= 4
            bottom *= 4; left   *= 4
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 220, 255), 2)
            cv2.putText(frame, "Wajah Terdeteksi!", (left, top-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 220, 255), 2)

        cv2.putText(frame, f"Nama: {nama}", (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "SPASI = Foto  |  ESC = Batal", (20, frame.shape[0]-20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

        cv2.imshow("Setup Wajah EMO - Tekan SPASI untuk foto", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:   # ESC
            break
        elif key == 32: # SPASI
            if locs:
                path = os.path.join("wajah", f"{nama}.jpg")
                cv2.imwrite(path, frame)
                print(f"Foto disimpan: {path}")
                foto_diambil = True
                break
            else:
                print("Wajah tidak terdeteksi, coba lagi!")

    cam.release()
    cv2.destroyAllWindows()

    if foto_diambil:
        print(f"\nPendaftaran wajah '{nama}' berhasil!")
        print("EMO akan mengenali kamu mulai sekarang.")
    else:
        print("\nPendaftaran dibatalkan.")

def test_mikrofon():
    print("\n" + "="*50)
    print(" TEST MIKROFON ")
    print("="*50)

    import speech_recognition as sr
    r = sr.Recognizer()
    print("Bicara sesuatu dalam 5 detik...")

    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source)
            audio = r.listen(source, timeout=5)
        teks = r.recognize_google(audio, language="id-ID")
        print(f"Berhasil dengar: '{teks}'")
    except Exception as e:
        print(f"Gagal: {e}")
        print("Pastikan mikrofon terpasang dan izin audio aktif di VirtualBox")

def main():
    print("\n╔══════════════════════════════════════╗")
    print("║       EMO ZEE - SETUP WIZARD       ║")
    print("╚══════════════════════════════════════╝")

    while True:
        print("\n[1] Install semua library")
        print("[2] Daftar wajah baru")
        print("[3] Test mikrofon")
        print("[4] Jalankan EMO Robot")
        print("[0] Keluar")
        print()

        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            install_library()
        elif pilih == "2":
            foto_wajah()
        elif pilih == "3":
            test_mikrofon()
        elif pilih == "4":
            print("\nMenjalankan EMO Robot...")
            os.system(f"{sys.executable} emo_robot.py")
        elif pilih == "0":
            print("Selamat tinggal!")
            break
        else:
            print("Pilihan tidak valid!")

if __name__ == "__main__":
    main()
