// Log-file mode (Decoder.py mode_1) port.
//  * structure tests: hand-written inputs, checked against mode_1 semantics
//  * golden tests: tests/log_golden/golden.json (python scripts/gen_log_golden.py runs the
//    real mode_1 on raw_log.txt + the synthetic *.log files here).
//    The whole text must be identical, errors included.
import { describe, it, expect } from 'vitest';
import golden from './log_golden/golden.json';
import { decodeLog, splitLines, pyStrRepr, pyListRepr } from '../src/log/decodeLog.js';
import { renderText } from '../src/render/text.js';
import { resolveVendor } from '../src/core/registry.js';
import { decodePacket } from '../src/core/decoder.js';
import { createContext } from '../src/core/context.js';

const PACKET_START = /^(?:\S+ \S+)?  DH (?:-->|<--) NFCC(?!  \[DAMAGED)/;

/** Split mode_1 output into {other: lines outside packets, packets: [block lines]} */
function splitPython(text) {
  const lines = text.replace(/\r\n/g, '\n').split('\n');
  const other = [];
  const packets = [];
  for (let i = 0; i < lines.length; i++) {
    if (!PACKET_START.test(lines[i])) { other.push(lines[i]); continue; }
    const block = [lines[i]];
    while (block[block.length - 1] !== '#end' && i + 1 < lines.length && !PACKET_START.test(lines[i + 1])) {
      block.push(lines[++i]);
    }
    packets.push(block);
  }
  return { other, packets };
}

/** Same split built from the JS structured entries */
function splitJs(res) {
  const other = [];
  const packets = [];
  for (const e of res.entries) {
    if (e.type === 'packet') packets.push((e.prefix + renderText(e.result)).replace(/\n$/, '').split('\n'));
    else if (e.role === 'footer') other.push('', e.text);
    else other.push(...e.text.split('\n'));
  }
  other.push(''); // text ends with '\n'
  return { other, packets };
}

describe('decodeLog: golden (Python mode_1)', () => {
  for (const c of golden) {
    const res = decodeLog(c.input, { fileName: c.log, decodeKey: c.decodeKey, filter: c.filter, vendor: c.decodeKey });
    it(`${c.name}: identical text`, () => {
      expect(res.text.split('\n')).toEqual(c.output.replace(/\r\n/g, '\n').split('\n'));
    });
    it(`${c.name}: text is consistent with entries`, () => {
      expect(splitPython(res.text)).toEqual(splitJs(res));
    });
  }
});

describe('decodeLog: structure', () => {
  it('header, footer and empty log', () => {
    const r = decodeLog('', { fileName: 'a.log', decodeKey: 'Nxp', filter: 'remain_all' });
    expect(r.text).toBe("File Path: a.log\nSearching Keyword: Nxp\nFilter: ['remain_all']\n\n\nTotal 0 matche(s) in the file.\n");
    expect(r.entries.map((e) => e.role)).toEqual(['header', 'footer']);
    expect(r.count).toBe(0);
  });

  it('default filter is remain_all; filter accepts string or array', () => {
    expect(decodeLog('x', { decodeKey: 'Nxp' }).filter).toEqual(['remain_all']);
    expect(decodeLog('x', { decodeKey: 'Nxp', filter: '  ' }).filter).toEqual(['remain_all']);
    expect(decodeLog('x', { decodeKey: 'Nxp', filter: ' a  b ' }).filter).toEqual(['a', 'b']);
    expect(decodeLog('x', { decodeKey: 'Nxp', filter: ['A'] }).filter).toEqual(['A']);
  });

  it('filter keywords are case-insensitive substrings; packets ignore the filter', () => {
    const log = 'keep ERROR here\ndrop this\nalso Warn me\n08-21 06:14:37.118 1 2 I NxpNciX : len = 4 > 20000100\n';
    const r = decodeLog(log, { decodeKey: 'Nxp', filter: 'error warn' });
    expect(r.entries.filter((e) => e.type === 'line').map((e) => e.text)).toEqual(['keep ERROR here', 'also Warn me']);
    expect(r.entries.filter((e) => e.type === 'packet')).toHaveLength(1);
    expect(r.count).toBe(1);
  });

  it('remain_all only when it is the FIRST keyword (Python filter_key_list[0])', () => {
    const r = decodeLog('abc\nremain_all here\n', { decodeKey: 'Nxp', filter: 'zzz remain_all' });
    expect(r.entries.filter((e) => e.type === 'line').map((e) => e.text)).toEqual(['remain_all here']);
  });

  it('passthrough lines are rstripped, non-ASCII kept (no cp950 mangling), CRLF/CR handled', () => {
    const r = decodeLog('a  \t\r\n中文 log\rlast', { decodeKey: 'Nxp' });
    expect(r.entries.filter((e) => e.type === 'line').map((e) => e.text)).toEqual(['a', '中文 log', 'last']);
  });

  it('NXP-style: packet entries, prefix, short hex skipped, redacted never happens', () => {
    const log = [
      '08-21 06:14:37.118   628  4213 I NxpNciX : len =   4 > 20000100',
      '08-21 06:14:37.123   628  4212 I NxpNciR : len =   4 > 40000100',
      '08-21 06:14:37.140   628  4213 I NxpNciX : len =   1 > 20',
    ].join('\n');
    const r = decodeLog(log, { decodeKey: 'Nxp', filter: 'remain_all' });
    const pk = r.entries.filter((e) => e.type === 'packet');
    expect(pk.map((e) => [e.ts, e.direction, e.prefix])).toEqual([
      ['08-21 06:14:37.118', 'TX', '08-21 06:14:37.118  DH --> NFCC  NxpNciX'],
      ['08-21 06:14:37.123', 'RX', '08-21 06:14:37.123  DH <-- NFCC  NxpNciR'],
    ]);
    expect(pk[0].result.raw).toBe('20000100');
    expect(pk[0].result.mode).toBe(1);
    expect(r.count).toBe(2);
    // the short-hex line is consumed (not passed through)
    expect(r.entries.filter((e) => e.type === 'line')).toHaveLength(0);
    expect(r.text).toContain('08-21 06:14:37.118  DH --> NFCC  NxpNciX  << CORE_RESET_CMD >>  20000100\n');
  });

  it('ST-style: a replaced fragment is reported, leftovers show what was received', () => {
    const L = (s) => `07-06 09:54:12.319   843  4341 D StNfcHal: ${s}`;
    const log = [
      L('(#00001) Rx (hidden)'),
      L('(#00001) Rx 40 00 01 00'), // restart over a hidden packet => REDACTED first
      L('(#00002) Rx 61 05 0a 01 02'),
      L('(#00002) rx (hidden)'), // hidden segment over a visible fragment => one REDACTED with the visible hex
      L('(#00003) Rx (hidden)'),
      L('(#00003) rx (hidden)'), // hidden continuation of a hidden packet: nothing extra
      L('(#00004) Rx 61 05'),
      L('(#00005) Rx'),
      L('(#00006) Tx 20 00 01 01 02'), // longer than declared => ERROR_UNKNOWN_DATA block
      L('(#00007) Rx (hidden)'),
      L('(#00007) rx 40 00 01 00'), // visible continuation of a hidden packet => kept on the REDACTED line
    ].join('\n') + '\n';
    const r = decodeLog(log, { decodeKey: 'st', filter: 'remain_all' });
    const kinds = r.entries.slice(1).map((e) => (e.type === 'packet' ? `P:${e.result.raw}:${e.seq}` : `${e.role || e.type}:${e.text}`));
    expect(kinds).toEqual([
      'redacted:[REDACTED: packet #00001 payload hidden by HAL]',
      'P:40000100:00001',
      'P:2000010102:00006',
      'redacted:[REDACTED: packet #00002 payload hidden by HAL, visible segment(s) (5 byte(s), raw 61050A0102)]',
      'redacted:[REDACTED: packet #00003 payload hidden by HAL]',
      'incomplete:[INCOMPLETE: packet #00004 never reached its declared length (2 byte(s), raw 6105)]',
      'incomplete:[INCOMPLETE: packet #00005 never reached its declared length (0 byte(s))]',
      'redacted:[REDACTED: packet #00007 payload hidden by HAL, visible segment(s) (4 byte(s), raw 40000100)]',
      'footer:Total 8 matche(s) in the file.',
    ]);
    expect(r.text).toContain('07-06 09:54:12.319  DH --> NFCC  << ERROR_UNKNOWN_DATA >>  2000010102\nError: Unknown raw data!\n#end\n');
  });

  it('mode 1 puts undecodable packets in a titled block; mode 2 does not', () => {
    const ctx = createContext(resolveVendor('Nxp'));
    for (const [hex, msg] of [['6105050102', 'Error: Unknown raw data!'], ['6000', 'Error: Unknown raw data!'],
      ['600', 'Error: NCI raw data invalid (not an even-length hex string)']]) {
      expect(renderText(decodePacket(hex, ctx, 1))).toBe(`  << ERROR_UNKNOWN_DATA >>  ${hex}\n${msg}\n#end\n`);
      expect(renderText(decodePacket(hex, ctx, 2))).toBe(`${msg}\n`);
    }
  });

  it('custom decode key builds the tag from the key; vendor defaults to the key', () => {
    const r = decodeLog('1 2 FooNciR > 40000100', { decodeKey: 'Foo' });
    const pk = r.entries.find((e) => e.type === 'packet');
    expect(pk.prefix).toBe('1 2  DH <-- NFCC  FooNciR');
  });

  it('ST-style: fragments, redacted, incomplete, restart, order of leftovers', () => {
    const L = (s) => `07-06 09:54:12.319   843  4341 D StNfcHal: ${s}`;
    const log = [
      L('(#00001) Tx 20 00 01 01 '),
      L('(#00002) Rx 6f 02 14 (hidden)'),
      L('(#00003) Rx 60 00 05 01 02'),
      L('(#00004) Rx 61 05 0a 01'),
      L('(#00003) rx 03 04 05'),
      L('(#00005) tx 20 00 01 00'), // continuation without start => treated as start
      L('(#00006) Tx 20 04 06 03'),
      L('(#00006) Tx 20 04 01 03'), // restart replaces the pending fragment
      L('(#00007) Rx (hidden)'),
      L('(#00007) rx 01 02 03'), // continuation of a redacted packet: kept on its REDACTED line
      'unrelated',
    ].join('\n') + '\n';
    const r = decodeLog(log, { decodeKey: 'st', filter: 'remain_all' });
    const kinds = r.entries.slice(1).map((e) => (e.type === 'packet' ? `P:${e.result.raw}:${e.seq}` : `${e.role || e.type}:${e.text}`));
    expect(kinds).toEqual([
      'P:20000101:00001',
      'P:60000501020304 05'.replace(' ', '') + ':00003',
      'P:20000100:00005',
      'incomplete:[INCOMPLETE: packet #00006 restarted before reaching its declared length (4 of 9 byte(s), raw 20040603)]',
      'P:20040103:00006',
      'line:unrelated',
      'redacted:[REDACTED: packet #00002 payload hidden by HAL]',
      'incomplete:[INCOMPLETE: packet #00004 never reached its declared length (4 of 13 byte(s), raw 61050A01)]',
      'redacted:[REDACTED: packet #00007 payload hidden by HAL, visible segment(s) (3 byte(s), raw 010203)]',
      'footer:Total 8 matche(s) in the file.',
    ]);
    const p = r.entries.find((e) => e.type === 'packet');
    expect(p.prefix).toBe('07-06 09:54:12.319  DH --> NFCC');
    expect(p.direction).toBe('TX');
  });

  it('an explicit ctx can be injected (e.g. to keep decoder state across files)', () => {
    const ctx = createContext('nxp');
    const used = [];
    const spy = new Proxy(ctx, { get(t, k) { used.push(k); return Reflect.get(t, k); } });
    const r = decodeLog('1 2 NxpNciX > 20000100', { decodeKey: 'Nxp', ctx: spy });
    expect(r.entries.filter((e) => e.type === 'packet')).toHaveLength(1);
    expect(used.length).toBeGreaterThan(0);
  });

  it('onProgress is called', () => {
    const calls = [];
    decodeLog('a\nb\n', { decodeKey: 'Nxp', onProgress: (d, t) => calls.push([d, t]) });
    expect(calls[0]).toEqual([0, 2]);
    expect(calls[calls.length - 1]).toEqual([2, 2]);
  });

  it('python helpers: readlines splitting and repr', () => {
    expect(splitLines('a\nb')).toEqual(['a\n', 'b']);
    expect(splitLines('a\r\nb\n')).toEqual(['a\n', 'b\n']);
    expect(splitLines('')).toEqual([]);
    expect(pyStrRepr("it's")).toBe('"it\'s"');
    expect(pyStrRepr('a\'b"c')).toBe("'a\\'b\"c'");
    expect(pyStrRepr('a\\b')).toBe("'a\\\\b'");
    expect(pyListRepr(['nxpncir', 'nxpncix'])).toBe("['nxpncir', 'nxpncix']");
  });
});
