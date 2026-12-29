// Read-only extraction used on the observed historical Wikipedia revision.
// Run in a browser evaluation context when that exact page is open.
// Attribution: Wikipedia contributors, revision 1027686922, CC BY-SA 4.0.
const launchRows = Array.from(document.querySelectorAll('table.wikitable'))
  .slice(0, 9)
  .flatMap(t => Array.from(t.rows).slice(1)
    .filter(r => /^\d{1,3}$/.test(r.cells[0]?.innerText.trim()) && r.cells.length === 10)
    .map(r => Array.from(r.cells).map(c => c.innerText.replace(/\[[^\]]+\]/g, '').replace(/\s+/g, ' ').trim())));
const headers = ['FlightNumber','DateTimeUTC','BoosterVersion','LaunchSite','Payload','PayloadMassRaw','Orbit','Customer','MissionOutcome','LandingOutcome'];
const csvQuote = s => '"' + String(s).replace(/"/g,'""') + '"';
const csv = [headers,...launchRows].map(r => r.map(csvQuote).join(',')).join('\n')+'\n';
console.log(csv);
