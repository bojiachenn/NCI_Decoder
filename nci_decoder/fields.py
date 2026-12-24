"""Building blocks of the handlers: read a field, print it, move on.

    @handler
    def RF_DEACTIVATE_NTF(r):
        r.enum("  * Deactivation Type", "tbl_deactivate_type")
        r.enum("  * Deactivation Reason", "tbl_deactivate_reason")

`handler` keeps the calling convention of every handler, fn(raw, vendor, model) -> hex
chars consumed, and passes the function a Reader. Each module makes its own `handler`,
because the tables depend on the package: 2.0 looks them up by vendor (the NXP package
delegates to it), the other packages always use their own.

A read past the end of the payload raises PayloadTooShort (raw is a StrictHex), so read
with the same granularity as the web decoder: the "need N byte(s)" text depends on it.
"""
import contextlib
import functools

from range_lookup import find_range_key, lookup
from strict_hex import peek, read_le


class Reader:
	"""Cursor over a payload. p counts hex characters, sizes count octets."""

	def __init__(self, raw, tables=None, vendor="None"):
		self.raw, self.tables, self.vendor, self.p = raw, tables, vendor, 0

	def hex(self, n=1, what=""):
		"""what: name of the field, only reported by a SubReader."""
		value = self.raw[self.p:self.p + 2*n]
		self.p += 2*n
		return value

	def le(self, n):
		"""n octets, least significant first, as one number."""
		value = read_le(self.raw, self.p, n)
		self.p += 2*n
		return value

	def skip(self, n):
		"""Move on without a bounds check."""
		self.p += 2*n

	def peek(self, n=1):
		"""Look at the next n octets without moving and without a bounds check."""
		return peek(self.raw, self.p, n)

	def rest(self):
		return self.raw[self.p:]

	def left(self):
		return len(self.rest()) // 2

	def show(self, label, n=1, *notes):
		"""label: 0A1B"""
		value = self.hex(n, label)
		print(label + ":", value, *notes)
		return value

	def enum(self, label, table, what=None):
		"""label: meaning (0A)"""
		value = self.hex(1, what or label)
		print(f"{label}: {lookup(getattr(self.tables, table), value)} ({value})")
		return value

	def choice(self, label, meanings, other="RFU"):
		"""label: meaning, or label: RFU (0A) for a value that is not listed"""
		value = self.hex(1, label)
		print(f"{label}: {meanings[value]}" if value in meanings else f"{label}: {other} ({value})")
		return value

	def nfcee_id(self, label, what=None):
		"""label: 80 name of this ID, name of its range"""
		value, table = self.hex(1, what or label), self.tables.tbl_nfcee_id
		print(label + ":", value, table.get(value, ""), table.get(find_range_key(table, int(value, 16)), ""))
		return value

	def power_state(self, label, width, align="<"):
		"""label: 00111011 (3B), then for each power state whether it applies"""
		value = self.hex(1, label)
		b = bits(value)
		print(f"{label}: {b} ({value})")
		indent = label[:label.index("*")] + " ~ "
		for i in range(5, -1, -1):
			applies = "Apply" if b[7 - i] == "1" else "Not apply"
			print(f"{indent}{self.tables.tbl_pwr_state.get(i, 'RFU')}:".ljust(width) + f"{applies:{align}10}")

	def count(self, label, show_hex=False, n=1):
		"""label: 10, or label: 10 (0A); n octets, least significant first"""
		value = self.hex(n, label)
		number = int(value, 16) if n == 1 else le(value, 0, n)
		print(f"{label}: {number} ({value})" if show_hex else f"{label}: {number}")
		return number

	def items(self, n, name, gap="\n"):
		"""Print the title line of each of n repeated structures, after a blank line unless gap is ""."""
		for i in range(n):
			print(f"{gap}   ~ [{name}_{i}] ~  ")
			yield i

	@contextlib.contextmanager
	def sub(self, n, what):
		"""The next n octets as a structure of their own: a field that runs past their end
		prints an error line, and decoding goes on after them."""
		try:
			yield SubReader(self.hex(n), self.tables, self.vendor)
		except ShortField as e:
			print(f"  * Error: {what}: {e}")


class ShortField(Exception):
	"""A field inside a length-bounded structure runs past its declared length."""


class SubReader(Reader):
	"""Cursor over a length-bounded structure (mirrors the JS sub-reader).

	Reads never go past the declared length: a too-short field raises ShortField with the
	name of the field instead of silently yielding ''.
	"""

	def hex(self, n=1, what=""):
		if self.left() < n:
			raise ShortField(f"Payload too short: need {n} byte(s) for {what.lstrip(' *')}, {self.left()} left")
		return super().hex(n)


class ValueReader(Reader):
	"""Cursor over a configuration parameter value (strict_hex.strict_val). A number is read
	octet by octet, so "need at least n" names the first octet that is missing."""

	def le(self, n):
		number = 0
		for shift in range(0, 8*n, 8):
			number += int(self.hex(), 16) << shift
		return number


def handler(find_tables):
	"""Make a module's @handler; find_tables(vendor, model) returns its table module."""
	def decorate(fn):
		@functools.wraps(fn)
		def run(raw, vendor="None", model="None"):
			r = Reader(raw, find_tables(vendor, model), vendor)
			fn(r)
			return r.p
		return run
	return decorate


# Configuration parameter / register values: `val` is the whole value, p counts hex characters.

def bits(octets):
	"""'0A' -> '00001010'"""
	return bin(int(octets, 16))[2:].zfill(8)


def le(val, p, n):
	"""n octets at p, least significant first, read one by one (a too-short value reports the first missing one)."""
	number = 0
	for i in range(n):
		number += int(val[p + 2*i:p + 2*i + 2], 16) << 8*i
	return number


def flags(b, labels, table, width=0, indent="      "):
	"""One line per bit: labels maps the index in the bit string b to its label."""
	for i, label in labels.items():
		print(indent + f"* {label}:".ljust(width), table.get("0" + b[i:i+1]))


def signed16(number):
	"""16-bit two's complement: 0xFFFF -> -1"""
	return number - 0x10000 if number & 0x8000 else number
