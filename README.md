# Karaoke AI (Karaoke Nongalex)
**By Fisherman's Son**

- **เปิดใช้งานบนเว็บได้ทันที (GitHub Pages):** https://fishermanson.github.io/judas.github.io/

## ฟีเจอร์หน้าเว็บ Static (`index.html`)
- **เล่นเพลงจาก YouTube (YouTube IFrame API):** ค้นหาเพลงคาราโอเกะอัตโนมัติ (รองรับเสียงพูดภาษาไทย 🎤) หรือวางลิงก์ YouTube ได้ทันที พร้อมเล่นเพลงถัดไปอัตโนมัติเมื่อจบเพลง
- **เล่นไฟล์เพลงในเครื่อง + ตัดเสียงร้อง (Vocal Cut):** เลือกไฟล์ `.mp4 / .mp3 / .webm / .mkv` จากเครื่องพร้อมโหมดตัดเสียงร้องแบบ Stereo `L - R` (Web Audio API)
- **รีโมตมือถือผ่าน QR Code (P2P WebRTC / PeerJS):** สแกน QR Code จากมือถือเพื่อสั่งคิวเพลง วางลิงก์ YouTube เล่น/หยุด และข้ามเพลงได้โดยไม่ต้องตั้งเซิร์ฟเวอร์
- **คลังเพลงฮิต & เพลงโปรด:** แยกหมวดสตริง/ลูกทุ่ง และกด ⭐ เก็บเพลงโปรดไว้ในเครื่อง (`localStorage`)

## เวอร์ชัน Desktop (`app.py` / `.exe`)
```powershell
pip install -r requirements.txt
python app.py
```
