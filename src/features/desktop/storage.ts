const prefix = "alex.mac.1.";
export function read<T>(key: string, fallback: T, session = false): T {
  try {
    return (
      JSON.parse(
        (session ? sessionStorage : localStorage).getItem(prefix + key) ??
          "null"
      ) ?? fallback
    );
  } catch {
    return fallback;
  }
}
export function write(key: string, value: unknown, session = false) {
  try {
    (session ? sessionStorage : localStorage).setItem(
      prefix + key,
      JSON.stringify(value)
    );
    return true;
  } catch {
    return false;
  }
}
