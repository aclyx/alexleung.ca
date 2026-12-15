export const BROWSER_GAMES = [
  { id: "last-local", name: "Last Local", icon: "train" },
  { id: "patch-bay", name: "Patch Bay", icon: "robot" },
].map((game) => ({ ...game, path: `/experimental/${game.id}/` }));
