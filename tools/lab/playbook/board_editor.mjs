// E2A Innovation Lab, Wave E "pb2v2": run the Board editor's OWN model code (interactive/playbook/src/court.js) in node, headless.
// No browser and no copy of the editor logic: court.js is evaluated unchanged inside a vm sandbox whose DOM is an inert stub, and
// the editor's test hooks (window.court.importPlaybook / exportDoc / state) are called exactly as the Export button and the
// Import file picker do.
//   node tools/lab/playbook/board_editor.mjs import   <board.playbook.json> <out.doc.json>       # editor model (meta.court.doc)
//   node tools/lab/playbook/board_editor.mjs export   <board.playbook.json> <out.playbook.json>  # open in the editor -> Export
//   node tools/lab/playbook/board_editor.mjs withdoc  <board.playbook.json> <out.playbook.json>  # same board + meta.court.doc
// Exit 0 ok, 1 the editor threw (message on stderr), 2 usage.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const COURT_JS = path.resolve(HERE, '..', '..', '..', 'interactive', 'playbook', 'src', 'court.js');

// inert DOM: every property is another stub, every call returns a stub, assignments are accepted and ignored
function stub() {
  const fn = function () { return proxy; };
  const proxy = new Proxy(fn, {
    get(t, k) {
      if (k === Symbol.toPrimitive) return () => '';
      if (k === Symbol.iterator) return function* () {};
      if (k === 'then') return undefined;
      if (k === 'length') return 0;
      return proxy;
    },
    set() { return true; },
    apply() { return proxy; },
    construct() { return proxy; },
  });
  return proxy;
}

export function loadEditor(idPrefix = 'lab-board-') {
  const dom = stub();
  const store = new Map();
  const win = {E2A_ID_PREFIX: idPrefix, E2A_STORE_KEY: 'pb2v2-headless', E2A_EXAMPLES: []};
  const sandbox = {
    window: win, document: dom, localStorage: {getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, String(v))},
    performance: {now: () => 0}, requestAnimationFrame: () => 0, Blob: function () {}, URL: {createObjectURL: () => ''},
    console, Math, JSON, Object, Array, Number, String, Error, Map, Set, Symbol, Proxy, parseFloat, parseInt, isFinite,
  };
  win.addEventListener = () => {};
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(COURT_JS, 'utf8'), sandbox, {filename: COURT_JS});
  if (!win.court) throw new Error('court.js did not expose window.court');
  return win.court;
}

export function editorImport(pb) {
  const court = loadEditor();
  court.importPlaybook(pb);
  return court.state().doc;
}

export function editorExport(pb) {
  const court = loadEditor();
  court.importPlaybook(pb);
  return court.exportDoc();
}

function main(argv) {
  const [cmd, inp, out] = argv;
  if (!['import', 'export', 'withdoc'].includes(cmd) || !inp || !out) {
    console.error('usage: board_editor.mjs import|export|withdoc <board.playbook.json> <out.json>');
    return 2;
  }
  try {
    const pb = JSON.parse(fs.readFileSync(inp, 'utf8'));
    let res;
    if (cmd === 'import') res = editorImport(pb);
    else if (cmd === 'export') res = editorExport(pb);
    else {
      const doc = editorImport(pb);
      res = {...pb, meta: {...(pb.meta || {}), court: {version: 1, doc,
        provenance: 'reconstructed by the Board editor importer (interactive/playbook/src/court.js importPlaybook) via tools/lab/playbook/board_editor.mjs'}}};
    }
    fs.writeFileSync(out, JSON.stringify(res, null, 1) + '\n');
    return 0;
  } catch (e) {
    console.error(`board_editor: ${e.message}`);
    return 1;
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) process.exitCode = main(process.argv.slice(2));
