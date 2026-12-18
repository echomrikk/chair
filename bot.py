"""Run with TELEGRAM_BOT_TOKEN set. All times are Tashkent local time."""
import json
import logging
import os
import sqlite3
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

CONFIG = json.loads(Path(__file__).with_name("services.json").read_text())
SERVICES = [f"{n} · ${p}" for n, p in CONFIG["services"]]
TEAM = CONFIG["barbers"]
TIMES = CONFIG["times"]
HOME = ["Book a visit", "My bookings"]
TZ = timezone(timedelta(hours=5))


def connect(path="appointments.db"):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS visits (
        id INTEGER PRIMARY KEY, client INTEGER, service TEXT, barber TEXT,
        day TEXT, slot TEXT, UNIQUE(barber,day,slot))""")
    return db


def days():
    return [(datetime.now(TZ).date() + timedelta(days=n)).isoformat() for n in range(1, 8)]


def reply(db, client, text, sessions):
    state = sessions.setdefault(client, [])
    if text == "Book a visit":
        state.clear()
        return "Choose a service.", SERVICES
    if text.startswith("Cancel #") and text[8:].isdigit() and len(text) < 18:
        with db:
            db.execute("DELETE FROM visits WHERE id=? AND client=?", (int(text[8:]), client))
        text = "My bookings"
    if text == "My bookings":
        state.clear()
        now = datetime.now(TZ).strftime("%Y-%m-%d %H:%M")
        rows = db.execute("""SELECT id, service, barber, day, slot FROM visits
            WHERE client=? AND day || ' ' || slot >= ? ORDER BY day,slot""", (client, now)).fetchall()
        if not rows:
            return "No upcoming bookings.", HOME
        return ("\n".join(f"#{i} {s} with {b} · {d} {t}" for i, s, b, d, t in rows),
                [f"Cancel #{r[0]}" for r in rows] + HOME)
    if not state and text in SERVICES:
        state.append(text)
        return "Choose your barber.", TEAM
    if len(state) == 1 and text in TEAM:
        state.append(text)
        return "Choose a day.", days()
    if len(state) == 2 and text in days():
        busy = {r[0] for r in db.execute("SELECT slot FROM visits WHERE barber=? AND day=?", (state[1], text))}
        free = [t for t in TIMES if t not in busy]
        if not free:
            return "Fully booked. Choose another day.", days()
        state.append(text)
        return "Choose a time (Tashkent).", free
    if len(state) == 3 and text in TIMES and state[2] in days():
        state.append(text)
        return " · ".join(state), ["Confirm booking"]
    if len(state) == 4 and text == "Confirm booking" and state[2] in days():
        try:
            with db:
                db.execute("INSERT INTO visits(client, service, barber, day, slot) VALUES (?,?,?,?,?)",
                           (client, *state))
            answer = "Booked! " + " · ".join(state)
        except sqlite3.IntegrityError:
            answer = "That time was just taken. Please choose another slot."
        state.clear()
        return answer, HOME
    state.clear()
    return "Welcome to Chair. How can we help?", HOME


def api(method, **params):
    url = "https://api.telegram.org/bot" + os.environ["TELEGRAM_BOT_TOKEN"] + "/" + method
    with urllib.request.urlopen(url, urllib.parse.urlencode(params).encode(), timeout=40) as res:
        data = json.load(res)
    if not data["ok"]:
        raise RuntimeError("Telegram API error")
    return data["result"]


def run():
    if not os.getenv("TELEGRAM_BOT_TOKEN"):
        raise SystemExit("Set TELEGRAM_BOT_TOKEN before starting.")
    db, sessions, offset = connect(), {}, 0
    while True:
        try:
            for update in api("getUpdates", offset=offset, timeout=25):
                msg = update.get("message", {})
                chat = msg.get("chat", {})
                offset = update["update_id"] + 1
                if chat.get("type") != "private" or "text" not in msg:
                    continue
                client = chat["id"]
                answer, choices = reply(db, client, msg["text"], sessions)
                keys = [[v] for v in choices]
                if choices != HOME:
                    keys.append(["Menu"])
                api("sendMessage", chat_id=client, text=answer,
                    reply_markup=json.dumps({"keyboard": keys, "resize_keyboard": True}))
        except Exception as exc:
            logging.warning("Polling failed (%s). Retrying.", type(exc).__name__)
            time.sleep(4)


if __name__ == "__main__":
    run()

