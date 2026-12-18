# Chair · Barbershop booking

[Try the demo](https://echomrikk.github.io/chair/) · [GitHub profile](https://github.com/echomrikk)

Python · Telegram · SQLite  /  Independent demo by Mrikk Marif

Choose a barber and manage appointments in the chat simulator. The Python bot checks slot availability in SQLite.

![Chair preview](preview.jpg)

## Try it

Book an appointment, reload the page, then cancel from **My bookings**. The browser simulator and the Python bot share `services.json` but keep independent records.

### Telegram bot

Use Python 3.10+ and a test bot. Set `TELEGRAM_BOT_TOKEN` in the environment and run `python bot.py` from a private working directory. Keep the token and SQLite database out of version control. The bot uses long polling in private chats. Sessions live in memory. Confirmed visits persist in `appointments.db`. Slots are hourly, starting tomorrow, in Tashkent time. Run `python test_bot.py` to check collision prevention and cancellation ownership without a token.

## Run locally

Open `index.html` in a browser. The prebuilt bundle is included. To rebuild after editing the React source, run `npm install` and `npm run build` in this directory. Use `python -m http.server 8080 --bind 127.0.0.1` for a local web server.

Browser changes stay local to your device. Use fictional data only.

[LinkedIn](https://www.linkedin.com/in/mrikk-marif-9a20b9445/)

