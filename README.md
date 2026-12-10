# Premium Emoji ID Bot

Telegram premium emoji pack se har emoji ka normal emoji aur `custom_emoji_id` nikalta hai.

## Features
- Pack link (`https://t.me/addemoji/PackName`) se saare IDs
- Direct premium emoji bhej kar ID
- `/pack PackName` command
- `.txt` aur `.json` file export

## Setup
1. Telegram par @BotFather ko `/newbot` bhejo aur token lo.
2. `.env.example` ko copy karke `.env` banao aur token daalo.
3. Run karo (Python 3.10+):

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python bot.py
```

## Docker
```bash
docker build -t emoji-id-bot .
docker run -d --restart unless-stopped --env-file .env emoji-id-bot
```

## GitHub par upload
GitHub par ek khali repository banao, phir:
```bash
git init
git add .
git commit -m "Premium emoji ID bot"
git branch -M main
git remote add origin https://github.com/USERNAME/emoji-id-bot.git
git push -u origin main
```

**Token kabhi GitHub par mat daalo.** `.env` pehle se `.gitignore` me hai.

## Output example
```
1. 🔥 - 5368324170671202286
```
