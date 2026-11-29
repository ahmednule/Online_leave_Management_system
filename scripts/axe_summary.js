// Prints the axe findings saved in evidence/reports/axe for one label (default: before).
const fs = require('fs');
const label = process.argv[2] || 'before';
const dir = 'evidence/reports/axe';
for (const file of fs.readdirSync(dir).filter((f) => f.endsWith(`_${label}.json`))) {
  const data = JSON.parse(fs.readFileSync(`${dir}/${file}`, 'utf8'));
  console.log(`== ${data.screen}`);
  for (const v of data.violations) {
    console.log(`${v.impact} | ${v.id} | ${v.help} | ${v.elements.length} elements | ${v.elements.slice(0, 3).join(' ; ')}`);
  }
}