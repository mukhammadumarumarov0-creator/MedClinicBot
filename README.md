# 🏥 MedClinic Telegram Bot

MedClinic Telegram Bot is a Telegram bot designed for medical clinics. It collects user data via Telegram and automatically saves it to **Google Sheets**. The backend is built with **Django**, and the bot works using **Telegram Webhooks**.

---

## ✨ Features

* 📲 Interaction with users via Telegram bot
* 🧾 Automatic saving of user data to Google Sheets
* 👥 Ability to connect the bot to a Telegram **group**
* 🔐 Secure webhook-based communication
* ⚙️ Django + Gunicorn + Nginx production setup

---

## 🛠 Tech Stack

* **Python 3.10+**
* **Django**
* **python-telegram-bot** or **aiogram**
* **Google Sheets API**
* **Gunicorn**
* **Nginx**
* **Certbot (SSL)**

---

## 📁 Project Structure (example)

```
MedClinicBot/
├── bot/
│   ├── handlers/
│   ├── services/
│   └── __init__.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1️⃣ Clone the repository

```bash
git clone https://github.com/username/MedClinicBot.git
cd MedClinicBot
```

### 2️⃣ Create and activate virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables (.env)

Create a `.env` file:

```
DEBUG=False
SECRET_KEY=your_secret_key
TELEGRAM_BOT_TOKEN=your_bot_token
GOOGLE_SHEET_ID=your_sheet_id
WEBHOOK_URL=https://your-domain.com/webhook/
```

---

## 📊 Google Sheets Setup

1. Create a project in Google Cloud Console
2. Enable **Google Sheets API**
3. Create a **Service Account**
4. Download the JSON credentials file
5. Share your Google Sheet with the service account email and give **Editor** access

📌 **Note:** If you want everyone to be able to edit the sheet, set sharing to:
`Anyone with the link → Editor`

---

## 🔔 Webhook Setup

Set Telegram webhook:

```bash
curl -X POST \
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook \
-d url=https://your-domain.com/webhook/
```

Check webhook status:

```bash
curl https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getWebhookInfo
```

---

## 🚀 Run with Gunicorn

```bash
gunicorn config.wsgi:application --bind 127.0.0.1:8001
```

---

## 🌐 Nginx Configuration (example)

```nginx
server {
    server_name moderna-clinic.prohome.uz;

    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/moderna-clinic.prohome.uz/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/moderna-clinic.prohome.uz/privkey.pem;
}
```

---

## 👥 Telegram Group Notes

* Changing a group **name** does NOT change the invite link
* Changing the group **username** (`@groupname`) WILL change the link
* It is recommended to make the bot an **admin** in the group

---

## 🧪 Testing

* `/start` — start the bot
* Send test data and verify it appears in Google Sheets
* Check webhook and server logs

---

## ❗ Common Issues

* **404 webhook error** → Check Nginx `proxy_pass` port
* **Google Sheets not updating** → Verify service account permissions
* **Bot not responding** → Check webhook URL and bot token

---

## 📌 Roadmap (TODO)

* [ ] Admin panel
* [ ] Statistics & reports
* [ ] Multi-language support
* [ ] Scheduled messages

---

👨‍💻 Author

Developed by Muhammadumar Umarov
Telegram: @Muhammadumar_umarov

Python Developer specializing in Telegram bots and backend systems for medical and business automation.
