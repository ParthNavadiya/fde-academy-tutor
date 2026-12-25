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
const source = readFileSync(join(frontend, 'src/ValidationLoggingLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'ValidationLoggingLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.vl-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Custom ticket error and safe logs','Ticket scenario','INFO ticket.accepted'],
    ['Invoice validation and domain transition','Invoice scenario','200 approved'],
    ['Structured retrieval logs','Retrieval scenario','Provider calls: 1']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'vl-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'vl-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all three validation-logging simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
