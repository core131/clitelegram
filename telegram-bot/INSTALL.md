# Panduan Instalasi ME-CLI Telegram Bot di VPS Ubuntu

## Persiapan

### 1. Persyaratan Sistem
- VPS Ubuntu 20.04 atau lebih baru
- Minimal 1GB RAM
- Minimal 10GB storage
- Akses root atau sudo
- Koneksi internet stabil

### 2. Mendapatkan API Key

Sebelum memulai, Anda perlu mendapatkan API Key dari me-cli:

1. Buka Telegram dan cari bot [@fykxt_bot](https://t.me/fykxt_bot)
2. Kirim perintah `/viewkey`
3. Copy API Key yang diberikan (simpan untuk nanti)

### 3. Membuat Bot Telegram

1. Buka Telegram dan cari [@BotFather](https://t.me/BotFather)
2. Kirim perintah `/newbot`
3. Berikan nama untuk bot Anda (contoh: "My ME-CLI Bot")
4. Berikan username untuk bot (harus diakhiri dengan 'bot', contoh: "my_mecli_bot")
5. Copy token yang diberikan oleh BotFather
6. Simpan token ini untuk konfigurasi nanti

### 4. Mendapatkan Konfigurasi ME-CLI

Anda perlu mendapatkan konfigurasi dari project me-cli original:

1. Clone repository me-cli:
   ```bash
   git clone https://github.com/purplemashu/me-cli
   cd me-cli
   ```

2. Lihat file `.env` atau `.env.template` untuk mendapatkan nilai:
   - `BASE_API_URL`
   - `BASE_CIAM_URL`
   - `BASIC_AUTH`
   - `AX_DEVICE_ID`
   - `AX_FP`
   - `UA`
   - `AES_KEY_ASCII`

3. Simpan nilai-nilai ini untuk konfigurasi bot

## Instalasi

### Metode 1: Instalasi Otomatis (Recommended)

1. **Login ke VPS**
   ```bash
   ssh root@your-vps-ip
   ```

2. **Upload file bot ke VPS**
   
   Anda bisa menggunakan salah satu cara berikut:
   
   **Cara A: Menggunakan Git (jika sudah di repository)**
   ```bash
   git clone <repository-url>
   cd telegram-bot
   ```
   
   **Cara B: Menggunakan SCP dari komputer lokal**
   ```bash
   # Dari komputer lokal
   scp -r telegram-bot/ root@your-vps-ip:/root/
   
   # Kemudian login ke VPS
   ssh root@your-vps-ip
   cd telegram-bot
   ```
   
   **Cara C: Menggunakan SFTP Client (FileZilla, WinSCP, dll)**
   - Connect ke VPS menggunakan SFTP
   - Upload folder telegram-bot ke /root/

3. **Buat file .env**
   ```bash
   cp .env.example .env
   nano .env
   ```

4. **Isi konfigurasi di .env**
   ```env
   # Telegram Bot Token dari BotFather
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

   # Konfigurasi dari me-cli project
   BASE_API_URL=https://api.example.com
   BASE_CIAM_URL=https://ciam.example.com
   BASIC_AUTH=your_basic_auth_here
   AX_DEVICE_ID=your_device_id_here
   AX_FP=your_fingerprint_here
   UA=your_user_agent_here
   AES_KEY_ASCII=your_aes_key_here

   # Database path (biarkan default)
   DATABASE_PATH=./data/users.db
   ```
   
   Tekan `Ctrl+X`, lalu `Y`, lalu `Enter` untuk menyimpan.

5. **Jalankan script instalasi**
   ```bash
   sudo bash deploy.sh
   ```
   
   Script akan:
   - Update sistem
   - Install Docker
   - Install Docker Compose
   - Build container
   - Start bot
   
   Proses ini memakan waktu 5-10 menit tergantung kecepatan VPS.

6. **Verifikasi instalasi**
   ```bash
   docker-compose ps
   ```
   
   Anda harus melihat container dengan status "Up".

7. **Cek logs**
   ```bash
   docker-compose logs -f
   ```
   
   Anda harus melihat pesan "Bot started..." tanpa error.

8. **Test bot**
   - Buka Telegram
   - Cari bot Anda (username yang dibuat di BotFather)
   - Kirim `/start`
   - Bot harus merespon

### Metode 2: Instalasi Manual

Jika Anda ingin lebih kontrol atau script otomatis gagal:

1. **Update sistem**
   ```bash
   apt-get update
   apt-get upgrade -y
   ```

2. **Install Docker**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sh get-docker.sh
   systemctl enable docker
   systemctl start docker
   ```

3. **Install Docker Compose**
   ```bash
   curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   chmod +x /usr/local/bin/docker-compose
   ```

4. **Verifikasi instalasi**
   ```bash
   docker --version
   docker-compose --version
   ```

5. **Setup bot**
   ```bash
   cd telegram-bot
   cp .env.example .env
   nano .env
   # Isi konfigurasi
   ```

6. **Build dan jalankan**
   ```bash
   docker-compose build
   docker-compose up -d
   ```

7. **Cek status**
   ```bash
   docker-compose ps
   docker-compose logs -f
   ```

## Post-Installation

### 1. Setup Firewall (Optional tapi Recommended)

```bash
# Install UFW
apt-get install ufw

# Allow SSH
ufw allow 22/tcp

# Enable firewall
ufw enable

# Check status
ufw status
```

### 2. Setup Auto-restart on Boot

Docker Compose sudah dikonfigurasi dengan `restart: unless-stopped`, jadi bot akan otomatis restart saat VPS reboot.

### 3. Setup Monitoring (Optional)

Buat script untuk monitoring:

```bash
nano /root/check-bot.sh
```

Isi dengan:
```bash
#!/bin/bash
cd /root/telegram-bot
if ! docker-compose ps | grep -q "Up"; then
    echo "Bot is down, restarting..."
    docker-compose restart
    echo "Bot restarted at $(date)" >> /var/log/bot-restart.log
fi
```

Buat executable:
```bash
chmod +x /root/check-bot.sh
```

Tambahkan ke crontab (cek setiap 5 menit):
```bash
crontab -e
```

Tambahkan baris:
```
*/5 * * * * /root/check-bot.sh
```

## Troubleshooting

### Bot tidak start

1. Cek logs:
   ```bash
   docker-compose logs
   ```

2. Cek konfigurasi:
   ```bash
   cat .env
   ```

3. Rebuild container:
   ```bash
   docker-compose down
   docker-compose build --no-cache
   docker-compose up -d
   ```

### Error "Missing required environment variables"

Pastikan semua variabel di `.env` sudah diisi. Cek dengan:
```bash
cat .env | grep -v "^#" | grep -v "^$"
```

### Docker command not found

Install ulang Docker:
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

### Permission denied

Jalankan dengan sudo:
```bash
sudo docker-compose up -d
```

Atau tambahkan user ke docker group:
```bash
usermod -aG docker $USER
newgrp docker
```

### Port already in use

Bot tidak menggunakan port eksternal, jadi ini seharusnya tidak terjadi. Tapi jika ada masalah, cek:
```bash
docker ps -a
```

### Out of memory

Upgrade VPS atau tambah swap:
```bash
fallocate -l 2G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' | tee -a /etc/fstab
```

## Maintenance

### Update Bot

```bash
cd telegram-bot
git pull  # jika menggunakan git
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Backup Database

```bash
# Manual backup
cp data/users.db data/users.db.backup

# Automated backup (tambahkan ke crontab)
0 2 * * * cp /root/telegram-bot/data/users.db /root/telegram-bot/data/users.db.$(date +\%Y\%m\%d)
```

### View Logs

```bash
# Real-time logs
docker-compose logs -f

# Last 100 lines
docker-compose logs --tail=100

# Logs for specific time
docker-compose logs --since 1h
```

### Restart Bot

```bash
docker-compose restart
```

### Stop Bot

```bash
docker-compose stop
```

### Start Bot

```bash
docker-compose start
```

### Remove Bot Completely

```bash
docker-compose down
rm -rf data/
```

## Security Best Practices

1. **Jangan share .env file**
2. **Gunakan strong password untuk VPS**
3. **Enable firewall**
4. **Regular updates:**
   ```bash
   apt-get update && apt-get upgrade -y
   ```
5. **Backup database secara berkala**
6. **Monitor logs untuk aktivitas mencurigakan**
7. **Gunakan SSH key authentication daripada password**

## Support

Jika mengalami masalah:
1. Cek logs: `docker-compose logs -f`
2. Cek dokumentasi di README.md
3. Buat issue di repository
4. Hubungi developer

## Kesimpulan

Setelah instalasi selesai, bot Anda siap digunakan! Pengguna bisa:
1. Start bot dengan `/start`
2. Masukkan API Key
3. Login dengan `/login`
4. Masukkan nomor HP dan OTP
5. Gunakan `/menu` untuk mengakses fitur

Selamat menggunakan ME-CLI Telegram Bot! 🎉