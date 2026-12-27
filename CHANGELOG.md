# Changelog — Karaoke AI (Karaoke Nongalex)

## [2026-12-27] — `Karaoke_Nongalex_2026-12-27.exe` & GitHub Pages Web
### Added / Updated
- อัปเดต `dist/Karaoke_Nongalex.exe` (และ `Karaoke_Nongalex_2026-12-27.exe`) ให้เป็นเวอร์ชันเดียวกับหน้าเว็บ GitHub Pages ล่าสุด (`index.html`) ผ่าน `desktop_launcher.py` (เปิดใน Edge/Chrome App Window พร้อม Autoplay)
- ฝังโลโก้ `logo.ico` ลงในไฟล์ `.exe` และแสดง `logo.png` ในหน้าต่างโปรแกรม
- ปรับ `getRoomUrl()` ใน `index.html` ให้ QR Code บน `.exe` (รันที่ `127.0.0.1`) ชี้ไปยัง `https://fishermanson.github.io/judas.github.io/?remote=...` เพื่อให้มือถือบน Wi-Fi หรือ 4G/5G สแกนควบคุมโปรแกรมบนคอมพิวเตอร์ได้ทันทีผ่าน **MQTT over WSS** (EMQX / HiveMQ failover)
- รวมปุ่ม **`⏯ เล่น/หยุด`**, **`🔁 เล่นซ้ำ`**, **`⏭ ถัดไป`**, **`🎤 ตัดเสียงร้อง (L-R)`** และคลัง **30 เพลงฮิต (สตริง / ลูกทุ่ง / เพื่อชีวิต)**
- ทดสอบ `desktop_launcher.py --self-test` และ `Karaoke_Nongalex.exe --self-test` ผ่านครบก่อนจัดเก็บ
