import React, { useState as use, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
function saved(key, initial) {
  const [v, set] = use(() => {
    try {
      return JSON.parse(localStorage.getItem(key)) ?? initial;
    } catch {
      return initial;
    }
  });
  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(v));
    } catch {}
  }, [v]);
  return [v, set];
}
createRoot(document.getElementById("root")).render(<App />);
import { Scissors, Send, RotateCcw, CheckCheck } from "lucide-react";
import config from "./services.json";
const start = ["Book a visit", "My bookings"],
  services = config.services.map(([s, p]) => s + " · $" + p);
function App() {
  const [appointments, set] = saved("chair.v1", []),
    [flow, change] = use([]),
    [log, write] = use([]),
    [keys, buttons] = use(start),
    box = useRef();
  useEffect(() => {
    box.current.scrollTop = box.current.scrollHeight;
  }, [log]);
  const now = new Date(Date.now() + 5 * 3600000),
    days = Array.from({ length: 7 }, (_, i) =>
      new Date(+now + (i + 1) * 86400000).toISOString().slice(0, 10),
    );
  function send(t) {
    let next = [...flow, t],
      answer = "",
      options = start;
    if (t === "Book a visit") {
      next = [];
      answer = "Choose a service.";
      options = services;
    } else if (t === "My bookings") {
      next = [];
      let list = appointments.filter(
        (v) =>
          v.data[2] + " " + v.data[3] >=
          now.toISOString().slice(0, 16).replace("T", " "),
      );
      answer =
        list.map((v) => "#" + v.id + " · " + v.data.join(" · ")).join("\n") ||
        "No upcoming bookings.";
      options = [...list.map((v) => "Cancel #" + v.id), ...start];
    } else if (t.startsWith("Cancel #")) {
      set(appointments.filter((v) => v.id !== Number(t.slice(8))));
      answer = "Appointment cancelled.";
      next = [];
    } else if (t === "Menu") {
      next = [];
      answer = "What would you like to do?";
    } else if (flow.length === 0) {
      answer = "Who would you like to see?";
      options = config.barbers;
    } else if (flow.length === 1) {
      answer = "Pick a day for your visit.";
      options = days;
    } else if (flow.length === 2) {
      answer = "Choose a time (Tashkent).";
      options = config.times.filter(
        (time) =>
          !appointments.some(
            ({ data }) =>
              data[1] === flow[1] && data[2] === t && data[3] === time,
          ),
      );
      if (!options.length) {
        answer = "Fully booked. Pick another day.";
        next = flow;
        options = days;
      }
    } else if (flow.length === 3) {
      answer = next.join(" · ") + "\nDoes that look right?";
      options = ["Confirm booking"];
    } else {
      const id = Math.max(0, ...appointments.map((a) => a.id)) + 1;
      set([...appointments, { id, data: flow }]);
      answer = "Demo booking #" + id + " confirmed!\n" + flow.join(" · ");
      next = [];
    }
    change(next);
    write([...log, t, answer]);
    buttons(options);
  }
  return (
    <main>
      <section>
        <b>
          <Scissors /> CHAIR
        </b>
        <h1>
          Your cut.
          <br />
          <i>One chat.</i>
        </h1>
        <p>Choose your barber, reserve a time and manage visits in Telegram.</p>
        <div className="badge">
          <Send size={17} /> Interactive bot preview
        </div>
        <small>Demo only · No messages or real bookings</small>
      </section>
      <article>
        <header>
          <em>
            <Scissors />
          </em>
          <div>
            <strong>Chair Barbershop</strong>
            <small>booking bot</small>
          </div>
          <button
            aria-label="Restart chat"
            onClick={() => {
              write([]);
              buttons(start);
              change([]);
            }}
          >
            <RotateCcw size={19} />
          </button>
        </header>
        <div ref={box} className="chat">
          <small>Today</small>
          <p>
            Welcome to Chair 👋
            <br />
            Ready for a fresh cut?
          </p>
          {log.map((m, i) => (
            <p key={i} className={i % 2 ? "" : "me"}>
              {m}
              {i % 2 === 0 && <CheckCheck size={15} />}
            </p>
          ))}
        </div>
        <footer>
          {keys.map((t) => (
            <button key={t} onClick={() => send(t)}>
              {t}
            </button>
          ))}
          {keys !== start && <button onClick={() => send("Menu")}>Menu</button>}
        </footer>
      </article>
    </main>
  );
}
