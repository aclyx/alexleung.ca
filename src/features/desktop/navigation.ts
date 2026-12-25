import type { KeyboardEvent } from "react";

export function selectedText(panel: HTMLElement | null) {
  if (!panel) return "";
  const note = panel.querySelector("textarea");
  if (note) return note.value.slice(note.selectionStart, note.selectionEnd);
  const selection = window.getSelection();
  return selection &&
    panel.contains(selection.anchorNode) &&
    panel.contains(selection.focusNode)
    ? selection.toString()
    : "";
}

export function isArrowKey(event: KeyboardEvent | globalThis.KeyboardEvent) {
  return (
    !event.altKey &&
    !event.ctrlKey &&
    !event.metaKey &&
    !event.shiftKey &&
    ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)
  );
}

// Read the rendered rows at keydown so resizing a window cannot leave a stale
// column count. A short last row lands on the closest available icon.
export function moveInGrid(
  event: KeyboardEvent | globalThis.KeyboardEvent,
  selector: string,
  start?: HTMLElement
) {
  if (!isArrowKey(event) || !(event.target instanceof HTMLElement)) return;
  const origin = start ?? event.target.closest<HTMLElement>(selector);
  if (!origin?.parentElement) return;
  event.preventDefault();
  const horizontal = event.key === "ArrowLeft" || event.key === "ArrowRight";
  const sign = event.key === "ArrowLeft" || event.key === "ArrowUp" ? -1 : 1;
  let next: HTMLElement | undefined;
  let nearest = Infinity;
  for (const node of origin.parentElement.querySelectorAll<HTMLElement>(
    selector
  )) {
    const x = node.offsetLeft - origin.offsetLeft;
    const y = node.offsetTop - origin.offsetTop;
    const along = sign * (horizontal ? x : y);
    const across = Math.abs(horizontal ? y : x);
    if (along <= 0 || (horizontal && across > 0)) continue;
    const distance = Math.hypot(along, across);
    if (distance < nearest) {
      next = node;
      nearest = distance;
    }
  }
  next?.focus();
  return next?.dataset.file;
}
