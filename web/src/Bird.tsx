import { useEffect, useLayoutEffect, useRef, useState } from "react";
import landing from "../../shared/landing.webp";
import perched from "../../shared/perched.webp";

/* It flies in once when the app opens, lands on the wire and stays while the words change.
   It always faces the side with more room, and comes in from behind itself. */
export function Bird() {
  const spot = useRef<HTMLDivElement>(null);
  const [src, show] = useState(""), [down, land] = useState(false), [left, face] = useState(true);
  useLayoutEffect(() => {
    const look = () => spot.current && face(spot.current.getBoundingClientRect().left > innerWidth / 2);
    look(); addEventListener("resize", look); return () => removeEventListener("resize", look);
  }, []);
  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return show(perched);
    // Wait for the whole flight, so a slow connection never freezes the bird in mid-air.
    let on = true, url = "";
    fetch(landing).then((r) => r.ok ? r.blob() : Promise.reject()).then((b) => on && show(url = URL.createObjectURL(b))).catch(() => on && show(perched));
    return () => { on = false; if (url) URL.revokeObjectURL(url); };
  }, []);
  return (
    <div className="wire" data-landing={down || undefined} aria-hidden="true">
      <svg viewBox="0 0 100 1" preserveAspectRatio="none"><path d="M0 0C40 0 52 1 68 1S90 0 100 0" /></svg>
      <div className="spot" ref={spot} data-face={left ? "left" : "right"}>{src && <img src={src} alt="" onLoad={() => land(src !== perched)} />}</div>
    </div>
  );
}
