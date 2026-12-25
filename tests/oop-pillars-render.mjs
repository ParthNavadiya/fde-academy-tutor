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
const source = readFileSync(join(frontend, 'src/OopPillarsLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'OopPillarsLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.oop-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Four pillars in one workflow', 'Notifier implementation', 'A: open', 'B: open'],
    ['Ticket lifecycle guard', 'Take snapshot', 'Status: open', 'History:'],
    ['Inject interchangeable providers', 'Escalation provider', 'Recording fake calls: []'],
    ['Inheritance, super and overriding', 'Construction scenario', 'T1: Filter'],
    ['Duck typing, ABC and Protocol', 'Contract implementation', 'Protocol presence: True'],
    ['Interchangeable repositories', 'Repository backend', 'Rows: 0']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'op-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'op-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all six OOP pillar simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
