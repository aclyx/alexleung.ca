export function seriesId(name: string) {
  return "series-" + name.toLowerCase().replace(/[^a-z0-9]+/g, "-");
}
