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
const source = readFileSync(join(frontend, 'src/ExceptionFlowLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'ExceptionFlowLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.ef-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Invoice quantity validation','Quantity text','accepted: 4'],
    ['Trace try, except, else and finally','Attempt scenario','returned: 4'],
    ['Exception propagation and resource ownership','Document scenario','Closed: True'],
    ['Translate known failures at a service boundary','Review scenario','Provider calls: 1']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'ef-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'ef-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all four exception-flow simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
