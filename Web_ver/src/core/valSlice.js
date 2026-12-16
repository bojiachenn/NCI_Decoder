// Bounds-checked reads inside a configuration parameter value (Python strict_hex.strict_val).
//
// The value parsers slice the value string; a parameter whose Len is shorter than its
// parser needs used to yield '' and print empty or wrong fields. valSlice(v, a, b) throws
// ValTooShort when b runs past the value, exactly where Python's strict_val raises:
// only reads made directly on the value are checked, open-ended slices (v.slice(a))
// are not. The VALUE_OF_* wrappers catch it and print valTooShortLine().

export class ValTooShort extends Error {
  constructor(stop, size) {
    super(`Val too short: Len ${Math.floor(size / 2)}, need at least ${Math.ceil(stop / 2)} byte(s)`);
    this.name = 'ValTooShort';
    this.stop = stop;
    this.size = size;
  }
}

export function valSlice(v, a, b) {
  const start = a === undefined ? 0 : a; // Python: val[:b] starts at 0
  if (b !== undefined && b > v.length && start >= 0 && start <= b) throw new ValTooShort(b, v.length);
  return v.slice(a, b);
}

export const valTooShortLine = (e, val) => `      * Error: ${e.message} (raw ${val})`;
