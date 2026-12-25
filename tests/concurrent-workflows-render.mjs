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
const source = readFileSync(join(frontend, 'src/ConcurrentWorkflowsLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'ConcurrentWorkflowsLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.cw-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Sequential versus concurrent retrieval','Execution mode','Peak in-flight: 1'],
    ['Advance a coroutine through the event loop','Advance event loop','events: []'],
    ['Bound in-flight retrievals','Concurrency limit','Peak in-flight: 2'],
    ['Compare task coordination and failure ownership','Coordination scenario','Completion:'],
    ['Cancellation and deadline cleanup','Cancellation scenario','task cancelled: True'],
    ['Choose the execution model','Workload','Thread worker distinct: True']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'cw-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'cw-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all six concurrent-workflows simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
