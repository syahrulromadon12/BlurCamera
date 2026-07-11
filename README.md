# BlurCamera

Prototype Python untuk mendeteksi gesture jari dari webcam. Ketika gesture tertentu terdeteksi, tampilan kamera diberi efek blur.

## Yang dipakai

- Python 3.11 atau 3.12
- OpenCV untuk membaca webcam dan memberi efek blur
- MediaPipe untuk mendeteksi tangan
- NumPy sebagai dependency pengolahan data gambar

Project ini tidak disarankan memakai Python 3.13 karena `mediapipe` belum selalu tersedia untuk Python 3.13.

## Install dari nol

1. Masuk ke folder project:

```bash
cd /Users/syahrul/Documents/project/BlurCamera
```

2. Pastikan Python 3.12 tersedia:

```bash
python3.12 --version
```

Contoh hasil yang benar:

```txt
Python 3.12.10
```

3. Buat virtual environment:

```bash
python3.12 -m venv .venv
```

4. Aktifkan virtual environment:

```bash
source .venv/bin/activate
```

Kalau berhasil, terminal biasanya menampilkan `(.venv)` di depan prompt.

5. Install dependency:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Dependency ada di [requirements.txt](/Users/syahrul/Documents/project/BlurCamera/requirements.txt):

```txt
mediapipe>=0.10.14
numpy>=1.26
```

OpenCV ikut terpasang lewat dependency MediaPipe. Di kode, OpenCV dipakai dengan import:

```python
import cv2
```

6. Jalankan program:

```bash
python main.py
```

7. Stop program:

- Tekan `q` di window kamera.
- Kalau tidak berhenti, tekan `Ctrl + C` di terminal.

## Gesture

| Gesture | Label di layar | Efek |
| --- | --- | --- |
| Telunjuk naik | `pointing: blur` | Blur biasa |
| Jari tengah | `fuck: blur` | Blur biasa |
| Telunjuk + tengah | `peace: strong blur` | Blur kuat |
| Love / finger heart | `love: strong blur` | Blur kuat |
| Kepalan tangan | `fist: blur off` | Blur mati |
| Gesture lain / tidak ada tangan | `normal` | Normal |

## Cara kerja singkat

1. OpenCV membaca frame dari webcam.
2. Frame dikirim ke MediaPipe Hands.
3. MediaPipe mengembalikan 21 titik landmark untuk setiap tangan.
4. Kode membaca apakah jari terbuka atau tertutup.
5. Gesture diputuskan dari pola jari.
6. Kalau lebih dari satu tangan terdeteksi, kode memilih gesture dengan blur paling kuat.
7. Frame diberi efek `cv2.GaussianBlur` sesuai gesture.
