// Only the Penrose API and its live layout state need JavaScript.
const fs = require("node:fs");
const path = require("node:path");
const {createRequire} = require("node:module");
const {pathToFileURL} = require("node:url");
const fromPlatform = createRequire(path.join(process.cwd(), "package.json"));

for (const method of ["log", "info", "debug", "warn"]) {
  console[method] = console.error;
}

let dom;

async function run(request) {
  if (request.style !== undefined) {
    const {JSDOM} = fromPlatform("jsdom");
    dom = new JSDOM("<!doctype html><html><body></body></html>");
    globalThis.window = dom.window;
    globalThis.document = dom.window.document;
    globalThis.DOMParser = dom.window.DOMParser;
    globalThis.XMLSerializer = dom.window.XMLSerializer;
  }
  const core = await import(pathToFileURL(fromPlatform.resolve("@penrose/core")).href);
  function unwrap(result, type) {
    if (result.isOk()) return result.value;
    const error = new Error(core.showError(result.error));
    error.penroseType = type || result.error.errorType;
    throw error;
  }

  const domain = unwrap(core.compileDomain(request.domain));
  const substance = unwrap(core.compileSubstance(request.source, domain));
  const output = {
    objects: Object.fromEntries(substance.objs),
    statements: substance.ast.statements,
  };
  if (request.style === undefined) {
    output.original = unwrap(core.parseSubstance(request.source)).statements;
    return output;
  }

  let state = unwrap(await core.compile({
    substance: request.source, domain: request.domain,
    style: request.style, variation: request.variation,
  }));
  const deadline = Date.now() + request.layoutMillis;
  let rounds = 0;
  while (!core.isOptimized(state) || !core.finalStage(state)) {
    if (Date.now() >= deadline || rounds++ >= request.maxRounds) {
      return {error: {type: "OptimizationTimeout"}};
    }
    if (core.isOptimized(state)) state = core.nextStage(state);
    state = unwrap(core.step(state, {until: () => Date.now() >= deadline}), "OptimizationError");
  }
  const svg = await core.toSVG(state, async () => undefined, "autodsl");
  output.svg = svg.outerHTML;
  output.labels = Object.fromEntries(substance.labels);
  output.shapes = state.computeShapes(state.varyingValues);
  return output;
}

run(JSON.parse(fs.readFileSync(0, "utf8")))
  .then(data => process.stdout.write(JSON.stringify(data)))
  .catch(error => {
    const type = error.penroseType || "PenroseError";
    process.stdout.write(JSON.stringify({error: {type, message: error.message}}));
  })
  .finally(() => dom?.window.close());
