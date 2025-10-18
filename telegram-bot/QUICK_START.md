# Quick Start Guide - ME-CLI Telegram Bot

Panduan cepat untuk memulai menggunakan bot dalam 5 menit!

## 📋 Yang Anda Butuhkan

1. **API Key** - Dapatkan dari [@fykxt_bot](https://t.me/fykxt_bot) dengan perintah `/viewkey`
2. **Telegram Bot Token** - Buat bot baru di [@BotFather](https://t.me/BotFather)
3. **VPS Ubuntu** - Minimal 1GB RAM
4. **Konfigurasi ME-CLI** - Dari project [me-cli](https://github.com/purplemashu/me-cli)

## 🚀 Instalasi Cepat

### 1. Upload File ke VPS

```bash
# Login ke VPS
ssh root@your-vps-ip

# Upload file (dari komputer lokal)
scp -r telegram-bot/ root@your-vps-ip:/root/
```

### 2. Konfigurasi

```bash
cd telegram-bot
cp .env.example .env
nano .env
```

Isi minimal konfigurasi ini:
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

### 3. Deploy

```bash
sudo bash deploy.sh
```

Tunggu 5-10 menit sampai selesai.

### 4. Verifikasi

```bash
docker-compose ps
docker-compose logs -f
```

Harus melihat "Bot started..." tanpa error.

## 📱 Cara Menggunakan Bot

### Pertama Kali

1. Buka bot di Telegram
2. Kirim `/start`
3. Masukkan API Key (dari @fykxt_bot)
4. Kirim `/login`
5. Masukkan nomor HP (format: 6281234567890)
6. Masukkan OTP yang diterima
7. Selesai! Gunakan `/menu`

### Perintah Penting

- `/start` - Daftar dengan API Key
- `/login` - Login dengan nomor XL
- `/menu` - Menu utama
- `/info` - Info akun
- `/accounts` - Kelola akun
- `/help` - Bantuan

## 🔧 Troubleshooting Cepat

### Bot tidak merespon?
```bash
docker-compose restart
docker-compose logs -f
```

### Error saat deploy?
```bash
# Cek .env sudah benar
cat .env

# Rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Lupa password VPS?
Reset dari control panel hosting Anda.

## 📚 Dokumentasi Lengkap

- [README.md](README.md) - Dokumentasi lengkap
- [INSTALL.md](INSTALL.md) - Panduan instalasi detail

## 💡 Tips

1. **Backup database** secara berkala:
   ```bash
   cp data/users.db data/users.db.backup
   ```

2. **Monitor bot**:
   ```bash
   docker-compose logs -f
   ```

3. **Update bot**:
   ```bash
   git pull
   docker-compose down
   docker-compose build --no-cache
   docker-compose up -d
   ```

## ❓ Butuh Bantuan?

1. Cek logs: `docker-compose logs -f`
2. Baca [INSTALL.md](INSTALL.md)
3. Buat issue di repository
4. Hubungi developer

---

**Selamat menggunakan! 🎉**