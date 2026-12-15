import { createContext, useContext } from "react";

import type { Item } from "./items";
import type { Rect, Size, Win } from "./windows";

export type Preferences = {
  pattern: number;
  floating: boolean;
  sound: boolean;
  color: boolean;
  sleep: boolean;
  boot: boolean;
  snap: boolean;
};
export const defaults: Preferences = {
  pattern: 0,
  floating: false,
  sound: false,
  color: false,
  sleep: false,
  boot: false,
  snap: true,
};
type DesktopState = {
  items: Map<string, Item>;
  windows: Win[];
  active?: string;
  area: Size;
  phone: boolean;
  clickSelects: boolean;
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
