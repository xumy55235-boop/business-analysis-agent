import 'dart:convert';
import 'dart:typed_data';

/// Pure-Dart FIPS 180-4 SHA-256 implementation (zero external package dependency).
/// Produces digests byte-for-byte identical to Python `hashlib.sha256`.
class LocalPiiRedactor {
  static const String defaultSalt = 'ba_agent_privacy_v1';

  static final List<String> forbiddenColumnKeywords = [
    'phone',
    'mobile',
    'id_card',
    'idcard',
    'ssn',
    'passport',
    'bank_card',
    'credit_card',
    'email',
    'home_address',
    'real_name',
    'customer_name',
    '手机号',
    '电话',
    '身份证',
    '银行卡',
    '邮箱',
    '真实姓名',
    '家庭住址',
    '详细地址',
  ];

  static final RegExp sha256HexRe = RegExp(r'^[a-fA-F0-9]{64}$');
  static final Map<String, RegExp> valuePatterns = {
    'CN_MOBILE_PHONE': RegExp(r'(?<!\d)1[3-9]\d{9}(?!\d)'),
    'CN_RESIDENT_ID_18': RegExp(
      r'(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)',
    ),
    'EMAIL_ADDRESS': RegExp(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
    'BANK_CARD_NUMBER': RegExp(r'(?<!\d)(?:62|4\d|5[1-5])\d{14,17}(?!\d)'),
  };

  static const List<int> _k = <int>[
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
  ];

  static int _rotr(int x, int n) => ((x >>> n) | (x << (32 - n))) & 0xffffffff;

  /// Compute lowercase 64-character hex SHA-256 digest for UTF-8 text.
  static String sha256Hex(String input) => sha256Bytes(utf8.encode(input));

  /// Compute lowercase 64-character hex SHA-256 digest for arbitrary binary bytes.
  static String sha256Bytes(List<int> bytes) {
    final bitLen = bytes.length * 8;
    final padLen = ((56 - (bytes.length + 1) % 64) + 64) % 64;
    final totalLen = bytes.length + 1 + padLen + 8;
    final buf = Uint8List(totalLen);
    buf.setAll(0, bytes);
    buf[bytes.length] = 0x80;
    final bd = ByteData.view(buf.buffer);
    // Write 64-bit big-endian bit length
    bd.setUint32(totalLen - 8, (bitLen ~/ 0x100000000) & 0xffffffff, Endian.big);
    bd.setUint32(totalLen - 4, bitLen & 0xffffffff, Endian.big);

    var h0 = 0x6a09e667;
    var h1 = 0xbb67ae85;
    var h2 = 0x3c6ef372;
    var h3 = 0xa54ff53a;
    var h4 = 0x510e527f;
    var h5 = 0x9b05688c;
    var h6 = 0x1f83d9ab;
    var h7 = 0x5be0cd19;

    final w = Uint32List(64);
    for (var offset = 0; offset < totalLen; offset += 64) {
      for (var i = 0; i < 16; i++) {
        w[i] = bd.getUint32(offset + i * 4, Endian.big);
      }
      for (var i = 16; i < 64; i++) {
        final s0 = _rotr(w[i - 15], 7) ^ _rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
        final s1 = _rotr(w[i - 2], 17) ^ _rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) & 0xffffffff;
      }

      var a = h0, b = h1, c = h2, d = h3, e = h4, f = h5, g = h6, h = h7;
      for (var i = 0; i < 64; i++) {
        final s1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25);
        final ch = (e & f) ^ ((~e & 0xffffffff) & g);
        final temp1 = (h + s1 + ch + _k[i] + w[i]) & 0xffffffff;
        final s0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22);
        final maj = (a & b) ^ (a & c) ^ (b & c);
        final temp2 = (s0 + maj) & 0xffffffff;

        h = g;
        g = f;
        f = e;
        e = (d + temp1) & 0xffffffff;
        d = c;
        c = b;
        b = a;
        a = (temp1 + temp2) & 0xffffffff;
      }

      h0 = (h0 + a) & 0xffffffff;
      h1 = (h1 + b) & 0xffffffff;
      h2 = (h2 + c) & 0xffffffff;
      h3 = (h3 + d) & 0xffffffff;
      h4 = (h4 + e) & 0xffffffff;
      h5 = (h5 + f) & 0xffffffff;
      h6 = (h6 + g) & 0xffffffff;
      h7 = (h7 + h) & 0xffffffff;
    }

    final parts = [h0, h1, h2, h3, h4, h5, h6, h7]
        .map((v) => v.toRadixString(16).padLeft(8, '0'))
        .join();
    return parts;
  }

  /// Matches Python `anonymize_identifier(raw_value, salt=...)` verbatim.
  static String anonymizeIdentifier(String rawValue, {String salt = defaultSalt}) {
    return sha256Hex('$salt::${rawValue.trim()}');
  }

  static String maskPreview(String raw) {
    final txt = raw.trim();
    if (txt.length <= 4) return '*' * txt.length;
    if (txt.contains('@')) {
      final parts = txt.split('@');
      final head = parts[0].length >= 2 ? parts[0].substring(0, 2) : parts[0].substring(0, 1);
      return '$head***@${parts[1]}';
    }
    final stars = txt.length - 6 > 2 ? txt.length - 6 : 2;
    return '${txt.substring(0, 3)}${'*' * stars}${txt.substring(txt.length - 3)}';
  }

  static LocalPiiScanReport scanCsv(String csvText, {String salt = defaultSalt}) {
    final lines = csvText
        .replaceAll('\r\n', '\n')
        .split('\n')
        .where((l) => l.trim().isNotEmpty)
        .toList();
    if (lines.length < 2) {
      return const LocalPiiScanReport(rowCount: 0, columnCount: 0, findings: []);
    }
    final headers = lines.first.split(',').map((h) => h.trim()).toList();
    final rows = lines.skip(1).map((l) => l.split(',').map((c) => c.trim()).toList()).toList();
    final findings = <LocalPiiFinding>[];

    for (var colIdx = 0; colIdx < headers.length; colIdx++) {
      final colName = headers[colIdx];
      final colLower = colName.toLowerCase();
      final unhashed = <String>[];
      for (final row in rows) {
        if (colIdx < row.length && row[colIdx].isNotEmpty && !sha256HexRe.hasMatch(row[colIdx])) {
          unhashed.add(row[colIdx]);
        }
      }
      final isSensitive = forbiddenColumnKeywords.any((kw) => colLower.contains(kw));
      if (isSensitive && unhashed.isNotEmpty) {
        findings.add(
          LocalPiiFinding(
            column: colName,
            category: 'SENSITIVE_COLUMN_NAME',
            affectedRows: unhashed.length,
            sampleMasked: maskPreview(unhashed.first),
            sampleHashed: anonymizeIdentifier(unhashed.first, salt: salt),
          ),
        );
        continue;
      }
      for (final entry in valuePatterns.entries) {
        final matched = unhashed.where((v) => entry.value.hasMatch(v)).toList();
        if (matched.isNotEmpty) {
          findings.add(
            LocalPiiFinding(
              column: colName,
              category: entry.key,
              affectedRows: matched.length,
              sampleMasked: maskPreview(matched.first),
              sampleHashed: anonymizeIdentifier(matched.first, salt: salt),
            ),
          );
          break;
        }
      }
    }
    return LocalPiiScanReport(
      rowCount: rows.length,
      columnCount: headers.length,
      findings: findings,
    );
  }

  static LocalRedactionOutput redactCsv(String csvText, {String salt = defaultSalt}) {
    final scan = scanCsv(csvText, salt: salt);
    final lines = csvText
        .replaceAll('\r\n', '\n')
        .split('\n')
        .where((l) => l.trim().isNotEmpty)
        .toList();
    if (lines.length < 2) {
      return LocalRedactionOutput(
        redactedCsv: csvText,
        columnsHashed: const [],
        valuesHashed: 0,
        postScanPassed: true,
      );
    }

    final headers = lines.first.split(',').map((h) => h.trim()).toList();
    final flaggedCols = scan.findings.map((f) => f.column).toSet();
    final outLines = <String>[headers.join(',')];
    final hashedCols = <String>{};
    var count = 0;

    for (final line in lines.skip(1)) {
      final cells = line.split(',').map((c) => c.trim()).toList();
      for (var colIdx = 0; colIdx < headers.length && colIdx < cells.length; colIdx++) {
        final colName = headers[colIdx];
        final val = cells[colIdx];
        if (val.isEmpty || sha256HexRe.hasMatch(val)) continue;
        final isSensitive =
            flaggedCols.contains(colName) ||
            forbiddenColumnKeywords.any((kw) => colName.toLowerCase().contains(kw));
        if (isSensitive) {
          cells[colIdx] = anonymizeIdentifier(val, salt: salt);
          hashedCols.add(colName);
          count++;
        }
      }
      outLines.add(cells.join(','));
    }

    final redactedCsv = outLines.join('\n');
    final postScan = scanCsv(redactedCsv, salt: salt);
    return LocalRedactionOutput(
      redactedCsv: redactedCsv,
      columnsHashed: hashedCols.toList(),
      valuesHashed: count,
      postScanPassed: !postScan.hasPii,
    );
  }
}

class LocalPiiFinding {
  const LocalPiiFinding({
    required this.column,
    required this.category,
    required this.affectedRows,
    required this.sampleMasked,
    required this.sampleHashed,
  });

  final String column;
  final String category;
  final int affectedRows;
  final String sampleMasked;
  final String sampleHashed;
}

class LocalPiiScanReport {
  const LocalPiiScanReport({
    required this.rowCount,
    required this.columnCount,
    required this.findings,
  });

  final int rowCount;
  final int columnCount;
  final List<LocalPiiFinding> findings;

  bool get hasPii => findings.isNotEmpty;
}

class LocalRedactionOutput {
  const LocalRedactionOutput({
    required this.redactedCsv,
    required this.columnsHashed,
    required this.valuesHashed,
    required this.postScanPassed,
  });

  final String redactedCsv;
  final List<String> columnsHashed;
  final int valuesHashed;
  final bool postScanPassed;
}
