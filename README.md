# 🤖 EMO ROBOT — Panduan Lengkap

## 📦 Isi File
```
emo_robot/
├── emo_robot.py   ← Program utama robot
├── setup.py       ← Wizard setup & daftar wajah
├── README.md      ← Panduan ini
└── wajah/         ← Folder foto wajah (dibuat otomatis)
    └── NamaKamu.jpg
```

---

## ⚙️ Langkah 1 — Install DietPi di VirtualBox

### Setting VirtualBox:
| Setting     | Nilai            |
|-------------|------------------|
| RAM         | 1024 MB          |
| CPU         | 2 Core           |
| Storage     | 20 GB            |
| Network     | Bridged Adapter  |
| USB         | USB 2.0 aktif    |
| Display     | 128 MB VRAM, aktifkan 3D |

### Setelah DietPi terinstall, jalankan di terminal:
```bash
apt update && apt upgrade -y
apt install python3 python3-pip cmake git espeak -y
apt install libportaudio2 portaudio19-dev libopencv-dev -y
apt install python3-opencv libatlas-base-dev -y
```

---

## ⚙️ Langkah 2 — Copy File ke DietPi

```bash
# Buat folder
mkdir ~/emo_robot
cd ~/emo_robot

# Copy file emo_robot.py dan setup.py ke folder ini
# (bisa via USB, SCP, atau ketik manual)
```

---

## ⚙️ Langkah 3 — Install Library Python

```bash
cd ~/emo_robot
python3 setup.py
# Pilih menu [1] Install semua library
```

Atau manual:
```bash
pip3 install pygame opencv-python face_recognition \
             SpeechRecognition pyttsx3 pyaudio numpy \
             --break-system-packages
```

---

## ⚙️ Langkah 4 — Daftar Wajah Kamu

```bash
python3 setup.py
# Pilih menu [2] Daftar wajah baru
# Masukkan nama → hadap kamera → tekan SPASI
```

Atau manual:
```bash
mkdir -p wajah
# Taruh foto kamu (format JPG) di folder wajah/
# Nama file = nama kamu, contoh: wajah/Budi.jpg
```

---

## 🚀 Langkah 5 — Jalankan Robot!

```bash
cd ~/emo_robot
python3 emo_robot.py
```

---

## 🎮 Shortcut Keyboard (saat robot jalan)

| Tombol | Efek                    |
|--------|-------------------------|
| `1`    | Ekspresi Normal         |
| `2`    | Ekspresi Senang 😊      |
| `3`    | Ekspresi Sedih 😢       |
| `4`    | Ekspresi Marah 😠       |
| `5`    | Ekspresi Kaget 😲       |
| `6`    | Ekspresi Berpikir 🤔    |
| `7`    | Ekspresi Tidur 😴       |
| `F`    | Toggle Fullscreen       |
| `ESC`  | Keluar                  |

---

## 💬 Contoh Percakapan dengan EMO

| Kamu bilang         | EMO akan...                    |
|---------------------|--------------------------------|
| "Halo"              | Menyapa dengan nama & senang   |
| "Siapa saya?"       | Sebut namamu dari pengenalan wajah |
| "Jam berapa?"       | Kasih tahu waktu sekarang      |
| "Apa kabar?"        | Jawab dengan ramah             |
| "Terima kasih"      | Balas sopan                    |
| "Selamat malam"     | Ekspresi tidur & ucapkan selamat malam |
| "Kamu siapa?"       | Perkenalkan dirinya sebagai EMO |

---

## 🔧 Masalah Umum & Solusi

### Kamera tidak terdeteksi di VirtualBox:
```
VirtualBox → Settings → USB → Tambah filter USB kamera
```

### Suara tidak keluar:
```
VirtualBox → Settings → Audio → Aktifkan, pilih PulseAudio
Di DietPi: apt install pulseaudio -y
```

### face_recognition gagal install:
```bash
apt install libdlib-dev -y
pip3 install dlib --break-system-packages
pip3 install face_recognition --break-system-packages
```

### Layar hitam saat jalankan pygame:
```bash
export DISPLAY=:0
python3 emo_robot.py
```

---

## 🗺️ Rencana Pengembangan

- [ ] Tambah lebih banyak topik percakapan
- [ ] Koneksi ke AI lokal (Ollama/llama)
- [ ] Ekspresi berdasarkan emosi suara
- [ ] Gerak servo kepala (Arduino)
- [ ] Layar OLED eksternal
- [ ] Mode malam otomatis

---

*EMO Robot dibuat dengan ❤️ menggunakan Python + Pygame*
