# Karaoke AI (Karaoke Nongalex)
**By Fisherman's Son**

โปรแกรมคาราโอเกะบนเครื่อง (Flask + pywebview + yt-dlp + QR Code Remote) รองรับการค้นหา/เปิดเพลงจาก YouTube และไฟล์เพลงในโฟลเดอร์ `songs/` พร้อมสแกน QR Code จากมือถือเพื่อสั่งคิวเพลงแบบรีโมตผ่านวง LAN

## โครงสร้างไฟล์
- `app.py` — เซิร์ฟเวอร์ Flask + หน้าต่าง Desktop Player (`pywebview`)
- `templates/player.html` — หน้าจอเล่นคาราโอเกะ (Player)
- `templates/remote.html` — หน้าจอรีโมตสั่งคิวเพลงจากมือถือ (สแกน QR Code)
- `Karaoke_Nongalex.spec` — ไฟล์ตั้งค่า PyInstaller สำหรับบิ้ว `.exe`

## วิธีรันใช้งาน
```powershell
pip install -r requirements.txt
python app.py
```

## วิธีบิ้วเป็นไฟล์ `.exe`
```powershell
pyinstaller Karaoke_Nongalex.spec
```
