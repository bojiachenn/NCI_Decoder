// Log files are UTF-8, or UTF-16 when PowerShell 5.1 redirected them ("adb logcat > x.log").
import { describe, expect, it } from 'vitest';
import { decodeText } from '../src/log/readText.js';

const utf16 = (s, little) => {
  const v = new DataView(new ArrayBuffer(s.length * 2));
  [...s].forEach((c, i) => v.setUint16(i * 2, c.charCodeAt(0), little));
  return v.buffer;
};

describe('decodeText', () => {
  it('UTF-8 with and without byte order mark', () => {
    expect(decodeText(new TextEncoder().encode('中文 a\n').buffer)).toBe('中文 a\n');
    expect(decodeText(new TextEncoder().encode('\ufeffa\n').buffer)).toBe('a\n');
  });
  it('UTF-16, both byte orders', () => {
    expect(decodeText(utf16('\ufeff中文 a\n', true))).toBe('中文 a\n');
    expect(decodeText(utf16('\ufeff中文 a\n', false))).toBe('中文 a\n');
  });
  it('empty file', () => expect(decodeText(new ArrayBuffer(0))).toBe(''));
});
