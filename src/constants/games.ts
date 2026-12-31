export const BROWSER_GAMES = [
  {
    id: "last-local",
    name: "Last Local",
    icon: "train",
    detail: "Catch the next peg at a railway signal desk.",
  },
  {
    id: "patch-bay",
    name: "Patch Bay",
    icon: "robot",
    detail: "Collect chips and keys in a circuit-board puzzle.",
  },
].map((game) => ({ ...game, path: `/experimental/${game.id}/` }));
