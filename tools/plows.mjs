// Opens the Town of Truckee's public "Where's My Plow?" map and saves three plow times to plows.json.
// Each street gets the OLDEST time among its segments. Nothing is written if any time is missing.
import { chromium } from 'playwright-core';
import { writeFileSync } from 'node:fs';
const S = {
  'Lausanne Way, loop off Hansel': ['b218E'],
  'Hansel Avenue': ['b1F7A', 'b1F7C', 'b1F28', 'b1FA4', 'b1F80', 'b1F9E'],
  'Northwoods Boulevard, Donner Pass Road to Hansel': ['b1FAC', 'b1F18', 'b1F3E', 'b1F26', 'b1F08', 'b1F56', 'b1F96'],
};
const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
try {
  const p = await b.newPage();
  const got = p.waitForResponse(r => /storage\.googleapis\.com.*service-times\.json/.test(r.url()) && r.ok(), { timeout: 90000 });
  got.catch(() => {});
  await p.goto('https://citizeninsights.geotab.com/#/truckee', { waitUntil: 'domcontentloaded', timeout: 60000 });
  const j = await (await got).json(), at = j.metadata.dateTime;
  const streets = Object.entries(S).map(([name, ids]) => {
    const t = ids.map(i => Date.parse(j.serviceTimes[i]));
    if (t.some(x => !Number.isFinite(x))) throw Error('No time for part of ' + name);
    return { name, plowed: new Date(Math.min(...t)).toISOString() };
  });
  const age = Date.now() - Date.parse(at);
  if (!(age > -6e5 && age < 6 * 36e5)) throw Error('The map data is not recent: ' + at);
  if (streets.some(s => Date.parse(s.plowed) > Date.parse(at))) throw Error('A plow time is later than the map');
  writeFileSync('plows.json', JSON.stringify({ at, streets }, null, 2) + '\n');
  console.log(JSON.stringify({ at, streets }));
} finally { await b.close(); }
