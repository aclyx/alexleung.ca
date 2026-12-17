import { desktopPreferences, type Preferences } from "../context";

it("defaults to System 7 blue without saved appearance settings", () => {
  expect(desktopPreferences({}).theme).toBe("system7");
  expect(desktopPreferences({ sleep: true })).toMatchObject({
    theme: "system7",
    sleep: true,
  });
});

it("only enables sounds and the welcome screen for explicit opt-ins", () => {
  const muted = { boot: false, sound: false };
  expect(desktopPreferences({})).toMatchObject(muted);
  expect(
    desktopPreferences(JSON.parse('{"boot":"true","sound":"false"}'))
  ).toMatchObject(muted);
  for (const prefs of [
    { boot: true, sound: false },
    { boot: false, sound: true },
    { boot: true, sound: true },
  ]) {
    expect(desktopPreferences(prefs)).toMatchObject(prefs);
  }
});

it("keeps the old default pattern and unaccented colors for existing profiles", () => {
  for (const saved of [
    { pattern: 0 },
    { color: false },
    { pattern: 0, color: false },
  ]) {
    expect(desktopPreferences(saved)).toMatchObject({
      theme: "classic",
      pattern: 0,
      color: false,
    });
  }
});

it("uses an explicit theme without discarding Classic settings", () => {
  const saved = {
    theme: "platinum",
    color: true,
    pattern: 5,
    snap: false,
  } satisfies Partial<Preferences>;
  expect(desktopPreferences(saved)).toMatchObject(saved);
});

it("ignores malformed appearance values and preserves other settings", () => {
  const saved = JSON.parse(
    '{"theme":"unknown","pattern":-1,"color":"false","sound":true}'
  );
  expect(desktopPreferences(saved)).toMatchObject({
    theme: "system7",
    pattern: 0,
    color: false,
    sound: true,
  });
});
