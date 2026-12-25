import { createContext, useContext } from "react";

import type { Item } from "./items";
import type { Rect, Size, Win } from "./windows";

type Theme = "system7" | "system6" | "platinum" | "classic";
export const themes: readonly [Theme, string][] = [
  ["system7", "System 7 blue"],
  ["system6", "System 6"],
  ["platinum", "Mac OS 8 Platinum"],
  ["classic", "Classic"],
];
export const patterns = ["Gray", "Fine", "Stripes", "Dark", "Dots", "Blue"];

export type Preferences = {
  theme: Theme;
  pattern: number;
  floating: boolean;
  sound: boolean;
  color: boolean;
  sleep: boolean;
  boot: boolean;
  snap: boolean;
};
const defaults: Preferences = {
  theme: "system7",
  pattern: 0,
  floating: false,
  sound: false,
  color: false,
  sleep: false,
  boot: false,
  snap: true,
};

export function desktopPreferences(saved: Partial<Preferences>): Preferences {
  // Older versions saved pattern and color together with the other settings.
  // Keep those choices for Classic, even after switching to another theme.
  const pattern = saved.pattern;
  const validPattern =
    typeof pattern === "number" &&
    Number.isInteger(pattern) &&
    pattern >= 0 &&
    pattern < patterns.length;
  const legacy =
    saved.theme == null && (validPattern || typeof saved.color === "boolean");
  const theme = themes.find(([id]) => id === saved.theme)?.[0];
  return {
    ...defaults,
    ...saved,
    theme: theme ?? (legacy ? "classic" : defaults.theme),
    pattern: validPattern ? pattern : defaults.pattern,
    color: saved.color === true,
    sound: saved.sound === true,
    boot: saved.boot === true,
  };
}

type DesktopState = {
  items: Map<string, Item>;
  windows: Win[];
  active?: string;
  area: Size & { compact: boolean };
  phone: boolean;
  clickSelects: boolean;
  iconsMoved: boolean;
  selectedIcon: string;
  pick: string;
  select: (id: string) => void;
  open: (id: string, url?: URL, replace?: boolean) => void;
  stepPhoto: (id: string, nextId: string, playing: boolean) => void;
  close: (id: string) => void;
  focus: (id: string) => void;
  patch: (id: string, patch: Partial<Win>) => void;
  remember: (id: string, rect: Rect) => void;
  command: (action: string, id?: string) => void;
  bookmarks: string[];
  trash: string[];
  recent: string[];
  prefs: Preferences;
  configure: (options: Partial<Preferences>) => void;
  notify: (message: string) => void;
};
export const DesktopContext = createContext<DesktopState | null>(null);
export function useDesktop() {
  const state = useContext(DesktopContext);
  if (!state) throw Error("Missing desktop");
  return state;
}
export type ContentProps = { win: Win; item: Item };
