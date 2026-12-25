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
const source = readFileSync(join(frontend, 'src/HttpContractsLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'HttpContractsLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.hc-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Inspect request and response parts','HTTP exchange','HTTP 200'],
    ['Choose a resource operation','HTTP method scenario','HTTP 201'],
    ['Explore versions, pagination and errors','API version','HTTP 200'],
    ['Prevent stale writes with ETags','Conditional request','HTTP 200']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'hc-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'hc-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all four HTTP contract simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
