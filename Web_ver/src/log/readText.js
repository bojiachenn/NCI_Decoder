/**
 * Text of a log file (Python text_encoding() in Decoder.py): the byte order mark names UTF-16,
 * which PowerShell 5.1 writes ("adb logcat > x.log"); anything else is UTF-8.
 * @param {ArrayBuffer} buffer
 */
export function decodeText(buffer) {
  const [a, b] = new Uint8Array(buffer, 0, Math.min(2, buffer.byteLength));
  const encoding = a === 0xff && b === 0xfe ? 'utf-16le' : a === 0xfe && b === 0xff ? 'utf-16be' : 'utf-8';
  return new TextDecoder(encoding).decode(buffer);
}
