// The libraries are local and pinned. Only the supplied sales file is available.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const sandbox = {console: {log() {}, warn() {}, error() {}}, setTimeout, clearTimeout, structuredClone};
vm.createContext(sandbox);
for (const file of ['vega-5.30.0.min.js', 'vega-lite-5.21.0.min.js']) {
  const library = path.join(input.platform, 'static/vendor', file);
  vm.runInContext(fs.readFileSync(library, 'utf8'), sandbox);
}
const {vega, vegaLite} = sandbox;
const units = [];
const parameters = [];
let view;

function markType(node) {
  return typeof node.mark === 'string' ? node.mark : node.mark?.type;
}

function collect(node) {
  if (!node || typeof node !== 'object') return;
  if (Array.isArray(node.params)) parameters.push(...node.params);
  if (node.mark) units.push(node);
  for (const key of ['vconcat', 'hconcat', 'concat', 'layer']) {
    for (const child of node[key] || []) collect(child);
  }
}

function suppliedData(node) {
  let found = false;
  function walk(value) {
    if (!value || typeof value !== 'object') return;
    if ('datasets' in value) throw Error('Load the sales data from /sales-data.json.');
    if (value.data) {
      if (JSON.stringify(value.data) !== JSON.stringify({url: '/sales-data.json'})) {
        throw Error('Use /sales-data.json as the data source.');
      }
      value.data = {values: input.data};
      found = true;
    }
    for (const child of Object.values(value)) walk(child);
  }
  walk(node);
  if (!found) throw Error('Load /sales-data.json rather than precomputed chart values.');
}

function sceneItems(root = view.scenegraph().root) {
  const items = [];
  function visit(item) {
    items.push(item);
    for (const child of item.items || []) visit(child);
  }
  visit(root);
  return items;
}

function panelTitles(panel) {
  const found = new Set();
  if (!panel) return found;
  for (const item of sceneItems(panel)) {
    if (!String(item.text ?? '').trim()) continue;
    if (item.mark?.role === 'title-text') found.add('title');
    if (item.mark?.role === 'axis-title') {
      const scale = item.mark.group.datum.scale;
      if (/(^|_)x$/.test(scale)) found.add('x');
      if (/(^|_)y$/.test(scale)) found.add('y');
    }
  }
  return found;
}

function definitions(compiled) {
  const found = new Map();
  function visit(marks) {
    for (const mark of marks || []) {
      if (mark.name) found.set(mark.name, mark);
      visit(mark.marks);
    }
  }
  visit(compiled.marks);
  return found;
}

function groupForMark(group, name) {
  if (group.marks?.some(mark => mark.name === name)) return group;
  for (const child of group.marks || []) {
    const found = groupForMark(child, name);
    if (found) return found;
  }
  return null;
}

function channel(item, key, marks) {
  const update = marks.get(item.mark.name)?.encode?.update;
  const encoded = update?.[key] ?? update?.[key + 'c'];
  return encoded?.field ? vega.field(encoded.field)(item.datum) : undefined;
}

function tooltipNumbers(value) {
  if (typeof value === 'number') return [value];
  if (Array.isArray(value)) return value.flatMap(tooltipNumbers);
  if (value && typeof value === 'object') return Object.values(value).flatMap(tooltipNumbers);
  if (typeof value === 'string' && /\d/.test(value)) {
    const number = Number(value.replace(/[^\d.\-]/g, ''));
    return Number.isFinite(number) ? [number] : [];
  }
  return [];
}

function paintAlpha(paint) {
  if (!paint || paint === 'none' || paint === 'transparent') return 0;
  // Parse rgba, hsla, and hex alpha using Vega's own color parser.
  const alpha = vega.expressionFunction('rgb')(paint).opacity;
  return Number.isFinite(alpha) ? alpha : 0;
}

function visibleMark(item) {
  const fill = paintAlpha(item.fill) * (item.fillOpacity ?? 1);
  const stroke = paintAlpha(item.stroke) * (item.strokeOpacity ?? 1) * (item.strokeWidth ?? 0);
  return (item.opacity ?? 1) > 0 && (fill > 0 || stroke > 0);
}

async function render(spec) {
  const compiled = vegaLite.compile(spec).spec;
  view = new vega.View(vega.parse(compiled), {
    renderer: 'none',
    loader: {load: () => Promise.reject(Error('External resources are disabled.'))},
  });
  await view.runAsync();
  return compiled;
}

function rectangle(item) {
  return {x: item.x, y: item.y, width: item.width, height: item.height, painted: visibleMark(item)};
}

function pointEvidence(item, marks) {
  const {month, sales, category} = item.datum;
  const filled = item.fill && item.fill !== 'transparent';
  const opacity = filled ? item.fillOpacity : item.strokeOpacity;
  return {
    month, sales, category,
    x: channel(item, 'x', marks),
    y: channel(item, 'y', marks),
    color: filled ? item.fill : item.stroke,
    alpha: (item.opacity ?? 1) * (opacity ?? 1),
    painted: visibleMark(item),
    size: item.size ?? 0,
    positioned: Number.isFinite(item.x) && Number.isFinite(item.y),
  };
}

function barEvidence(item, marks) {
  const x = channel(item, 'x', marks);
  const y = channel(item, 'y', marks);
  return {
    ...rectangle(item),
    category: typeof x === 'string' ? x : y,
    total: typeof x === 'number' ? x : y,
    tooltip: tooltipNumbers(item.tooltip),
  };
}

async function observe() {
  const spec = input.spec;
  try {
    suppliedData(spec);
  } catch (error) {
    return {dataError: error.message};
  }
  if (input.mode === 'easy') {
    await render(spec);
    const bars = sceneItems().filter(i => i.mark?.role === 'mark' && i.mark.marktype === 'rect');
    return {bars: bars.map(rectangle), titles: [...panelTitles(view.scenegraph().root)]};
  }

  collect(spec);
  const point = units.find(unit => ['point', 'circle', 'square'].includes(markType(unit)));
  const bar = units.find(unit => markType(unit) === 'bar');
  const evidence = {marks: units.map(markType), states: []};
  if (!point || !bar || units.length !== 2) return evidence;

  // Supply names only for unnamed panels, so the runtime can locate their marks.
  point.name ||= 'checker_monthly_scatter';
  bar.name ||= 'checker_category_totals';
  const compiled = await render(spec);
  const marks = definitions(compiled);
  const pointGroup = groupForMark(compiled, `${point.name}_marks`);
  const barGroup = groupForMark(compiled, `${bar.name}_marks`);
  evidence.sharedPanel = pointGroup === barGroup;
  if (evidence.sharedPanel) return evidence;
  const titlesFor = group => panelTitles(sceneItems().find(i => i.mark?.name === group?.name && i.items));
  evidence.scatterTitles = [...titlesFor(pointGroup)];
  evidence.barTitles = [...titlesFor(barGroup)];

  evidence.sliders = parameters.filter(p => p.bind?.input === 'range');
  if (evidence.sliders.length !== 1) return evidence;
  const slider = evidence.sliders[0];
  const brushes = parameters.filter(p => (p.select?.type ?? p.select) === 'interval');
  const brush = brushes.find(p => p.select?.encodings?.length === 1 && p.select.encodings[0] === 'x') || brushes[0];
  evidence.xField = point.encoding?.x?.field;
  if (!brush) return evidence;
  evidence.clear = brush.select.clear;
  const tuple = pointGroup?.signals?.find(signal => signal.name === `${brush.name}_tuple_fields`);
  evidence.fields = tuple?.value;
  // Only inject numeric month intervals into a compatible scatterplot store.
  // A category or y-axis brush cannot be exercised with this simulation.
  const field = evidence.fields?.[0];
  if (evidence.fields?.length !== 1 || field.channel !== 'x' || field.type !== 'R'
      || !evidence.xField || field.field !== evidence.xField) return evidence;

  const store = `${brush.name}_store`;
  function snapshot(threshold, range, phase) {
    const items = sceneItems().filter(item => item.mark?.role === 'mark');
    const points = items.filter(i => i.mark.name === `${point.name}_marks`);
    const bars = items.filter(i => i.mark.name === `${bar.name}_marks`);
    // Clone the store now: later changes mutate the live selection.
    evidence.states.push({
      threshold, range, phase,
      points: points.map(i => pointEvidence(i, marks)),
      bars: bars.map(i => barEvidence(i, marks)),
      store: JSON.parse(JSON.stringify(view.data(store))),
    });
  }
  // An omitted default compares as NaN in Vega, so no price qualifies.
  const initial = Number(slider.value);
  snapshot(Number.isFinite(initial) ? initial : null, null, 'initial');
  // The fractional interval contains no months. It differs from clearing the brush.
  for (const range of [null, [2, 4], [1, 6], [3.2, 3.8]]) {
    const records = range ? [{unit: point.name, fields: evidence.fields, values: [range]}] : [];
    view.change(store, vega.changeset().remove(() => true).insert(records));
    await view.runAsync();
    for (let threshold = 0; threshold <= 250; threshold += 10) {
      view.signal(slider.name, threshold);
      await view.runAsync();
      snapshot(threshold, range, 'slider');
    }
  }
  // Model clearing separately from the configured pointer gesture.
  view.change(store, vega.changeset().remove(() => true));
  view.signal(slider.name, 130);
  await view.runAsync();
  snapshot(130, null, 'cleared');
  return evidence;
}

observe()
  .then(evidence => process.stdout.write(JSON.stringify(evidence)))
  .catch(error => process.stdout.write(JSON.stringify({runtimeError: error.message})))
  .finally(() => view?.finalize());
