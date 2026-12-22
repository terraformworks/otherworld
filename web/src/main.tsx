import { StrictMode, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { current, flow, go, keep, resume } from "./flow";
import flock from "../../shared/flock.svg";
import { Bird } from "./Bird";
import "./style.css";

const Arrow = ({ back }: { back?: boolean }) => <svg viewBox="0 0 24 24" aria-hidden="true"><path d={back ? "M15 5l-7 7 7 7" : "M5 12h14M13 6l6 6-6 6"} /></svg>;

function FrontDoor() {
  const [{ step, path }, set] = useState(current);
  const title = useRef<HTMLHeadingElement>(null), first = useRef(true);
  useEffect(() => { const on = () => set(current()); addEventListener("hashchange", on); addEventListener("popstate", on); return () => { removeEventListener("hashchange", on); removeEventListener("popstate", on); }; }, []);
  const key = path.join("/");
  useEffect(() => {
    keep(path); document.title = path.length ? `${step.title} · Otherworld` : "Otherworld";
    if (first.current) { first.current = false; return; }
    scrollTo(0, 0); title.current?.focus({ preventScroll: true });
  }, [key]);
  return (
    <div className="door" data-near={Math.min(path.length, 3)}>
      <header>
        {path.length > 0 && <button className="back" aria-label={flow.back} onClick={() => go(path.slice(0, -1))}><Arrow back /></button>}
        <span className="word"><img src={flock} alt="" />Otherworld</span>
      </header>
      <main>
        <div className="say" key={`say/${key}`}>
          <h1 ref={title} tabIndex={-1}>{step.title}</h1>
          {step.body && <p>{step.body}</p>}
        </div>
        <Bird />
        <div className="pick" key={`pick/${key}`}>
          {step.choices
            ? <ul>{step.choices.map((c) => <li key={c.id}><button onClick={() => go([...path, c.id])}><span>{c.title}{c.note && <small>{c.note}</small>}</span><Arrow /></button></li>)}</ul>
            : <button className="again" onClick={() => go([])}>{flow.again}</button>}
          {step.foot && <p className="foot">{step.foot}</p>}
        </div>
      </main>
    </div>
  );
}
resume();
createRoot(document.getElementById("root")!).render(<StrictMode><FrontDoor /></StrictMode>);
