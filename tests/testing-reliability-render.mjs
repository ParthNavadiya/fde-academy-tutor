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
const source = readFileSync(join(frontend, 'src/TestingReliabilityLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'TestingReliabilityLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.tr-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Catch a boundary regression','Implementation rule','Assert: PASS'],
    ['Control the dependency under test','Mock behavior','fetch calls: 1 with INV-1'],
    ['Assert API contract and actual storage','Integration scenario','HTTP 201'],
    ['Compare isolated and shared data','Database setup','Collected: 9'],
    ['Assert forbidden side effects never get called','Failure scenario','Save calls: 1 | Notify calls: 1']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'tr-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'tr-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all five testing-reliability simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
