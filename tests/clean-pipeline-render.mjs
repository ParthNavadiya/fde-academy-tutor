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
const source = readFileSync(join(frontend, 'src/CleanPipelineLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'CleanPipelineLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.cp-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Pull one document review at a time','Request next review','Provider calls: 0'],
    ['Lazy filtering and bounded batches','Batch size','Seen: []'],
    ['Decorator outcome and failure propagation','Review outcome','words: 2'],
    ['Iterator exhaustion and cleanup','Fresh generator','Consumed: 0 / 2'],
    ['Bind and forward decorator arguments','Decorated call','Review: 2 words'],
    ['Extend the parser registry','Document format','records: 2'],
    ['Substitute compatible providers','Provider implementation','Contract: accepted'],
    ['Clean architecture review workflow','Review request','Rows: 0']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'cp-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'cp-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all eight clean-pipeline simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
