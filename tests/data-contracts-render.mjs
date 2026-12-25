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
const source = readFileSync(join(frontend, 'src/DataContractsLab.tsx'), 'utf8');
const compiled = ts.transpileModule(source, {
  compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX},
  fileName: 'DataContractsLab.tsx'
});
const dir = mkdtempSync(join(frontend, '.dc-render-'));
try {
  const file = join(dir, 'lab.cjs');
  writeFileSync(file, compiled.outputText);
  const Lab = require(file).default;
  const expected = [
    ['Generated dataclass operations','Dataclass input','Total: 3000 paise'],
    ['Fresh lists, frozen values and replace','Replacement quantity','B notes: []'],
    ['Type hints versus runtime checks','Function implementation','3000 (int)'],
    ['Union normalization, Optional and generics','ID input','Normalized ID: 1 (int)'],
    ['Strict Pydantic invoice boundary','Invoice payload','5000 paise']
  ];
  for (const [i, snippets] of expected.entries()) {
    const markup = renderToStaticMarkup(React.createElement(Lab, {kind: 'dc-'+(i+1)}));
    for (const phrase of snippets) assert.ok(markup.includes(phrase), 'dc-'+(i+1)+' missing '+phrase);
    assert.match(markup,/aria-live="polite"/);
    assert.ok(markup.includes('Concept simulation'));
  }
  console.log('PASS React static rendering: all five data-contract simulations and accessible output regions.');
} finally {
  rmSync(dir, {recursive:true, force:true});
}
