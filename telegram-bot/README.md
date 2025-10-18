# ME-CLI Telegram Bot

Bot Telegram untuk mengelola paket internet XL/Axis berdasarkan [me-cli](https://github.com/purplemashu/me-cli).

## Fitur

- ✅ Login dengan API Key dan OTP
- ✅ Multi-account support (kelola beberapa nomor)
- ✅ Lihat informasi akun (pulsa, masa aktif)
- ✅ Lihat paket aktif
- ✅ Session management otomatis
- ✅ Database SQLite untuk menyimpan session
- ✅ Docker support untuk deployment mudah

## Cara Mendapatkan API Key

1. Chat dengan bot Telegram [@fykxt_bot](https://t.me/fykxt_bot)
2. Kirim perintah `/viewkey`
3. Copy API Key yang diberikan

## Instalasi di VPS Ubuntu

### Prasyarat

- VPS Ubuntu 20.04 atau lebih baru
- Akses root atau sudo
- Koneksi internet

### Langkah Instalasi

1. **Clone repository atau upload file ke VPS**

```bash
# Jika menggunakan git
git clone <repository-url>
cd telegram-bot

# Atau upload file secara manual
```

2. **Buat file .env dari template**

```bash
cp .env.example .env
nano .env
```

3. **Isi konfigurasi di file .env**

```env
# Telegram Bot Token (dapatkan dari @BotFather)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# ME-CLI API Configuration (sama dengan me-cli project)
BASE_API_URL=base_api_url
BASE_CIAM_URL=base_ciam_url
BASIC_AUTH=basic_auth
AX_DEVICE_ID=ax_device_id
AX_FP=ax_fp
UA=user_agent
AES_KEY_ASCII=aes_key_ascii

# Database Configuration
DATABASE_PATH=./data/users.db
```

**PENTING:** Nilai untuk `BASE_API_URL`, `BASE_CIAM_URL`, `BASIC_AUTH`, `AX_DEVICE_ID`, `AX_FP`, `UA`, dan `AES_KEY_ASCII` harus sama dengan yang ada di project me-cli original. Anda bisa mendapatkannya dari file `.env` di project me-cli.

4. **Jalankan script deployment**

```bash
sudo bash deploy.sh
```

Script ini akan:
- Update sistem
- Install Docker dan Docker Compose
- Build container
- Start bot

5. **Verifikasi bot berjalan**

```bash
docker-compose ps
docker-compose logs -f
```

## Cara Membuat Bot Telegram

1. Buka Telegram dan cari [@BotFather](https://t.me/BotFather)
2. Kirim perintah `/newbot`
3. Ikuti instruksi untuk memberi nama bot
4. Copy token yang diberikan
5. Paste token ke file `.env` pada `TELEGRAM_BOT_TOKEN`

## Penggunaan Bot

### Perintah Utama

- `/start` - Mulai bot dan daftar dengan API Key
- `/login` - Login dengan nomor XL
- `/menu` - Tampilkan menu utama
- `/info` - Lihat informasi akun
- `/packages` - Lihat paket aktif
- `/accounts` - Kelola akun (switch/hapus)
- `/help` - Tampilkan bantuan
- `/cancel` - Batalkan operasi

### Flow Penggunaan

1. **Registrasi Pertama Kali**
   ```
   /start
   [Bot meminta API Key]
   [Kirim API Key Anda]
   ```

2. **Login dengan Nomor XL**
   ```
   /login
   [Bot meminta nomor HP]
   [Kirim nomor: 6281234567890]
   [Bot mengirim OTP]
   [Kirim kode OTP 6 digit]
   ```

3. **Menggunakan Bot**
   ```
   /menu - Lihat menu utama
   /info - Cek saldo dan info akun
   /packages - Lihat paket aktif
   ```

4. **Kelola Multiple Account**
   ```
   /accounts - Lihat semua akun
   [Pilih akun untuk switch]
   [Atau tambah akun baru]
   ```

## Management Commands

### Melihat Logs

```bash
docker-compose logs -f
```

### Stop Bot

```bash
docker-compose stop
```

### Start Bot

```bash
docker-compose start
```

### Restart Bot

```bash
docker-compose restart
```

### Update Bot

```bash
# Pull perubahan terbaru
git pull

# Rebuild dan restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Backup Database

```bash
# Backup database
cp data/users.db data/users.db.backup

# Atau dengan timestamp
cp data/users.db data/users.db.$(date +%Y%m%d_%H%M%S)
```

### Restore Database

```bash
cp data/users.db.backup data/users.db
docker-compose restart
```

## Troubleshooting

### Bot tidak merespon

1. Cek apakah bot berjalan:
   ```bash
   docker-compose ps
   ```

2. Cek logs untuk error:
   ```bash
   docker-compose logs -f
   ```

3. Restart bot:
   ```bash
   docker-compose restart
   ```

### Error "Missing required environment variables"

Pastikan semua variabel di file `.env` sudah diisi dengan benar.

### Error saat login

1. Pastikan API Key valid
2. Pastikan nomor HP format benar (628xxx)
3. Pastikan OTP dimasukkan dalam 5 menit
4. Cek logs untuk detail error

### Database error

```bash
# Reset database (HATI-HATI: akan menghapus semua data)
rm data/users.db
docker-compose restart
```

## Struktur File

```
telegram-bot/
├── bot.py                 # Main bot file
├── config.py             # Configuration loader
├── database.py           # Database handler
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker configuration
├── docker-compose.yml   # Docker Compose configuration
├── deploy.sh           # Deployment script
├── .env.example        # Environment variables template
├── .env                # Environment variables (create this)
├── README.md           # This file
├── utils/
│   ├── api_client.py   # ME API client
│   └── encryption.py   # Encryption utilities
└── data/
    └── users.db        # SQLite database (auto-created)
```

## Security Notes

- **JANGAN** commit file `.env` ke repository
- **JANGAN** share API Key atau Bot Token
- Gunakan firewall untuk membatasi akses ke VPS
- Backup database secara berkala
- Update sistem dan dependencies secara berkala

## Fitur yang Akan Datang

- [ ] Beli paket langsung dari bot
- [ ] Notifikasi saat paket hampir habis
- [ ] Riwayat transaksi
- [ ] Export data ke CSV
- [ ] Scheduled tasks (auto-renewal)

## Kontribusi

Kontribusi sangat diterima! Silakan buat issue atau pull request.

## Lisensi

Project ini dibuat berdasarkan [me-cli](https://github.com/purplemashu/me-cli).

## Kontak

Untuk pertanyaan atau bantuan, silakan buat issue di repository ini.

## Disclaimer

Bot ini dibuat untuk tujuan edukasi dan kemudahan pengguna. Gunakan dengan bijak dan sesuai dengan ketentuan yang berlaku.