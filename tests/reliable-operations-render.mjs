// Browser-free initial-render check. Actual interactions are covered in browser.mjs.
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync, mkdtempSync, rmSync} from 'node:fs';
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
const frontend = fileURLToPath(new URL('../frontend/', import.meta.url));
const require = createRequire(join(frontend, 'package.json'));
const ts = require('typescript');
const React = require('react');
const {renderToStaticMarkup} = require('react-dom/server');
const source = readFileSync(join(frontend, 'src/ReliableOperationsLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'ReliableOperationsLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.ro-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Classify outcomes before retrying','Operation outcome','Calls: 3'],
    ['Bound attempts and deadlines','Timeout scenario','Calls: 3'],
    ['Replay one logical operation','Idempotency scenario','Effects: 1'],
    ['Calculate full jitter and retry budget','Elapsed milliseconds','Retry timeout: 1000 ms'],
    ['Atomic reservation state machine','Reservation scenario','owner granted']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'ro-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'ro-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all five reliable-operations simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
