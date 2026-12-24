// Node ESM hook (lab, read-only helper): lets `node --experimental-strip-types` load engine modules that import .json
// without `with {type: 'json'}` (the bundler accepts them; plain node does not). Usage: node --import ./json_hook.mjs ...
import {registerHooks} from 'node:module';
registerHooks({
  load(url, context, nextLoad) {
    if (url.endsWith('.json')) return nextLoad(url, {...context, importAttributes: {...context.importAttributes, type: 'json'}});
    return nextLoad(url, context);
  },
});
