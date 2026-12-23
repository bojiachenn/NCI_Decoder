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
import functools

from range_lookup import lookup
from strict_hex import peek, read_le


class Reader:
	"""Cursor over a payload. p counts hex characters, sizes count octets."""

	def __init__(self, raw, tables=None):
		self.raw, self.tables, self.p = raw, tables, 0

	def hex(self, n=1):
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
		value = self.hex(n)
		print(label + ":", value, *notes)
		return value

	def enum(self, label, table):
		"""label: meaning (0A)"""
		value = self.hex()
		print(f"{label}: {lookup(getattr(self.tables, table), value)} ({value})")
		return value

	def count(self, label, show_hex=False):
		"""label: 10, or label: 10 (0A)"""
		value = self.hex()
		number = int(value, 16)
		print(f"{label}: {number} ({value})" if show_hex else f"{label}: {number}")
		return number

	def items(self, n, name):
		"""Print the title line of each of n repeated structures."""
		for i in range(n):
			print(f"\n   ~ [{name}_{i}] ~  ")
			yield i


def handler(find_tables):
	"""Make a module's @handler; find_tables(vendor, model) returns its table module."""
	def decorate(fn):
		@functools.wraps(fn)
		def run(raw, vendor="None", model="None"):
			r = Reader(raw, find_tables(vendor, model))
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
	return sum(int(val[p + 2*i:p + 2*i + 2], 16) << 8*i for i in range(n))


def flags(b, labels, table, width=0, indent="      "):
	"""One line per bit: labels maps the index in the bit string b to its label."""
	for i, label in labels.items():
		print(indent + f"* {label}:".ljust(width), table.get("0" + b[i:i+1]))
