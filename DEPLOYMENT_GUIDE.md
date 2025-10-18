# 🚀 Panduan Deployment ME-CLI Telegram Bot

## 📦 File yang Telah Dibuat

Semua file bot Telegram telah dibuat di folder `telegram-bot/` dan juga tersedia dalam file zip `me-cli-telegram-bot.zip` (23KB).

## 📋 Ringkasan Project

Bot Telegram ini adalah versi Telegram dari [me-cli](https://github.com/purplemashu/me-cli) yang memungkinkan pengguna untuk:
- Login dengan API Key dan OTP
- Mengelola multiple accounts
- Cek saldo dan info akun
- Lihat paket aktif
- Dan fitur lainnya

## 🎯 Cara Kerja Bot

### 1. Alur Login
```
User → /start → Masukkan API Key → /login → Masukkan Nomor HP 
→ Terima OTP via SMS → Masukkan OTP → Login Berhasil
```

### 2. Fitur Utama
- **Multi-account**: Bisa login dengan beberapa nomor sekaligus
- **Session Management**: Token otomatis di-refresh
- **Database**: Semua session tersimpan di SQLite
- **Docker**: Deploy mudah dengan Docker

## 📥 Cara Deploy ke VPS Ubuntu

### Opsi 1: Upload File ZIP (Paling Mudah)

1. **Download file zip dari workspace**
   - File: `me-cli-telegram-bot.zip` (23KB)

2. **Upload ke VPS menggunakan SCP**
   ```bash
   # Dari komputer lokal
   scp me-cli-telegram-bot.zip root@your-vps-ip:/root/
   ```

3. **Login ke VPS dan extract**
   ```bash
   ssh root@your-vps-ip
   cd /root
   unzip me-cli-telegram-bot.zip -d telegram-bot
   cd telegram-bot
   ```

4. **Setup konfigurasi**
   ```bash
   cp .env.example .env
   nano .env
   ```
   
   Isi dengan konfigurasi Anda:
   ```env
   TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
   BASE_API_URL=from_mecli_project
   BASE_CIAM_URL=from_mecli_project
   BASIC_AUTH=from_mecli_project
   AX_DEVICE_ID=from_mecli_project
   AX_FP=from_mecli_project
   UA=from_mecli_project
   AES_KEY_ASCII=from_mecli_project
   ```

5. **Deploy**
   ```bash
   sudo bash deploy.sh
   ```

6. **Verifikasi**
   ```bash
   docker-compose ps
   docker-compose logs -f
   ```

### Opsi 2: Upload Folder Langsung

1. **Upload folder telegram-bot ke VPS**
   ```bash
   # Dari komputer lokal
   scp -r telegram-bot/ root@your-vps-ip:/root/
   ```

2. **Login dan deploy**
   ```bash
   ssh root@your-vps-ip
   cd /root/telegram-bot
   cp .env.example .env
   nano .env  # Isi konfigurasi
   sudo bash deploy.sh
   ```

### Opsi 3: Menggunakan Git (Jika sudah di repository)

```bash
ssh root@your-vps-ip
git clone <repository-url>
cd telegram-bot
cp .env.example .env
nano .env  # Isi konfigurasi
sudo bash deploy.sh
```

## 🔑 Mendapatkan Konfigurasi

### 1. Telegram Bot Token
1. Buka [@BotFather](https://t.me/BotFather) di Telegram
2. Kirim `/newbot`
3. Ikuti instruksi
4. Copy token yang diberikan

### 2. API Key untuk User
1. Buka [@fykxt_bot](https://t.me/fykxt_bot) di Telegram
2. Kirim `/viewkey`
3. Copy API Key (ini untuk user bot, bukan untuk konfigurasi)

### 3. Konfigurasi ME-CLI
Anda perlu mendapatkan nilai-nilai ini dari project me-cli original:

```bash
# Clone me-cli project
git clone https://github.com/purplemashu/me-cli
cd me-cli

# Lihat file .env atau .env.template
cat .env.template
```

Copy nilai untuk:
- `BASE_API_URL`
- `BASE_CIAM_URL`
- `BASIC_AUTH`
- `AX_DEVICE_ID`
- `AX_FP`
- `UA`
- `AES_KEY_ASCII`

**PENTING**: Nilai-nilai ini HARUS sama dengan yang ada di me-cli project agar bot bisa berfungsi.

## 📱 Cara Menggunakan Bot

### Untuk User Pertama Kali

1. **Start Bot**
   ```
   /start
   ```
   Bot akan meminta API Key

2. **Masukkan API Key**
   - Dapatkan dari [@fykxt_bot](https://t.me/fykxt_bot) dengan perintah `/viewkey`
   - Kirim API Key ke bot

3. **Login**
   ```
   /login
   ```
   Bot akan meminta nomor HP

4. **Masukkan Nomor HP**
   - Format: 6281234567890 (harus diawali 628)
   - Bot akan mengirim OTP via SMS

5. **Masukkan OTP**
   - Masukkan 6 digit OTP yang diterima
   - Login berhasil!

6. **Gunakan Bot**
   ```
   /menu - Lihat menu utama
   /info - Lihat info akun
   /packages - Lihat paket aktif
   /accounts - Kelola akun
   ```

## 🛠 Management Commands

```bash
# Lihat logs real-time
docker-compose logs -f

# Restart bot
docker-compose restart

# Stop bot
docker-compose stop

# Start bot
docker-compose start

# Lihat status
docker-compose ps

# Update bot
git pull  # jika menggunakan git
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Backup database
cp data/users.db data/users.db.backup
```

## 🔧 Troubleshooting

### Bot tidak merespon
```bash
# Cek status
docker-compose ps

# Cek logs
docker-compose logs -f

# Restart
docker-compose restart
```

### Error "Missing required environment variables"
```bash
# Cek file .env
cat .env

# Pastikan semua variabel terisi
nano .env
```

### Error saat login
- Pastikan API Key valid (dari @fykxt_bot)
- Pastikan nomor HP format benar (628xxx)
- Pastikan OTP dimasukkan dalam 5 menit
- Cek logs: `docker-compose logs -f`

### Docker tidak terinstall
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

## 📚 Dokumentasi Lengkap

Semua dokumentasi tersedia di folder `telegram-bot/`:

1. **README.md** - Dokumentasi lengkap fitur dan penggunaan
2. **INSTALL.md** - Panduan instalasi detail step-by-step
3. **QUICK_START.md** - Panduan cepat 5 menit
4. **SUMMARY.md** - Ringkasan project dan fitur

## 🔐 Security Checklist

- [ ] File .env tidak di-commit ke git
- [ ] Gunakan strong password untuk VPS
- [ ] Enable firewall di VPS
- [ ] Regular backup database
- [ ] Update sistem secara berkala
- [ ] Monitor logs untuk aktivitas mencurigakan

## 📊 Struktur File

```
telegram-bot/
├── bot.py                 # Main bot application
├── config.py             # Configuration loader
├── database.py           # Database handler
├── requirements.txt      # Dependencies
├── Dockerfile           # Docker config
├── docker-compose.yml   # Docker Compose
├── deploy.sh           # Deployment script
├── .env.example        # Config template
├── README.md           # Full documentation
├── INSTALL.md          # Installation guide
├── QUICK_START.md      # Quick start guide
├── SUMMARY.md          # Project summary
└── utils/
    ├── api_client.py   # ME API client
    └── encryption.py   # Encryption utils
```

## ✅ Checklist Deployment

- [ ] VPS Ubuntu ready (min 1GB RAM)
- [ ] Dapatkan Telegram Bot Token dari @BotFather
- [ ] Dapatkan konfigurasi dari me-cli project
- [ ] Upload file ke VPS
- [ ] Buat file .env dan isi konfigurasi
- [ ] Jalankan deploy.sh
- [ ] Verifikasi bot berjalan (docker-compose ps)
- [ ] Test bot dengan /start
- [ ] Test login dengan nomor HP
- [ ] Setup monitoring (optional)
- [ ] Setup backup (optional)

## 🎉 Selesai!

Setelah deployment berhasil:
1. Bot akan berjalan 24/7 di VPS
2. Auto-restart jika crash
3. User bisa langsung menggunakan dengan /start
4. Database tersimpan di `data/users.db`

## 📞 Support

Jika ada masalah:
1. Cek logs: `docker-compose logs -f`
2. Baca dokumentasi di README.md dan INSTALL.md
3. Cek troubleshooting section
4. Buat issue di repository

---

**Good luck! 🚀**