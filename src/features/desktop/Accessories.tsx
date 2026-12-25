import { useEffect, useRef, useState } from "react";

import { patterns, themes, useDesktop, type ContentProps } from "./context";
import { Icon } from "./Icon";
import { read, write } from "./storage";
import { Window } from "./Window";

function Calculator(props: ContentProps) {
  const [number, setNumber] = useState("0");
  const { active } = useDesktop();
  const pending = useRef({ left: 0, op: "", fresh: true });
  function key(k: string) {
    const p = pending.current,
      n = Number(number);
    if (k === "C" || !Number.isFinite(n)) {
      pending.current = { left: 0, op: "", fresh: true };
      setNumber("0");
      return;
    }
    if (k === "±" || k === "%") {
      setNumber(String(k === "±" ? -n : n / 100));
      return;
    }
    if (k === "." || /^\d$/.test(k)) {
      const digits = p.fresh ? "0" : number;
      if (k === "." && digits.includes(".")) return;
      setNumber((digits === "0" && k !== "." ? "" : digits) + k);
      p.fresh = false;
      return;
    }
    const value =
      p.fresh && p.op
        ? p.left
        : p.op === "+"
          ? p.left + n
          : p.op === "−"
            ? p.left - n
            : p.op === "×"
              ? p.left * n
              : p.op === "÷"
                ? p.left / n
                : n;
    setNumber(
      Number.isFinite(value) ? String(Number(value.toPrecision(12))) : "Error"
    );
    pending.current = { left: value, op: k === "=" ? "" : k, fresh: true };
  }
  useEffect(() => {
    if (active !== "calc") return;
    function press(e: KeyboardEvent) {
      if (
        e.metaKey ||
        e.ctrlKey ||
        e.altKey ||
        e.target instanceof HTMLInputElement
      )
        return;
      if (e.key === "Enter" && e.target instanceof HTMLButtonElement) return;
      const map: Record<string, string> = {
        Enter: "=",
        Escape: "C",
        "*": "×",
        "/": "÷",
        "-": "−",
      };
      if (map[e.key] || /^[0-9+.%=]$/.test(e.key)) {
        e.preventDefault();
        key(map[e.key] ?? e.key);
      }
    }
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  });
  return (
    <Window {...props}>
      <div className="calculator">
        <output>{number}</output>
        <div>
          {Array.from("C±%÷789×456−123+0.=").map((k) => (
            <button
              key={k}
              className={k === "0" ? "twice" : ""}
              onClick={() => key(k)}
            >
              {k}
            </button>
          ))}
        </div>
      </div>
    </Window>
  );
}
function Sketchpad(props: ContentProps) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [erase, setErase] = useState(false),
    [saved, setSaved] = useState(true);
  const undo = useRef<ImageData[]>([]);
  useEffect(() => {
    const el = canvas.current,
      ctx = el?.getContext("2d");
    if (!ctx || !el) return;
    ctx.fillStyle = "white";
    ctx.fillRect(0, 0, el.width, el.height);
    const src = read("sketch", "");
    if (src.startsWith("data:image/png;")) {
      const img = new Image();
      img.onload = () => {
        if (!undo.current.length) ctx.drawImage(img, 0, 0);
      };
      img.src = src;
    }
  }, []);
  function save() {
    if (canvas.current) setSaved(write("sketch", canvas.current.toDataURL()));
  }
  function keep(ctx: CanvasRenderingContext2D) {
    undo.current.push(
      ctx.getImageData(0, 0, ctx.canvas.width, ctx.canvas.height)
    );
    if (undo.current.length > 15) undo.current.shift();
  }
  function edit(clear: boolean) {
    const ctx = canvas.current?.getContext("2d");
    if (!ctx) return;
    if (clear) {
      keep(ctx);
      ctx.fillStyle = "white";
      ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
    } else {
      const old = undo.current.pop();
      if (old) ctx.putImageData(old, 0, 0);
    }
    save();
  }
  return (
    <Window
      {...props}
      toolbar={
        <div className="paintbar">
          <button
            className="push"
            aria-pressed={!erase}
            onClick={() => setErase(false)}
          >
            Pen
          </button>
          <button
            className="push"
            aria-pressed={erase}
            onClick={() => setErase(true)}
          >
            Eraser
          </button>
          <button className="push" onClick={() => edit(false)}>
            Undo
          </button>
          <button className="push" onClick={() => edit(true)}>
            Clear
          </button>
          <button
            className="push"
            onClick={() => {
              const link = document.createElement("a");
              link.download = "sketch.png";
              link.href = canvas.current?.toDataURL() ?? "";
              link.click();
            }}
          >
            Save PNG
          </button>
        </div>
      }
      footer={
        <span>{saved ? "Saved on this device" : "Storage unavailable"}</span>
      }
    >
      <div className="padbox">
        <canvas
          width={640}
          height={400}
          aria-label="Drawing surface"
          ref={canvas}
          onPointerDown={(e) => {
            const el = e.currentTarget,
              ctx = el.getContext("2d");
            if (!ctx) return;
            el.setPointerCapture(e.pointerId);
            keep(ctx);
            const r = el.getBoundingClientRect(),
              x = ((e.clientX - r.left) * el.width) / r.width,
              y = ((e.clientY - r.top) * el.height) / r.height;
            ctx.beginPath();
            ctx.strokeStyle = erase ? "white" : "black";
            ctx.lineWidth = erase ? 22 : 3;
            ctx.lineCap = "round";
            ctx.lineJoin = "round";
            ctx.moveTo(x, y);
            ctx.lineTo(x + 0.1, y);
            ctx.stroke();
          }}
          onPointerMove={(e) => {
            const el = e.currentTarget,
              ctx = el.getContext("2d");
            if (!ctx || !el.hasPointerCapture(e.pointerId)) return;
            const r = el.getBoundingClientRect();
            ctx.lineTo(
              ((e.clientX - r.left) * el.width) / r.width,
              ((e.clientY - r.top) * el.height) / r.height
            );
            ctx.stroke();
          }}
          onLostPointerCapture={save}
        />
      </div>
    </Window>
  );
}
export function Accessory(props: ContentProps) {
  const { prefs, configure, items, command } = useDesktop();
  const [saved, setSaved] = useState(true);
  switch (props.item.id) {
    case "notes":
      return (
        <Window
          {...props}
          footer={
            <span>
              {saved ? "Saved on this device" : "Storage unavailable"}
            </span>
          }
        >
          <textarea
            className="sticky"
            aria-label="Sticky note"
            placeholder="Write a note…"
            defaultValue={read("note", "")}
            onChange={(e) => setSaved(write("note", e.target.value))}
          />
        </Window>
      );
    case "calc":
      return <Calculator {...props} />;
    case "sketch":
      return <Sketchpad {...props} />;
    case "prefs":
      return (
        <Window {...props}>
          <div className="settings">
            <fieldset className="appearances">
              <legend>Appearance</legend>
              {themes.map(([theme, name]) => (
                <label key={theme}>
                  <input
                    type="radio"
                    name="appearance"
                    value={theme}
                    checked={prefs.theme === theme}
                    onChange={() => configure({ theme })}
                  />
                  <i
                    aria-hidden="true"
                    className={
                      theme === "classic" ? "pat" + prefs.pattern : theme
                    }
                  />
                  {name}
                </label>
              ))}
            </fieldset>
            {prefs.theme === "classic" && (
              <>
                <h2>Desktop pattern</h2>
                <div className="patterns">
                  {patterns.map((name, i) => (
                    <button
                      key={name}
                      aria-pressed={prefs.pattern === i}
                      onClick={() => configure({ pattern: i })}
                    >
                      <i className={"pat" + i} />
                      {name}
                    </button>
                  ))}
                </div>
                <label>
                  <input
                    type="checkbox"
                    checked={prefs.color}
                    onChange={(e) => configure({ color: e.target.checked })}
                  />
                  Color accents
                </label>
              </>
            )}
            {(
              [
                ["sound", "Sound effects"],
                ["snap", "Snap icons to grid"],
                ["boot", "Welcome screen on startup"],
                ["sleep", "Screen saver after inactivity"],
                ["floating", "Floating windows on small screens"],
              ] satisfies [keyof typeof prefs, string][]
            ).map(([key, label]) => (
              <div key={key} className="setting">
                <label>
                  <input
                    type="checkbox"
                    checked={!!prefs[key]}
                    onChange={(e) => configure({ [key]: e.target.checked })}
                  />
                  {label}
                </label>
                {key === "boot" && (
                  <button
                    className="push"
                    aria-label="Preview welcome screen"
                    onClick={() => command("boot")}
                  >
                    Preview
                  </button>
                )}
              </div>
            ))}
            <div className="inline">
              <button className="push" onClick={() => command("reset")}>
                Restore Layout
              </button>
              <button className="push" onClick={() => command("plain")}>
                Use standard site
              </button>
            </div>
          </div>
        </Window>
      );
    case "system":
      return (
        <Window {...props}>
          <div className="systeminfo">
            <Icon name="mac" size={74} />
            <div>
              <h2>Alex’s Desktop</h2>
              <p>alexleung.ca</p>
              <p>
                {items.get("writing")?.members?.length} documents ·{" "}
                {[...items.values()].filter((f) => f.photo).length} photos
              </p>
            </div>
          </div>
        </Window>
      );
    default:
      return (
        <Window {...props}>
          <article className="paper">
            <h1>Using the desktop</h1>
            <p>
              Click a file to select it. Choose Preview to see its contents.
              Double-click, press Return, or tap to open it. Links open with one
              click.
            </p>
            <h2>Windows</h2>
            <p>
              Drag the title bar to move a window. Drag the bottom right corner
              to resize it. You can also focus either control and use the arrow
              keys. Hold Shift for larger steps.
            </p>
            <p>
              Use Window to tile open windows or bring one to the front. On a
              phone, use the switcher at the top right.
            </p>
            <h2>Reading and bookmarks</h2>
            <p>
              Reader fills the screen. Click Bookmark in a post or photo, or
              choose Save Bookmark from the File menu for other items. You can
              restore removed bookmarks from Trash.
            </p>
            <p>Bookmarks, notes, and drawings stay in this browser.</p>
            <p>
              <button className="push" onClick={() => command("plain")}>
                Use standard site
              </button>
            </p>
          </article>
        </Window>
      );
  }
}
