const iconPaths: Record<string, string> = {
  disk: `<path d="M2 15 6 6h20l4 9v11H2z"/><path d="M2 16h28M3 24h26M8 9h16" fill="none"/><path d="M15 19h12v2H15zM5 19h3v2H5z" fill="#111" stroke="none"/>`,
  folder: `<path d="M1 7h11l3 3h15v17H1z"/><path d="M1 12h29v15H1z" fill="var(--tint,#e9e9e9)"/><path d="M2 13h27M3 14h1v11" stroke="#fff"/><path d="M2 26h27V13" stroke="#666" fill="none"/>`,
  file: `<path d="M6 2h14l7 7v21H6z"/><path d="M20 2v7h7M10 12h13m-13 3h13m-13 3h13m-13 3h13m-13 3h8" fill="none"/>`,
  mac: `<path d="M5 2h22v24H5zM6 26h20v4H6z" fill="#e6e6e6"/><path d="M8 5h16v13H8z"/><path fill="#111" stroke="none" d="M12 8h1v3h-1zm7 0h1v3h-1zm-8 5h2v1h6v-1h2v1h-1v1h-8v-1h-1zm4 8h9v2h-9zm-7 0h2v2H8z"/>`,
  apps: `<path d="M3 1h22v7H3zM1 6h12l3 3h15v18H1z"/><path d="M1 11h30v16H1z" fill="var(--tint,#e6e6e6)"/><path d="m10 24 6-11 2 1-6 11zm10 1-4-8 2-2 5 9zM9 20h15v2H9z" fill="#111" stroke="none"/>`,
  photos: `<path d="M6 4h24v21H6z" fill="#ddd"/><path d="M2 8h24v20H2z"/><path d="M5 11h18v14H5z" fill="var(--tint,#ddd)"/><path d="m5 23 6-7 4 4 3-2 5 5v2H5z" fill="#111" stroke="none"/><path fill="#111" d="M17 13h2v2h-2z"/>`,
  mail: `<path d="M5 3h21v23H5zM1 10h30v18H1z"/><path d="m1 11 15 10 15-10M1 27l11-9m19 9-11-9M8 6h14M8 8h10" fill="none"/>`,
  now: `<path d="M4 5h24v24H4z"/><path d="M4 5h24v7H4z" fill="var(--tint,#ccc)"/><path d="M9 2h2v6H9zm12 0h2v6h-2zM8 16h3v2H8zm6 0h3v2h-3zm6 0h3v2h-3zM8 22h3v2H8zm6 0h3v2h-3z" fill="#111"/><path d="m19 23 2 2 4-5" stroke-width="2" fill="none"/>`,
  trash: `<path d="M6 9h20l-2 20H8z" fill="#f9f9f9"/><path d="M4 6h24v4H4zm8-3h8v3h-8z" fill="#ddd"/><path d="m10 13 1 13m3-13v13m4-13v13m4-13-1 13M7 11h18" fill="none"/>`,
  "trash-full": `<path d="M6 13 4 8l13-4 4 3 5-3 1 4 3 1-5 5z"/><path d="m10 12 4-5 4 5 3-5 3 3 3-2" fill="none" stroke-width="1"/>
    <path d="M1 7 22 2l1 3-21 5zM8 5V3l7-2 1 3" fill="#ddd"/>
    <path d="M6 12h20l3 6v4l-5 7H8l-5-7v-4z" fill="#f9f9f9"/>
    <path d="M5 11h22v2H5z" fill="#ddd"/>
    <path d="m10 15-2 4v3l3 5m3-12-1 5 1 7m4-12 1 5-1 7m4-12 2 4v3l-3 5" fill="none"/>`,
  bookmark: `<path d="M5 3h22v26H5z" fill="#ddd"/><path d="M5 4h20v23H5zM8 4v23"/><path d="M15 2h7v16l-3-3-4 3z" fill="var(--mark,#111)"/>`,
  note: `<path d="M4 4h24v18l-7 7H4z" fill="var(--paper,#fff)"/><path d="M21 29v-7h7M8 10h15M8 14h15M8 18h9"/>`,
  pencil: `<path d="M4 4h21v24H4z"/><path d="M26 2l4 4-17 17-7 3 3-7z" fill="#eee"/><path d="m23 5 4 4M9 19l4 4M11 21 25 7M8 24l1-2 1 1z" fill="none"/>`,
  calc: `<path d="M6 2h20v28H6z" fill="#ddd"/><path d="M9 5h14v6H9z"/><path d="M10 15h2m4 0h2m4 0h1M10 20h2m4 0h2m4 0h1M10 25h2m4 0h2m4 0h1" stroke-width="3"/>`,
  book: `<path d="M1 5h10l5 3 5-3h10v21H21l-5 3-5-3H1z"/><path d="M16 8v21M4 10h8m-8 4h8m-8 4h8m8-8h8m-8 4h8m-8 4h8"/>`,
  controls: `<path d="M2 4h28v24H2z"/><path d="M9 8v16m7-16v16m7-16v16"/><path d="M6 12h6v5H6zm7 6h6v5h-6zm7-8h6v5h-6z" fill="#aaa"/>`,
  graph: `<path d="M2 3h28v26H2z"/><path d="M6 6v19h21M6 22l5-14 5 11 4-7 3 3h5" fill="none" stroke-width="2"/>`,
  radio: `<path d="M4 11 25 2" stroke-width="2"/><path d="M2 10h28v19H2z"/><path d="M3 18h26M5 14h15m3-1v3" stroke-width="2"/><path d="M5 21h13v5H5z" fill="var(--tint,#aaa)" stroke="none"/><circle cx="24" cy="23.5" r="3" fill="var(--mark,#111)"/>`,
  train: `<path d="M10 23 3 31m19-8 7 8M6 28h20" fill="none" stroke-width="2"/><path d="M9 21h14v4H9z" fill="#111"/><path d="M5 6 9 2h14l4 4v14l-3 3H8l-3-3z"/><path d="M11 5h10M6 16h20" fill="none" stroke-width="2"/><path d="M7 8h8v6H7zm10 0h8v6h-8zM8 18h4v3H8zm12 0h4v3h-4z" fill="#111" stroke="none"/><path d="m9 12 3-3m7 3 3-3" stroke="#fff"/>`,
  robot: `<path d="M8 11 6 3" stroke-width="2"/><path d="M4 1h4v4H4zM7 24h7v6H7zm11 0h7v6h-7z" fill="#111"/><path d="M8 15h16v11H8zm-4 2h4v7H2v-5zm24 0h-4v7h6v-5z" fill="var(--tint,#ddd)"/><path d="M4 12 11 5h10l7 7v5l-4 4H8l-4-4z"/><path d="M7 13 10 10h12l3 3v3l-2 2H9l-2-2z" fill="#111"/><path d="M12 12v4m8-4v4" stroke-width="2" stroke="#fff"/><path d="M12 23h8"/>`,
  watch: `<path d="M10 1h12v30H10zM25 14h5v4h-5"/><circle cx="16" cy="16" r="12"/><circle cx="16" cy="16" r="9" fill="none"/><path d="M16 9v7l4 3" fill="none" stroke-width="2"/>`,
  grid: `<path d="M3 4h26v25H3z"/><path d="M5 16h9V9h12m-12 7v7h12M9 13v6M20 6v6m0 8v6" stroke-width="2" fill="none"/><circle cx="7" cy="16" r="3"/><circle cx="25" cy="9" r="3"/><circle cx="25" cy="23" r="3"/>`,
  sphere: `<circle cx="16" cy="16" r="13"/><path fill="#111" d="M7 24c11 4 21-6 17-18a13 13 0 0 1-17 18z"/><circle fill="#ddd" cx="12" cy="12" r="6"/><path d="M10 9h3v3h-3z" stroke="none"/>`,
  fractal: `<path d="M1 3h30v26H1z"/><path d="M8 15h5m-3 3h3m5-9h5m0 14h4" stroke-width="2"/><g fill="#111"><circle cx="19" cy="16" r="7"/><circle cx="9" cy="16" r="3"/><circle cx="17" cy="8" r="2"/><circle cx="17" cy="24" r="2"/></g>`,
  resize: `<path d="M2 4h28v24H2z"/><path d="M12 4v24m8-24v24M1 16h9m-4-4 4 4-4 4m25-4h-9m4-4-4 4 4 4" fill="none" stroke-width="2"/>`,
  cat: `<path d="M3 3h4v3h3v3h12V6h3V3h4v12h2v8h-3v3h-5v2H9v-2H5v-3H1v-8h2z" fill="#111"/><path stroke="none" d="M7 15h5v5H7zm13 0h5v5h-5zm-6 6h4v2h-4z"/>`,
  sound: `<path d="M3 12h6l8-7v22l-8-7H3z" fill="#111"/><path d="M20 10q7 6 0 12m4-16q11 10 0 20" fill="none" stroke-width="2.5"/>`,
  silent: `<path d="M3 12h6l8-7v22l-8-7H3z" fill="#111"/><path d="M21 12l9 9m-9 0 9-9" fill="none" stroke-width="2.5"/>`,
  eye: `<path d="M1 16Q16-4 31 16 16 36 1 16Z"/><circle cx="16" cy="16" r="7" fill="#111"/><circle cx="14" cy="14" r="2"/>`,
  search: `<circle cx="13" cy="13" r="9" fill="none" stroke-width="3"/><path d="M20 20l9 9" stroke-width="4"/>`,
  help: `<path d="M2 3h28v21H17l-7 6v-6H2z"/><path d="M11 10q0-4 5-4c6 0 7 6 2 7l-2 1v2m0 2v3" fill="none" stroke-width="3"/>`,
  info: `<circle cx="16" cy="16" r="14"/><path d="M16 7v4m0 3v10m-4 0h8m-8-10h4" stroke-width="3"/>`,
};

export function Icon({ name, size = 32 }: { name: string; size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      shapeRendering="crispEdges"
      aria-hidden="true"
      fill="#fff"
      stroke="#101010"
      strokeWidth="1.4"
      strokeLinejoin="miter"
      className={"glyph " + name}
      dangerouslySetInnerHTML={{ __html: iconPaths[name] ?? iconPaths.file }}
    />
  );
}
