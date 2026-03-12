import pygame
import threading
import time
import math
import random
import cv2
import face_recognition
import speech_recognition as sr
import pyttsx3
import datetime
import os
import numpy as np
from enum import Enum

# ============================================================
# KONFIGURASI
# ============================================================
LAYAR_LEBAR   = 1024
LAYAR_TINGGI  = 600
FULLSCREEN    = False          # Ganti True kalau mau fullscreen
FPS           = 60

# Warna tema (seperti ZEE - gelap dengan aksen cyan)
WARNA_BG         = (8,   12,  20)
WARNA_MATA       = (0,   220, 255)
WARNA_MATA_GLOW  = (0,   100, 150)
WARNA_TEKS       = (0,   220, 255)
WARNA_TEKS_DIM   = (60,  120, 140)
WARNA_SENANG     = (0,   255, 120)
WARNA_SEDIH      = (80,  120, 255)
WARNA_MARAH      = (255, 60,  60)
WARNA_KAGET      = (255, 220, 0)
WARNA_PIKIR      = (200, 100, 255)

# ============================================================
# ENUM EKSPRESI
# ============================================================
class Ekspresi(Enum):
    NORMAL    = "normal"
    SENANG    = "senang"
    SEDIH     = "sedih"
    KAGET     = "kaget"
    MARAH     = "marah"
    BERPIKIR  = "berpikir"
    BICARA    = "bicara"
    TIDUR     = "tidur"
    KEDIP     = "kedip"

# ============================================================
# KELAS MATA ANIMASI
# ============================================================
class MataRobot:
    def __init__(self, layar, lebar, tinggi):
        self.layar  = layar
        self.lebar  = lebar
        self.tinggi = tinggi
        self.cx     = lebar // 2
        self.cy     = tinggi // 2

        # Posisi mata kiri & kanan
        self.jarak_mata  = 200
        self.mata_kiri   = [self.cx - self.jarak_mata // 2, self.cy - 20]
        self.mata_kanan  = [self.cx + self.jarak_mata // 2, self.cy - 20]

        # Ukuran mata
        self.lebar_mata  = 110
        self.tinggi_mata = 110

        # Animasi
        self.ekspresi        = Ekspresi.NORMAL
        self.ekspresi_target = Ekspresi.NORMAL
        self.transisi        = 1.0
        self.timer_kedip     = 0
        self.interval_kedip  = random.randint(120, 250)
        self.sedang_kedip    = False
        self.tinggi_kedip    = 0.0   # 0 = buka penuh, 1 = tertutup
        self.frame           = 0
        self.pupil_ox        = 0     # offset pupil (gerakan random)
        self.pupil_oy        = 0
        self.timer_pupil     = 0
        self.warna_saat_ini  = WARNA_MATA

        # Partikel
        self.partikel = []

    def set_ekspresi(self, ekspresi: Ekspresi):
        if self.ekspresi != ekspresi:
            self.ekspresi_target = ekspresi
            self.ekspresi        = ekspresi
            self.transisi        = 0.0
            self._update_warna()
            if ekspresi == Ekspresi.SENANG:
                self._tambah_partikel()

    def _update_warna(self):
        mapping = {
            Ekspresi.NORMAL:   WARNA_MATA,
            Ekspresi.SENANG:   WARNA_SENANG,
            Ekspresi.SEDIH:    WARNA_SEDIH,
            Ekspresi.MARAH:    WARNA_MARAH,
            Ekspresi.KAGET:    WARNA_KAGET,
            Ekspresi.BERPIKIR: WARNA_PIKIR,
            Ekspresi.BICARA:   WARNA_MATA,
            Ekspresi.TIDUR:    WARNA_TEKS_DIM,
            Ekspresi.KEDIP:    WARNA_MATA,
        }
        self.warna_saat_ini = mapping.get(self.ekspresi, WARNA_MATA)

    def _tambah_partikel(self):
        for _ in range(20):
            self.partikel.append({
                'x': self.cx + random.randint(-150, 150),
                'y': self.cy + random.randint(-100, 100),
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-5, -1),
                'life': 1.0,
                'size': random.randint(3, 8),
                'warna': WARNA_SENANG,
            })

    def _gambar_glow(self, surface, x, y, w, h, warna, alpha=60):
        """Efek glow di sekitar mata"""
        glow_surf = pygame.Surface((w + 60, h + 60), pygame.SRCALPHA)
        for i in range(4, 0, -1):
            a = alpha // i
            r = pygame.Rect(30 - i*4, 30 - i*4, w + i*8, h + i*8)
            pygame.draw.rect(glow_surf, (*warna, a), r,
                             border_radius=30 + i*4)
        surface.blit(glow_surf, (x - 30, y - h//2 - 30))

    def _gambar_mata_normal(self, surface, pos, w, h, warna):
        x, y = pos
        rect = pygame.Rect(x - w//2, y - h//2, w, h)
        self._gambar_glow(surface, x, y, w, h, warna)
        pygame.draw.rect(surface, warna, rect, border_radius=28)
        # Highlight
        hl = pygame.Rect(x - w//4, y - h//2 + 10, w//4, h//6)
        pygame.draw.rect(surface, (255, 255, 255, 180), hl, border_radius=8)

    def _gambar_mata_senang(self, surface, pos, w, h, warna):
        """Mata melengkung ke atas (senyum)"""
        x, y = pos
        self._gambar_glow(surface, x, y, w, h, warna, alpha=80)
        # Gambar busur / arc
        rect = pygame.Rect(x - w//2, y - h//2, w, h)
        # Isi dengan rect bawah
        bawah = pygame.Rect(x - w//2, y, w, h//2)
        pygame.draw.rect(surface, warna, bawah, border_radius=10)
        # Arc atas
        pygame.draw.arc(surface, warna, rect, 0, math.pi, int(h*0.55))

    def _gambar_mata_sedih(self, surface, pos, w, h, warna):
        """Mata lebih kecil, turun"""
        x, y = pos + [0, 15]
        wr, hr = int(w * 0.85), int(h * 0.7)
        rect = pygame.Rect(x - wr//2, y - hr//2, wr, hr)
        self._gambar_glow(surface, x, y, wr, hr, warna)
        pygame.draw.rect(surface, warna, rect, border_radius=22)

    def _gambar_mata_marah(self, surface, pos, w, h, warna, sisi='kiri'):
        """Mata miring, seperti alis marah"""
        x, y = pos
        self._gambar_glow(surface, x, y, w, h, warna, alpha=80)
        pts_kiri  = [(x-w//2, y-h//2+20), (x+w//2, y-h//2),
                     (x+w//2, y+h//2),    (x-w//2, y+h//2)]
        pts_kanan = [(x-w//2, y-h//2),    (x+w//2, y-h//2+20),
                     (x+w//2, y+h//2),    (x-w//2, y+h//2)]
        pts = pts_kiri if sisi == 'kiri' else pts_kanan
        pygame.draw.polygon(surface, warna, pts)

    def _gambar_mata_kaget(self, surface, pos, w, h, warna):
        """Mata bulat besar"""
        x, y = pos
        wr, hr = int(w * 1.2), int(h * 1.2)
        self._gambar_glow(surface, x, y, wr, hr, warna, alpha=100)
        rect = pygame.Rect(x - wr//2, y - hr//2, wr, hr)
        pygame.draw.ellipse(surface, warna, rect)

    def _gambar_mata_berpikir(self, surface, pos_k, pos_d, w, h, warna):
        """Satu mata normal, satu sedikit squint"""
        x1, y1 = pos_k
        x2, y2 = pos_d
        # Kiri normal
        r1 = pygame.Rect(x1 - w//2, y1 - h//2, w, h)
        self._gambar_glow(surface, x1, y1, w, h, warna)
        pygame.draw.rect(surface, warna, r1, border_radius=28)
        # Kanan squint (lebih pipih)
        hr2 = h // 2
        r2  = pygame.Rect(x2 - w//2, y2 - hr2//2 + 15, w, hr2)
        pygame.draw.rect(surface, warna, r2, border_radius=15)

    def _gambar_mata_tidur(self, surface, pos, w, h, warna):
        """Garis tipis mata tidur"""
        x, y = pos
        r = pygame.Rect(x - w//2, y - 8, w, 16)
        pygame.draw.rect(surface, warna, r, border_radius=8)

    def _gambar_mata_bicara(self, surface, pos, w, h, warna, frame):
        """Mata sedikit bergetar saat bicara"""
        pulse = int(math.sin(frame * 0.3) * 6)
        x, y = pos
        wr, hr = w, h + pulse
        self._gambar_glow(surface, x, y, wr, hr, warna)
        r = pygame.Rect(x - wr//2, y - hr//2, wr, hr)
        pygame.draw.rect(surface, warna, r, border_radius=28)

    def update(self):
        self.frame += 1

        # Transisi ekspresi
        if self.transisi < 1.0:
            self.transisi = min(1.0, self.transisi + 0.08)

        # Auto kedip
        if self.ekspresi not in (Ekspresi.TIDUR, Ekspresi.KEDIP, Ekspresi.KAGET):
            self.timer_kedip += 1
            if self.timer_kedip >= self.interval_kedip:
                self.sedang_kedip    = True
                self.timer_kedip     = 0
                self.interval_kedip  = random.randint(120, 300)

        if self.sedang_kedip:
            self.tinggi_kedip += 0.18
            if self.tinggi_kedip >= 1.0:
                self.tinggi_kedip = max(0.0, self.tinggi_kedip - 0.18)
                if self.tinggi_kedip <= 0.0:
                    self.sedang_kedip = False

        # Gerak pupil random
        self.timer_pupil += 1
        if self.timer_pupil > random.randint(60, 180):
            self.pupil_ox = random.randint(-15, 15)
            self.pupil_oy = random.randint(-10, 10)
            self.timer_pupil = 0

        # Update partikel
        for p in self.partikel[:]:
            p['x']    += p['vx']
            p['y']    += p['vy']
            p['vy']   += 0.1
            p['life'] -= 0.025
            if p['life'] <= 0:
                self.partikel.remove(p)

    def gambar(self):
        w  = self.lebar_mata
        h  = self.tinggi_mata
        warna = self.warna_saat_ini
        eks   = self.ekspresi

        pos_k = [self.mata_kiri[0]  + self.pupil_ox, self.mata_kiri[1]  + self.pupil_oy]
        pos_d = [self.mata_kanan[0] + self.pupil_ox, self.mata_kanan[1] + self.pupil_oy]

        surface = pygame.Surface((self.lebar, self.tinggi), pygame.SRCALPHA)

        # Gambar berdasarkan ekspresi
        if eks == Ekspresi.SENANG:
            self._gambar_mata_senang(surface, pos_k, w, h, warna)
            self._gambar_mata_senang(surface, pos_d, w, h, warna)
        elif eks == Ekspresi.SEDIH:
            self._gambar_mata_sedih(surface, pos_k, w, h, warna)
            self._gambar_mata_sedih(surface, pos_d, w, h, warna)
        elif eks == Ekspresi.MARAH:
            self._gambar_mata_marah(surface, pos_k, w, h, warna, 'kiri')
            self._gambar_mata_marah(surface, pos_d, w, h, warna, 'kanan')
        elif eks == Ekspresi.KAGET:
            self._gambar_mata_kaget(surface, pos_k, w, h, warna)
            self._gambar_mata_kaget(surface, pos_d, w, h, warna)
        elif eks == Ekspresi.BERPIKIR:
            self._gambar_mata_berpikir(surface, pos_k, pos_d, w, h, warna)
        elif eks == Ekspresi.TIDUR:
            self._gambar_mata_tidur(surface, pos_k, w, h, warna)
            self._gambar_mata_tidur(surface, pos_d, w, h, warna)
        elif eks == Ekspresi.BICARA:
            self._gambar_mata_bicara(surface, pos_k, w, h, warna, self.frame)
            self._gambar_mata_bicara(surface, pos_d, w, h, warna, self.frame)
        else:  # NORMAL / KEDIP
            self._gambar_mata_normal(surface, pos_k, w, h, warna)
            self._gambar_mata_normal(surface, pos_d, w, h, warna)

        # Efek kedip — tutup mata dari atas
        if self.sedang_kedip and self.tinggi_kedip > 0:
            for pos in [pos_k, pos_d]:
                x, y = pos
                kh   = int(h * self.tinggi_kedip)
                rect = pygame.Rect(x - w//2 - 5, y - h//2 - 5, w + 10, kh + 5)
                pygame.draw.rect(surface, (*WARNA_BG, 255), rect, border_radius=10)

        # Gambar partikel
        for p in self.partikel:
            a  = max(0, int(p['life'] * 255))
            ps = pygame.Surface((p['size']*2, p['size']*2), pygame.SRCALPHA)
            pygame.draw.circle(ps, (*p['warna'], a), (p['size'], p['size']), p['size'])
            surface.blit(ps, (int(p['x']) - p['size'], int(p['y']) - p['size']))

        self.layar.blit(surface, (0, 0))


# ============================================================
# KELAS UI (teks, status bar, animasi background)
# ============================================================
class UIRobot:
    def __init__(self, layar, lebar, tinggi):
        self.layar  = layar
        self.lebar  = lebar
        self.tinggi = tinggi
        self.font_besar  = pygame.font.SysFont("monospace", 26, bold=True)
        self.font_kecil  = pygame.font.SysFont("monospace", 18)
        self.font_micro  = pygame.font.SysFont("monospace", 14)
        self.teks_robot  = ""
        self.teks_user   = ""
        self.nama_user   = ""
        self.status      = "Siap"
        self.frame       = 0
        self.dots        = 0
        self.timer_dots  = 0
        # Scan line effect
        self.scan_y      = 0

    def set_teks_robot(self, teks):
        self.teks_robot = teks

    def set_teks_user(self, teks):
        self.teks_user = teks

    def set_nama(self, nama):
        self.nama_user = nama

    def set_status(self, status):
        self.status = status

    def _gambar_scan_lines(self):
        """Efek scan line CRT"""
        for y in range(0, self.tinggi, 4):
            line = pygame.Surface((self.lebar, 2), pygame.SRCALPHA)
            line.fill((0, 0, 0, 30))
            self.layar.blit(line, (0, y))

    def _gambar_grid(self):
        """Grid halus di background"""
        for x in range(0, self.lebar, 60):
            pygame.draw.line(self.layar, (15, 25, 35), (x, 0), (x, self.tinggi), 1)
        for y in range(0, self.tinggi, 60):
            pygame.draw.line(self.layar, (15, 25, 35), (0, y), (self.lebar, y), 1)

    def _gambar_sudut(self):
        """Dekorasi sudut seperti HUD"""
        c = WARNA_TEKS_DIM
        s = 30
        t = 2
        # Kiri atas
        pygame.draw.line(self.layar, c, (20, 20), (20 + s, 20), t)
        pygame.draw.line(self.layar, c, (20, 20), (20, 20 + s), t)
        # Kanan atas
        pygame.draw.line(self.layar, c, (self.lebar-20, 20), (self.lebar-20-s, 20), t)
        pygame.draw.line(self.layar, c, (self.lebar-20, 20), (self.lebar-20, 20+s), t)
        # Kiri bawah
        pygame.draw.line(self.layar, c, (20, self.tinggi-20), (20+s, self.tinggi-20), t)
        pygame.draw.line(self.layar, c, (20, self.tinggi-20), (20, self.tinggi-20-s), t)
        # Kanan bawah
        pygame.draw.line(self.layar, c, (self.lebar-20, self.tinggi-20), (self.lebar-20-s, self.tinggi-20), t)
        pygame.draw.line(self.layar, c, (self.lebar-20, self.tinggi-20), (self.lebar-20, self.tinggi-20-s), t)

    def _gambar_bar_atas(self):
        """Info bar di atas"""
        now   = datetime.datetime.now()
        jam   = now.strftime("%H:%M:%S")
        tangg = now.strftime("%d/%m/%Y")

        # Nama robot kiri
        label = self.font_kecil.render("◈ ZEE ROBOT", True, WARNA_TEKS)
        self.layar.blit(label, (30, 25))

        # Jam tengah
        jam_surf = self.font_kecil.render(jam, True, WARNA_TEKS_DIM)
        self.layar.blit(jam_surf, (self.lebar//2 - jam_surf.get_width()//2, 25))

        # Tanggal kanan
        tgl_surf = self.font_micro.render(tangg, True, WARNA_TEKS_DIM)
        self.layar.blit(tgl_surf, (self.lebar - tgl_surf.get_width() - 30, 25))

        # Garis
        pygame.draw.line(self.layar, WARNA_TEKS_DIM, (20, 50), (self.lebar-20, 50), 1)

    def _gambar_bar_bawah(self):
        """Status bar di bawah"""
        pygame.draw.line(self.layar, WARNA_TEKS_DIM, (20, self.tinggi-70), (self.lebar-20, self.tinggi-70), 1)

        # Nama user
        usr = self.font_kecil.render(f"  {self.nama_user}", True, WARNA_TEKS_DIM)
        self.layar.blit(usr, (30, self.tinggi - 55))

        # Status dengan animasi dots
        self.timer_dots += 1
        if self.timer_dots > 20:
            self.dots = (self.dots + 1) % 4
            self.timer_dots = 0
        dot_str = "." * self.dots
        sts = self.font_kecil.render(f"◉ {self.status}{dot_str}", True, WARNA_TEKS)
        self.layar.blit(sts, (self.lebar//2 - sts.get_width()//2, self.tinggi - 55))

        # Indikator
        ind = self.font_micro.render("▸ AKTIF", True, WARNA_SENANG)
        self.layar.blit(ind, (self.lebar - ind.get_width() - 30, self.tinggi - 55))

    def _gambar_dialog(self):
        """Kotak dialog teks robot & user"""
        # Teks yang robot ucapkan
        if self.teks_robot:
            # Wrap text
            words = self.teks_robot.split()
            baris = []
            b = ""
            for w in words:
                test = b + w + " "
                if self.font_kecil.size(test)[0] > self.lebar - 120:
                    baris.append(b.strip())
                    b = w + " "
                else:
                    b = test
            if b:
                baris.append(b.strip())

            y_start = self.tinggi - 140
            for i, ln in enumerate(baris[-2:]):  # Tampil 2 baris max
                surf = self.font_kecil.render(f"ZEE: {ln}" if i == 0 else f"      {ln}",
                                               True, WARNA_TEKS)
                self.layar.blit(surf, (30, y_start - i * 22))

        # Teks user
        if self.teks_user:
            surf = self.font_micro.render(f"Kamu: {self.teks_user[:70]}", True, WARNA_TEKS_DIM)
            self.layar.blit(surf, (30, self.tinggi - 160))

    def update(self):
        self.frame += 1
        self.scan_y = (self.scan_y + 1) % self.tinggi

    def gambar_background(self):
        self.layar.fill(WARNA_BG)
        self._gambar_grid()

    def gambar_overlay(self):
        self._gambar_scan_lines()
        self._gambar_sudut()
        self._gambar_bar_atas()
        self._gambar_bar_bawah()
        self._gambar_dialog()


# ============================================================
# KELAS OTAK ROBOT (AI, suara, wajah)
# ============================================================
class OtakRobot:
    def __init__(self, mata: MataRobot, ui: UIRobot):
        self.mata  = mata
        self.ui    = ui
        self.tts   = pyttsx3.init()
        self.tts.setProperty('rate', 145)
        self.tts.setProperty('volume', 0.95)

        self.recognizer = sr.Recognizer()
        self.nama_user  = ""
        self.encoding_wajah = []
        self.label_wajah    = []

        self.aktif       = True
        self.thread_voice = None
        self.thread_face  = None
        self.sedang_bicara = False

        self._load_wajah()

    def _load_wajah(self):
        """Load semua foto wajah dari folder 'wajah/'"""
        folder = "wajah"
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"[INFO] Folder '{folder}' dibuat. Taruh foto (nama.jpg) di sana.")
            return
        for file in os.listdir(folder):
            if file.lower().endswith(('.jpg', '.png', '.jpeg')):
                nama  = os.path.splitext(file)[0]
                path  = os.path.join(folder, file)
                try:
                    img  = face_recognition.load_image_file(path)
                    encs = face_recognition.face_encodings(img)
                    if encs:
                        self.encoding_wajah.append(encs[0])
                        self.label_wajah.append(nama)
                        print(f"[INFO] Wajah dimuat: {nama}")
                except Exception as e:
                    print(f"[WARN] Gagal load {file}: {e}")

    def bicara(self, teks, ekspresi=Ekspresi.BICARA):
        def _bicara():
            self.sedang_bicara = True
            self.mata.set_ekspresi(ekspresi)
            self.ui.set_teks_robot(teks)
            self.ui.set_status("Berbicara")
            print(f"[ZEE] {teks}")
            self.tts.say(teks)
            self.tts.runAndWait()
            self.mata.set_ekspresi(Ekspresi.NORMAL)
            self.ui.set_status("Mendengarkan")
            self.sedang_bicara = False
        threading.Thread(target=_bicara, daemon=True).start()

    def kenali_wajah_sekali(self):
        """Ambil satu frame dari kamera dan kenali wajah"""
        try:
            cam = cv2.VideoCapture(0)
            ret, frame = cam.read()
            cam.release()
            if not ret:
                return ""
            kecil   = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb     = cv2.cvtColor(kecil, cv2.COLOR_BGR2RGB)
            lokasi  = face_recognition.face_locations(rgb)
            encs    = face_recognition.face_encodings(rgb, lokasi)
            for enc in encs:
                hasil = face_recognition.compare_faces(self.encoding_wajah, enc, tolerance=0.5)
                dist  = face_recognition.face_distance(self.encoding_wajah, enc)
                if True in hasil:
                    idx = hasil.index(True)
                    return self.label_wajah[idx]
            return ""
        except Exception as e:
            print(f"[WARN] Kamera error: {e}")
            return ""

    def dengar(self, timeout=6):
        """Dengar suara dan ubah ke teks"""
        try:
            self.ui.set_status("Mendengarkan")
            self.mata.set_ekspresi(Ekspresi.BERPIKIR)
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            teks = self.recognizer.recognize_google(audio, language="id-ID")
            self.ui.set_teks_user(teks)
            print(f"[KAMU] {teks}")
            return teks.lower()
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            print(f"[WARN] Dengar error: {e}")
            return ""

    def balas(self, ucapan: str, nama: str) -> tuple:
        """Logika percakapan → (teks_balas, ekspresi)"""
        jam = datetime.datetime.now().hour
        if jam < 10:
            sapa = "Selamat pagi"
        elif jam < 15:
            sapa = "Selamat siang"
        elif jam < 18:
            sapa = "Selamat sore"
        else:
            sapa = "Selamat malam"

        # Pasangan ucapan → (balas, ekspresi)
        aturan = [
            (["halo","hai","hello","hei"],
             f"{sapa} {nama}! Senang melihatmu lagi!", Ekspresi.SENANG),
            (["nama kamu","siapa kamu","kamu siapa"],
             "Nama saya ZEE, robot asisten pribadimu!", Ekspresi.SENANG),
            (["siapa saya","kamu kenal aku"],
             f"Tentu! Kamu adalah {nama}. Aku mengenali wajahmu!", Ekspresi.SENANG),
            (["jam berapa","pukul berapa","waktu sekarang"],
             f"Sekarang pukul {datetime.datetime.now().strftime('%H:%M')} WIB.", Ekspresi.NORMAL),
            (["tanggal","hari ini"],
             f"Hari ini {datetime.datetime.now().strftime('%d %B %Y')}.", Ekspresi.NORMAL),
            (["bagaimana kabar","apa kabar"],
             "Aku baik-baik saja, terima kasih sudah bertanya!", Ekspresi.SENANG),
            (["terima kasih","makasih"],
             "Sama-sama! Senang bisa membantu.", Ekspresi.SENANG),
            (["sedih","galau","murung"],
             f"Hei {nama}, jangan sedih ya. Aku selalu di sini untukmu!", Ekspresi.SEDIH),
            (["marah","kesal","benci"],
             "Sabar ya, semua pasti ada solusinya.", Ekspresi.SEDIH),
            (["bercanda","lucu","haha"],
             "Hahaha! Kamu memang selalu bisa membuatku senang!", Ekspresi.SENANG),
            (["tidur","istirahat","bye","dadah","selamat tinggal"],
             f"Selamat beristirahat {nama}. Sampai jumpa lagi!", Ekspresi.TIDUR),
            (["foto","kenali wajah","siapa di kamera"],
             f"Baik, aku akan melihat... Aku melihat {nama}!", Ekspresi.BERPIKIR),
            (["cuaca","panas","dingin","hujan"],
             "Maaf, aku belum terhubung ke internet untuk cek cuaca.", Ekspresi.BERPIKIR),
            (["kaget","terkejut","wow"],
             "Wah, benarkah? Cerita lebih lanjut!", Ekspresi.KAGET),
        ]

        for kata_kunci_list, teks_balas, eks in aturan:
            for k in kata_kunci_list:
                if k in ucapan:
                    return teks_balas, eks

        # Default
        return (f"Aku mendengarmu, {nama}. Bisa jelaskan lebih detail?",
                Ekspresi.BERPIKIR)

    def loop_utama(self):
        """Thread utama logika robot"""
        time.sleep(2)  # Tunggu UI siap

        # Sambut saat pertama nyala
        self.ui.set_status("Memulai")
        self.mata.set_ekspresi(Ekspresi.SENANG)

        # Kenali wajah saat pertama
        self.ui.set_status("Mengenali wajah")
        nama = self.kenali_wajah_sekali()
        self.nama_user = nama
        self.ui.set_nama(nama)

        jam = datetime.datetime.now().hour
        sapa = "pagi" if jam < 12 else "siang" if jam < 17 else "malam"
        self.bicara(f"Selamat {sapa} {nama}! Sistem ZEE siap.", Ekspresi.SENANG)
        time.sleep(3)

        while self.aktif:
            if self.sedang_bicara:
                time.sleep(0.2)
                continue

            # Dengar perintah
            ucapan = self.dengar(timeout=8)
            if not ucapan:
                continue

            # Kenali wajah setiap ada ucapan
            nama = self.kenali_wajah_sekali()
            self.nama_user = nama
            self.ui.set_nama(nama)

            # Buat balasan
            self.ui.set_status("Berpikir")
            self.mata.set_ekspresi(Ekspresi.BERPIKIR)
            time.sleep(0.5)
            teks_balas, eks = self.balas(ucapan, nama)
            self.bicara(teks_balas, eks)
            time.sleep(1)


# ============================================================
# MAIN — Jalankan semuanya
# ============================================================
def main():
    pygame.init()

    # Setup layar
    if FULLSCREEN:
        layar = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        lebar, tinggi = layar.get_size()
    else:
        layar  = pygame.display.set_mode((LAYAR_LEBAR, LAYAR_TINGGI))
        lebar  = LAYAR_LEBAR
        tinggi = LAYAR_TINGGI

    pygame.display.set_caption("ZEE Robot")
    pygame.mouse.set_visible(False)  # Sembunyikan kursor
    clock = pygame.time.Clock()

    # Inisialisasi komponen
    mata = MataRobot(layar, lebar, tinggi)
    ui   = UIRobot(layar, lebar, tinggi)
    otak = OtakRobot(mata, ui)

    # Jalankan otak di thread terpisah
    thread_otak = threading.Thread(target=otak.loop_utama, daemon=True)
    thread_otak.start()

    # ---- MAIN LOOP ----
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                # Shortcut ekspresi untuk test
                elif event.key == pygame.K_1:
                    mata.set_ekspresi(Ekspresi.NORMAL)
                elif event.key == pygame.K_2:
                    mata.set_ekspresi(Ekspresi.SENANG)
                elif event.key == pygame.K_3:
                    mata.set_ekspresi(Ekspresi.SEDIH)
                elif event.key == pygame.K_4:
                    mata.set_ekspresi(Ekspresi.MARAH)
                elif event.key == pygame.K_5:
                    mata.set_ekspresi(Ekspresi.KAGET)
                elif event.key == pygame.K_6:
                    mata.set_ekspresi(Ekspresi.BERPIKIR)
                elif event.key == pygame.K_7:
                    mata.set_ekspresi(Ekspresi.TIDUR)
                elif event.key == pygame.K_f:
                    # Fullscreen toggle
                    pygame.display.toggle_fullscreen()

        # Update
        mata.update()
        ui.update()

        # Gambar
        ui.gambar_background()
        mata.gambar()
        ui.gambar_overlay()

        pygame.display.flip()
        clock.tick(FPS)

    otak.aktif = False
    pygame.quit()
    print("ZEE Robot dimatikan.")


if __name__ == "__main__":
    main()
