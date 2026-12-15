// Checks compiled Astro output, not just source CSS; no new dependencies.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const page = (slug) => readFileSync(join('dist', ...slug.split('/'), 'index.html'), 'utf8');
const xaml = page('guides/winui3');
const powershell = page('reference/powershell');

const checks = [
  ['XAML editor frame', /class="[^"]*\bframe\b[^"]*\bhas-title\b[^"]*"/.test(xaml)],
  ['XAML filename tab', xaml.includes('MainPage.xaml')],
  ['copy control preserved', xaml.includes('data-code=') && xaml.includes('class="copy"')],
  ['terminal frames', powershell.includes('is-terminal')],
  ['PowerShell title', powershell.includes('PowerShell')],
  ['theme renderer CSS', xaml.includes('expressive-code')],
];
for (const [name, ok] of checks) {
  console.log(`${ok ? 'PASS' : 'FAIL'}: ${name}`);
}
if (checks.some(([, ok]) => !ok)) process.exitCode = 1;
