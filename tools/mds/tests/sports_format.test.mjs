// MDS sports — unit tests for template/src/mds/sports/format.ts (pure functions).
// Run: node --experimental-strip-types tools/mds/tests/sports_format.test.mjs   (Node >= 22.6)
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const here = path.dirname(fileURLToPath(import.meta.url));
const F = await import(path.join(here, '../../../template/src/mds/sports/format.ts'));

let n = 0;
const eq = (a, b, msg) => { assert.equal(a, b, msg ?? `${a} !== ${b}`); n++; };

// money
eq(F.formatMoney(1250000), '€1.25M');
eq(F.formatMoney(1200000), '€1.2M');
eq(F.formatMoney(12000000), '€12M');
eq(F.formatMoney(950000), '€950K');
eq(F.formatMoney(999999), '€1M');
eq(F.formatMoney(1500000000), '€1.5B');
eq(F.formatMoney(250, {currency: 'AUD'}), 'A$250');
eq(F.formatMoney(1250000, {style: 'full'}), '€1,250,000');
eq(F.formatMoney(45500000, {currency: 'USD'}), '$45.5M');
eq(F.formatMoney(-2000000, {currency: 'GBP'}), '-£2M');
// grouping / rounding
eq(F.groupThousands(1234567.891, 2), '1,234,567.89');
eq(F.roundTo(1.005, 2), 1.01);
eq(F.formatStat(12.5, 1), '12.5');
// percent
eq(F.formatPercent(47.6, 1), '47.6%');
eq(F.formatPercent(0.476, 1, {ratio: true}), '47.6%');
eq(F.formatPercent(33.333), '33%');
// clocks
eq(F.formatClock(134), '02:14');
eq(F.formatClock(133.4), '02:14');
eq(F.formatClock(133.4, {mode: 'floor'}), '02:13');
eq(F.formatClock(600), '10:00');
eq(F.formatClock(45.27, {tenthsUnderMinute: true}), '45.3');
eq(F.formatClock(-3), '00:00');
eq(F.formatShotClock(24), '24');
eq(F.formatShotClock(23.2), '24');
eq(F.formatShotClock(5), '5');
eq(F.formatShotClock(4.25), '4.3');
eq(F.formatShotClock(0.04), '0.1');
eq(F.formatShotClock(0), '0');
// distances (Sydney -> Barcelona great circle ~ 17,200 km)
const syd = [151.21, -33.87], bcn = [2.17, 41.39];
const d = F.haversineKm(syd, bcn);
assert.ok(d > 17000 && d < 17400, `SYD-BCN ${d}`); n++;
eq(F.haversineKm(bcn, bcn), 0);
eq(F.formatDistance(17183.4), '17,183 km');
eq(F.formatDistance(1609.344, {unit: 'mi'}), '1,000 mi');
eq(F.formatCoord(41.39, 2.17), '41.39° N · 2.17° E');
eq(F.formatCoord(-33.87, -58.38), '33.87° S · 58.38° W');
// misc
eq(F.formatSigned(7), '+7');
eq(F.formatSigned(-3), '\u22123');
eq(F.formatSigned(0), '0');
eq(F.formatRecord(12, 3), '12\u20133');
eq(F.formatMetres(6.75), '6.75 m');
eq(F.formatFeetInches(7.239), '23 ft 9 in');
eq(F.formatFeetInches(6.7056), '22 ft 0 in');
console.log(`sports_format: ${n} assertions PASS`);
