"""Bounds-checked hex payload for the decode handlers.

Handlers walk the payload with slices such as ``payload[p:p+2]``. On a plain str,
a slice past the end silently yields '' (or a short string), so a truncated
packet either printed empty fields or crashed later in ``int('', 16)``.

Handlers receive a ``StrictHex`` instead: any slice whose end lies past the
payload raises ``PayloadTooShort``, which the dispatchers (Decoder_Main and
Nxp_pkg.__ctrl__.HDLL) turn into one "Error: Payload too short ..." line.
The message matches the web decoder's Reader.need() (Web_ver/src/core/reader.js).

Open-ended slices (``payload[p:]``) and single-character indexing are unchanged.
Slices return a plain str, so only reads made directly on the payload are checked.
"""


class PayloadTooShort(ValueError):
	pass


class StrictHex(str):
	def __getitem__(self, key):
		if isinstance(key, slice) and key.stop is not None and key.step in (None, 1):
			size = len(self)
			start = 0 if key.start is None else key.start
			if key.stop > size and 0 <= start <= key.stop:
				raise PayloadTooShort(
					f"Payload too short: need {(key.stop - start) // 2} byte(s), "
					f"{max(size - start, 0) // 2} left"
				)
		return str.__getitem__(self, key)


def peek(s, start, n=1):
	"""Look at the next n octets without a bounds check (mirrors JS Reader.peekHex):
	for values that are only inspected, not consumed as a field."""
	return str.__getitem__(s, slice(start, start + 2 * n))


def read_le(raw, start, n):
	"""Read n octets as one little-endian integer (one bounds-checked read of all n
	octets, like JS Reader.uintLE / u16le), instead of slicing the bytes one by one."""
	octets = raw[start:start + 2 * n]
	return int("".join(octets[i:i + 2] for i in range(2 * n - 2, -2, -2)), 16)


class ValTooShort(PayloadTooShort):
	"""A configuration parameter value is shorter than its parser needs (the packet
	itself is complete). Caught per parameter by the VALUE_OF_* wrappers, which print
	val_too_short_line() and go on with the next parameter."""

	def __init__(self, stop, size):
		self.stop, self.size = stop, size
		super().__init__(f"Val too short: Len {size // 2}, need at least {(stop + 1) // 2} byte(s)")


class _StrictVal(StrictHex):
	def __getitem__(self, key):
		if isinstance(key, slice) and key.stop is not None and key.step in (None, 1):
			start = 0 if key.start is None else key.start
			if key.stop > len(self) and 0 <= start <= key.stop:
				raise ValTooShort(key.stop, len(self))
		return str.__getitem__(self, key)


def strict_val(s):
	"""Wrap a parameter value: a slice past its end raises ValTooShort. Like StrictHex,
	slices return a plain str, so only reads made directly on the value are checked
	(mirrors valSlice() in Web_ver/src/core/valSlice.js)."""
	return _StrictVal(s)


def val_too_short_line(e, val):
	return f"      * Error: {e} (raw {val})"
