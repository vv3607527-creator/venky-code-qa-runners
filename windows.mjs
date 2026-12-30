// Prepare only the disposable checkout. Keep the source controls in their original order.
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
const env = process.env;
assert.equal(env.GITHUB_REPOSITORY, 'vv3607527-creator/venky-code-qa-runners');
assert.equal(env.RUNNER_ENVIRONMENT, 'github-hosted');
assert.equal(env.RUNNER_ARCH, 'ARM64');
assert.equal(env.RUNNER_OS, 'Windows');
assert.equal(env.PUBLISHING, 'false');
assert.equal(execFileSync('git', ['rev-parse','HEAD'], {encoding:'utf8'}).trim(), '69788707a4bb99c02b73a7342e4559118b3f8e29');
execFileSync('git',['diff','--exit-code','HEAD','--','src-tauri','scripts']);
const load = p => readFileSync(p,'utf8').replaceAll('\r\n','\n');
const web = env.QA_WEBVIEW_PORT === '49220';
assert(web ? env.QA_WINDOWS_KEYBOARD_ARM === 'false' :
  !env.QA_WEBVIEW_PORT && env.QA_WINDOWS_KEYBOARD_ARM === 'true');
function extend(path, additions) {
  const src = load(path);
  let next = src;
  for (const [anchor, extra] of additions) {
    assert.equal(next.split(anchor).length, 2, 'Ambiguous insertion at '+anchor);
    next = next.replace(anchor, () => extra + '\n' + anchor);
  }
  const lines = next.split('\n');
  let at = -1;
  for (const line of src.split('\n')) {
    at = lines.indexOf(line, at+1);
    assert(at >= 0, 'Original driver line missing');
  }
  writeFileSync(path,next);
}
extend('scripts/release/check-windows.ps1', [
  ['Invoke-Setup $installer', '& "$env:GITHUB_WORKSPACE/hotkey.ps1" before'],
  ['    if ($env:QA_CAPTURE', '    & "$env:GITHUB_WORKSPACE/hotkey.ps1" running'],
  ['            break\n', '            & "$env:GITHUB_WORKSPACE/hotkey.ps1" after']
]);
if (web) {
  // Same loopback-only disposable configuration as the upstream windows-ui lane.
  const conf = 'src-tauri/tauri.conf.json';
  const config = JSON.parse(load(conf));
  Object.assign(config.app.windows[0], {devtools:true,
    additionalBrowserArgs:'--remote-debugging-address=127.0.0.1 --remote-debugging-port=49220'});
  writeFileSync(conf,JSON.stringify(config,null,2)+'\n');
  extend('scripts/qa/windows-webview.mjs', [
    ['  await settings.getByRole(\'button\', { name: \'Back to the workspace\'', load('../recorder.inc.mjs')],
    ['} finally {\n  await browser.close();', load('../shortcuts.inc.mjs')]
  ]);
} else {
  extend('scripts/qa/window.ps1', [
    ['    [VenkyWindow]::Focus($hwnd)', '    & "$env:GITHUB_WORKSPACE/handoff.ps1"']
  ]);
}
// Native Rust and front end stay exactly as checked out.
execFileSync('git',['diff','--exit-code','HEAD','--','src-tauri/src','src']);
