# BlurCamera

BlurCamera adalah project Python sederhana untuk mendeteksi gesture tangan lewat webcam. Saat gesture tertentu terbaca, tampilan kamera akan diberi efek blur secara otomatis.

## Teknologi

- Python 3.11 atau 3.12
- OpenCV untuk membaca webcam dan memberi efek blur
- MediaPipe untuk mendeteksi tangan
- NumPy untuk kebutuhan pengolahan data gambar

Disarankan menggunakan Python 3.11 atau 3.12. Untuk Python 3.13, package `mediapipe` belum selalu tersedia di semua environment.

## Instalasi

Masuk ke folder project:

```bash
cd /.../.../BlurCamera
```

Pastikan versi Python yang digunakan sudah sesuai:

```bash
python3.12 --version
```

Buat virtual environment:

```bash
python3.12 -m venv .venv
```

Aktifkan virtual environment:

```bash
source .venv/bin/activate
```

Pasang dependency:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Dependency utama project ini ada di [requirements.txt](requirements.txt):

```txt
mediapipe>=0.10.14
numpy>=1.26
```

OpenCV terpasang melalui dependency MediaPipe dan digunakan di kode dengan import:

```python
import cv2
```

Jalankan program:

```bash
python main.py
```

Untuk menghentikan program:

- Tekan `q` di window kamera.
- Jika window tidak merespons, tekan `Ctrl + C` di terminal.

## Gesture

| Gesture | Label di layar | Efek |
| --- | --- | --- |
| Telunjuk naik | `pointing: blur` | Blur biasa |
| Jari tengah | `fuck: blur` | Blur biasa |
| Telunjuk + tengah | `peace: strong blur` | Blur kuat |
| Finger heart | `love: strong blur` | Blur kuat |
| Kepalan tangan | `fist: blur off` | Blur mati |
| Gesture lain / tidak ada tangan | `normal` | Normal |

## Cara kerja

1. OpenCV membaca frame dari webcam.
2. Frame dikirim ke MediaPipe Hands.
3. MediaPipe mengembalikan 21 titik landmark untuk setiap tangan.
4. Program membaca pola jari yang terbuka atau tertutup.
5. Gesture ditentukan dari kombinasi pola jari tersebut.
6. Jika lebih dari satu tangan terdeteksi, program memilih efek blur yang paling kuat.
7. Frame diberi efek `cv2.GaussianBlur` sesuai gesture.
