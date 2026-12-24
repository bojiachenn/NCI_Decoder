// Port of the per-file loop of mode_1() in NCI_Decoder/Decoder.py (log-file mode).
// Pure JS, no DOM: safe to run inside a Web Worker.
import { createContext } from '../core/context.js';
import { damagedLine, decodePacket } from '../core/decoder.js';
import { resolveVendor } from '../core/registry.js';
import { renderText } from '../render/text.js';
import { getProfile, extractCandidate, PY_WS } from './profiles.js';

export const DEFAULT_FILTER = 'remain_all';

const RSTRIP_RE = new RegExp(`[${PY_WS}]+$`, 'u');
const SPLIT_RE = new RegExp(`[${PY_WS}]+`, 'u');

/** Python str.rstrip() */
export const pyRstrip = (s) => s.replace(RSTRIP_RE, '');

/** Python str.split() (no args) */
export const pySplit = (s) => String(s).split(SPLIT_RE).filter((x) => x !== '');

/** Python repr() of a str */
export function pyStrRepr(s) {
  const q = s.includes("'") && !s.includes('"') ? '"' : "'";
  let body = '';
  for (const ch of s) {
    const c = ch.codePointAt(0);
    if (ch === '\\') body += '\\\\';
    else if (ch === q) body += '\\' + q;
    else if (ch === '\t') body += '\\t';
    else if (ch === '\n') body += '\\n';
    else if (ch === '\r') body += '\\r';
    else if (c < 0x20 || (c >= 0x7f && c <= 0xa0) || c === 0xad) body += '\\x' + c.toString(16).padStart(2, '0');
    else if (/[\p{Cc}\p{Cf}\p{Cs}\p{Co}\p{Cn}\p{Zl}\p{Zp}]/u.test(ch) || (/\p{Zs}/u.test(ch) && ch !== ' ')) {
      body += c > 0xffff ? '\\U' + c.toString(16).padStart(8, '0') : '\\u' + c.toString(16).padStart(4, '0');
    } else body += ch;
  }
  return q + body + q;
}

/** Python repr() of a list of str, as print(filter_key_list) writes it */
export const pyListRepr = (list) => `[${list.map(pyStrRepr).join(', ')}]`;

/** file.readlines() in text mode (universal newlines); each line keeps a trailing '\n' */
export function splitLines(text) {
  const lines = String(text).split(/\r\n|\r|\n/);
  const last = lines.pop();
  const out = lines.map((l) => l + '\n');
  if (last !== '') out.push(last);
  return out;
}

/** Python fragment_info(): what an unfinished fragmented packet had, for its INCOMPLETE line */
export function fragmentInfo(hex) {
  const have = hex.length / 2;
  if (have === 0) return '(0 byte(s))';
  const raw = hex.toUpperCase();
  if (have < 3) return `(${have} byte(s), raw ${raw})`;
  return `(${have} of ${3 + parseInt(hex.slice(4, 6), 16)} byte(s), raw ${raw})`;
}

/** Python redacted_note(): REDACTED line of a hidden fragmented packet, with any visible segments' hex */
export function redactedNote(seq, entry) {
  const visible = entry.hex ?? '';
  const extra = visible ? `, visible segment(s) (${visible.length / 2} byte(s), raw ${visible.toUpperCase()})` : '';
  return `[REDACTED: packet #${seq} payload hidden by HAL${extra}]`;
}

/** '6106' -> '61 06', the way the ST HAL prints it */
const spaced = (hex) => (hex.match(/../g) || []).join(' ');

/** Whether a fragmented packet has reached its declared length */
const isComplete = (hex) => hex.length >= 6 && hex.length >= (3 + parseInt(hex.slice(4, 6), 16)) * 2;

/** Python leftover_note(): what to print for a fragmented packet that was not decoded */
function leftoverNote(seq, entry, event) {
  if (entry.damaged) {
    return ['damaged', `${entry.ts}  ${arrowOf(entry.direction)}  [DAMAGED: packet #${seq} has a broken log line and can't be decoded (raw ${entry.damaged.join(' ')})]`];
  }
  if (entry.redacted) return ['redacted', redactedNote(seq, entry)];
  return ['incomplete', `[INCOMPLETE: packet #${seq} ${event} its declared length ${fragmentInfo(entry.hex)}]`];
}

const arrowOf = (dir) => (dir === 'TX' ? 'DH --> NFCC' : 'DH <-- NFCC');

/**
 * Decode one log file the way Decoder.py mode_1 does.
 *
 * @param {string} text  whole log file content
 * @param {object} opts
 *   fileName   shown in the "File Path:" header
 *   decodeKey  keyword selecting the log profile ("Nxp" -> NxpNciX/NxpNciR tags, "st" -> StNfcHal)
 *   filter     filter keywords (string, whitespace-separated, or array); default 'remain_all'
 *   vendor     decoder vendor (config "vendor"); defaults to decodeKey like Python
 *   onProgress optional (linesDone, totalLines) callback, called every 2000 lines
 * @returns {{entries: object[], text: string, count: number, filter: string[]}}
 *   entries (in output order):
 *     {type:'note', role:'header'|'redacted'|'incomplete'|'damaged'|'footer', text}
 *     {type:'line', text}                                   passthrough log line
 *     {type:'packet', ts, direction:'TX'|'RX', prefix, result, seq?}  result = decodePacket(..., 1)
 *   text: the full "<file>_d.txt" content (with '\n' newlines).
 */
export function decodeLog(text, opts = {}) {
  const decodeKey = opts.decodeKey ?? 'Nxp';
  const vendor = opts.vendor ?? decodeKey;
  let filterList = Array.isArray(opts.filter) ? opts.filter.slice() : pySplit(opts.filter ?? '');
  if (filterList.length === 0) filterList = [DEFAULT_FILTER];
  const fileName = opts.fileName ?? '';
  const remainAll = filterList[0] === DEFAULT_FILTER;
  const filterLower = filterList.map((k) => k.toLowerCase());

  const ctx = opts.ctx ?? createContext(resolveVendor(vendor));
  const profile = getProfile(decodeKey);
  const entries = [];
  const chunks = [];
  const emit = (s) => chunks.push(s + '\n');
  const note = (role, s) => { entries.push({ type: 'note', role, text: s }); emit(s); };

  const header = [
    `File Path: ${fileName}`,
    `Searching Keyword: ${decodeKey}`,
    `Filter: ${pyListRepr(filterList)}`,
    '',
  ];
  entries.push({ type: 'note', role: 'header', text: header.join('\n') });
  for (const h of header) emit(h);

  const decodeAndPrint = (prefix, hex, ts, direction, extra) => {
    // Python: print(prefix, end="") then the decoder output (or the exception report)
    const result = decodePacket(hex, ctx, 1);
    entries.push({ type: 'packet', ts, direction, prefix, result, ...extra });
    chunks.push(prefix + renderText(result));
  };

  let count = 0;
  const pending = new Map(); // ST sequence number -> {redacted, hex} | {direction, ts, hex}
  const lines = splitLines(text);
  const total = lines.length;

  for (let i = 0; i < total; i++) {
    if (opts.onProgress && i % 2000 === 0) opts.onProgress(i, total);
    const line = lines[i];
    const cand = extractCandidate(line, profile);

    if (cand === null) {
      if (remainAll || filterLower.some((k) => line.toLowerCase().includes(k))) {
        // Python re-decodes the line as cp950 (mangling non-ASCII); we keep the original.
        const t = pyRstrip(line);
        entries.push({ type: 'line', text: t });
        emit(t);
      }
      continue;
    }

    if (profile.sequence == null) {
      // No fragmentation (e.g. NXP): one line = one complete packet
      const arrow = arrowOf(cand.direction);
      const tag = decodeKey + (cand.direction === 'TX' ? 'NciX' : 'NciR');
      if (cand.kind === 'redacted') {
        note('redacted', `${cand.ts}  ${arrow}  ${tag}  [REDACTED: payload hidden by HAL]`);
        count++;
        continue;
      }
      if (cand.kind === 'damaged') {
        const prefix = `${cand.ts}  ${arrow}  ${tag}`;
        const result = damagedLine(cand.text, cand.reason, ctx);
        entries.push({ type: 'packet', ts: cand.ts, direction: cand.direction, prefix, result });
        chunks.push(prefix + renderText(result));
        count++;
        continue;
      }
      if (cand.hex.length < 6) continue;
      count++;
      decodeAndPrint(`${cand.ts}  ${arrow}  ${tag}`, cand.hex, cand.ts, cand.direction);
      continue;
    }

    // Fragmented (e.g. ST): accumulate hex per sequence number until the declared length is reached
    const seq = cand.seq;
    let old = pending.get(seq);
    if (old !== undefined && cand.is_start) {
      // a new start segment replaces the pending packet: report it instead of dropping it silently
      count++;
      note(...leftoverNote(seq, old, 'restarted before reaching'));
      old = undefined;
    }
    // text of another line where octets of this packet should be
    if (cand.remark && !isComplete((old?.hex ?? '') + cand.hex)) cand.kind = 'damaged';
    if (cand.kind === 'damaged' || old?.damaged) {
      // one broken segment spoils the packet: keep all of its text for the DAMAGED line
      if (old === undefined) {
        old = { direction: cand.direction, ts: cand.ts, damaged: [] };
        pending.set(seq, old);
      } else if (!old.damaged) {
        old.damaged = [...(old.redacted ? ['(hidden)'] : []), ...(old.hex ? [spaced(old.hex)] : [])];
      }
      old.damaged.push(cand.kind === 'redacted' ? '(hidden)' : cand.text || spaced(cand.hex));
      continue;
    }
    if (cand.kind === 'redacted') {
      if (old === undefined) pending.set(seq, { redacted: true, hex: '', direction: cand.direction, ts: cand.ts });
      // hidden continuation: the whole packet is redacted, but keep the hex already seen
      else old.redacted = true;
      continue;
    }
    if (old === undefined) {
      pending.set(seq, { direction: cand.direction, ts: cand.ts, hex: cand.hex });
    } else if (old.redacted) {
      // visible segment of a hidden packet: it can't be decoded, keep its hex for the REDACTED line
      old.hex += cand.hex;
      continue;
    } else {
      old.hex += cand.hex;
    }

    const entry = pending.get(seq);
    if (entry && !entry.redacted && isComplete(entry.hex)) {
      count++;
      decodeAndPrint(`${entry.ts}  ${arrowOf(entry.direction)}`, entry.hex, entry.ts, entry.direction, { seq });
      pending.delete(seq);
    }
  }

  for (const [seq, entry] of pending) {
    count++;
    note(...leftoverNote(seq, entry, 'never reached'));
  }

  const footer = `Total ${count} matche(s) in the file.`;
  entries.push({ type: 'note', role: 'footer', text: footer });
  emit('\n' + footer);
  if (opts.onProgress) opts.onProgress(total, total);

  return { entries, text: chunks.join(''), count, filter: filterList };
}
