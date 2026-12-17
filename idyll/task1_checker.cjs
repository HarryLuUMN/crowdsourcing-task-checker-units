const {createScalarModel} = require('../shared/idyll_scalar_model.cjs');
const formatNumber = require('d3-format').format;

function check(ast, data) {
  const article = {};
  const program = checkProgram(ast, article);
  if (!program.passed) return [program];

  const {quantity, price, states} = article;
  const tests = [program, checkQuantityPlacement(quantity)];
  if (quantity) {
    tests.push(checkQuantityStart(quantity), checkQuantityMin(quantity),
      checkQuantityMax(quantity), checkQuantityStep(quantity));
  }
  tests.push(checkPricePlacement(price));
  if (price) {
    tests.push(checkPriceStart(price), checkPriceMin(price),
      checkPriceMax(price), checkPriceStep(price));
  }

  // Missing inputs have no meaningful combinations to try.
  if (!quantity?.binding || !price?.binding) return tests;
  tests.push(checkIndependentPrice(article), checkIndependentQuantity(article));
  if (!states) return tests;

  const quantityResult = checkDisplayedQuantity(article);
  const priceResult = checkDisplayedPrice(article);
  const separateInputs = quantityResult.passed && priceResult.passed;
  return [
    ...tests, quantityResult, priceResult,
    checkTotal(article, separateInputs), checkZeroTotal(article, separateInputs),
    checkQuantityUpdatesTotal(article), checkPriceUpdatesTotal(article),
    checkResultPlacement(article),
  ];
}

/** Your article runs without errors. */
function checkProgram(ast, article) {
  // Use the bounded Idyll model for all 11 × 20 choices. A var initializer
  // runs just once, so a calculation reading a slider there would be stale.
  try {
    const model = createScalarModel(ast);
    const layout = inspectArticle(ast);
    article.sections = layout.sections;
    article.controlCount = model.controls.length;
    article.quantity = findSlider(model, layout, 'choose your quantity', 0, 10);
    article.price = findSlider(model, layout, 'set the unit price', 1, 20);

    const q = article.quantity?.binding;
    const p = article.price?.binding;
    if (q && p && q !== p && article.controlCount === 2) {
      for (const variable of layout.declarations) {
        const reads = new Set();
        model.evaluate(variable.properties.value, {[q]: 0, [p]: 5}, new Set(), reads);
        if (reads.has(q) || reads.has(p)) {
          return test('program', 'Your article runs without errors.', false,
            'Make calculations update as the sliders move instead of calculating them only when the article opens.');
        }
      }
      sampleCalculator(article, model, layout);
    }
    return test('program', 'Your article runs without errors.', true);
  } catch {
    return test('program', 'Your article runs without errors.', false,
      'Check the calculator code so it runs for every quantity and price.');
  }
}

/** The quantity slider appears under “Choose Your Quantity.” */
function checkQuantityPlacement(slider) {
  // Check its heading and binding, then look for hidden or disabled states.
  return sliderPlacement(slider, 'controls', 'quantity', 'Choose Your Quantity');
}

/** The quantity slider starts at 0. */
function checkQuantityStart(slider) {
  // Read the value before simulating the first slider movement.
  return test('quantity-value', 'The quantity slider starts at 0.', slider.initial.value === 0,
    'Start the quantity slider at 0.');
}

/** The minimum quantity is 0. */
function checkQuantityMin(slider) {
  // Zero must stay selectable at every price.
  return sliderSetting(slider, 'quantity', 'min', 0);
}

/** The maximum quantity is 10. */
function checkQuantityMax(slider) {
  // Check the upper bound initially and after both controls change.
  return sliderSetting(slider, 'quantity', 'max', 10);
}

/** The quantity slider moves in steps of 1. */
function checkQuantityStep(slider) {
  // Range defaults to one item when step is omitted.
  return sliderSetting(slider, 'quantity', 'step', 1);
}

/** The price slider appears under “Set the Unit Price.” */
function checkPricePlacement(slider) {
  // Locate the bound price control in its own section across every selection.
  return sliderPlacement(slider, 'price-placement', 'price', 'Set the Unit Price');
}

/** The price slider starts at $5. */
function checkPriceStart(slider) {
  // Resolve the initial value from the price slider's own variable.
  return test('price-value', 'The price slider starts at $5.', slider.initial.value === 5,
    'Start the price slider at $5.');
}

/** The minimum price is $1. */
function checkPriceMin(slider) {
  // The minimum must remain one dollar for every quantity.
  return sliderSetting(slider, 'price', 'min', 1);
}

/** The maximum price is $20. */
function checkPriceMax(slider) {
  // Verify the price ceiling at load and throughout the sweep.
  return sliderSetting(slider, 'price', 'max', 20);
}

/** The price slider moves in steps of $1. */
function checkPriceStep(slider) {
  // Accept the default unit increment and explicit one-dollar steps.
  return sliderSetting(slider, 'price', 'step', 1);
}

/** Changing the quantity does not change the selected price. */
function checkIndependentPrice({controlCount, quantity, price}) {
  // In this model moving a control writes only its bound variable.
  return test('independent-price', 'Changing the quantity keeps the selected price.',
    controlCount === 2 && quantity.binding !== price.binding,
    'Give the price its own slider so changing the quantity keeps the price unchanged.');
}

/** Changing the price does not change the selected quantity. */
function checkIndependentQuantity({controlCount, quantity, price}) {
  // Reject a shared variable or extra writer that can overwrite the quantity.
  return test('independent-quantity', 'Changing the price keeps the selected quantity.',
    controlCount === 2 && price.binding !== quantity.binding,
    'Give the quantity its own slider so changing the price keeps the quantity unchanged.');
}

/** The displayed quantity matches the quantity slider. */
function checkDisplayedQuantity(article) {
  // Every selection needs a visible number that tracks the quantity input.
  return test('display-quantity', 'The displayed quantity matches the quantity slider.',
    hasOutput(article, 'quantity'), 'Show the quantity selected on the quantity slider.');
}

/** The displayed unit price matches the price slider. */
function checkDisplayedPrice(article) {
  // Require a price-dependent display with the right value in every state.
  return test('display-price', 'The displayed unit price matches the price slider.',
    hasOutput(article, 'price'), 'Show the price selected on the price slider.');
}

/** The total cost equals the selected quantity multiplied by the unit price. */
function checkTotal({states, candidates}, separateInputs) {
  // For positive quantities compare against quantity × price. When both inputs
  // are displayed, the product must occupy its own display even for 1 × price.
  const correct = states.every(state => {
    if (state.quantity === 0) return true;
    if (separateInputs) return hasDistinctTotal(state, candidates);
    return state.matches.total.some(id => candidates.total.has(id));
  });
  return test('reactive-results', 'The total cost equals the quantity multiplied by the unit price.',
    correct, 'Multiply the selected quantity by the selected unit price to show the total cost.');
}

/** The total cost is $0 when the quantity is 0. */
function checkZeroTotal({states, candidates}, separateInputs) {
  // At every price, allow a separate zero branch that reads only the quantity.
  const correct = states.filter(state => state.quantity === 0).every(state => {
    if (separateInputs) return hasDistinctTotal(state, candidates);
    return possibleTotals(state, candidates).some(([id]) => state.matches.total.includes(id));
  });
  return test('zero-total', 'The total cost is $0 when the quantity is 0.', correct,
    'Show $0 for the total when the quantity is 0.');
}

/** Changing the quantity immediately updates the total cost. */
function checkQuantityUpdatesTotal({states, candidates}) {
  // Each block has 20 prices. Compare the same price one quantity earlier.
  const updates = states.every((state, i) => state.quantity === 0 ||
    totalChanges(states[i - PRICE_COUNT], state, candidates));
  return test('quantity-updates-total', 'Changing the quantity immediately updates the total cost.',
    updates, 'Update the total cost whenever the quantity changes.');
}

/** Changing the unit price immediately updates the total cost. */
function checkPriceUpdatesTotal({states, candidates}) {
  // Adjacent prices must change the total unless the basket is empty.
  const updates = states.every((state, i) => state.quantity === 0 || state.price === 1 ||
    totalChanges(states[i - 1], state, candidates));
  return test('price-updates-total', 'Changing the unit price immediately updates the total cost.',
    updates, 'Update the total cost whenever the price changes for a nonzero quantity.');
}

/** The quantity, unit price, and total cost remain visible under “Review Your Total.” */
function checkResultPlacement(article) {
  // Count visible numbers in the review section and check each identifiable
  // output there. A wrong formula already gets its own feedback above.
  const inReview = id => article.sections.get(id) === 'review your total';
  const outputs = ['quantity', 'price', 'total'].filter(key => hasOutput(article, key));
  const placed = article.states.every(({values, matches}) =>
    [...values.keys()].filter(inReview).length >= 3 &&
    outputs.every(key => matches[key].some(id => article.candidates[key].has(id) && inReview(id))));
  return test('placement', 'The quantity, unit price, and total remain visible under “Review Your Total.”',
    placed, 'Keep the quantity, unit price, and total visible under “Review Your Total.”');
}

function test(id, label, passed, hint) {
  return {id, label, passed: Boolean(passed), message: passed ? 'Requirement satisfied.' : hint};
}

function sliderPlacement(slider, id, name, section) {
  const placed = slider?.section === section.toLowerCase() && slider.binding && !slider.initial.disabled;
  const available = placed && slider.samples.every(sample => sample.visible && !sample.disabled);
  return test(id, `The ${name} slider appears under “${section}.”`, available,
    placed ? `Keep the ${name} slider available for every selection.` : `Add a working ${name} slider under “${section}.”`);
}

function sliderSetting(slider, name, key, target) {
  const setting = {min: 'minimum', max: 'maximum', step: 'step size'}[key];
  const amount = name === 'price' ? `$${target}` : String(target);
  const correct = sample => sample[key] === target || (key === 'step' && sample.step === undefined);
  const label = key === 'step' ? `The ${name} slider moves in steps of ${amount}.` : `The ${setting} ${name} is ${amount}.`;
  const hint = key === 'step' ? `Make the ${name} slider move in steps of ${amount}.` : `Set the ${setting} ${name} to ${amount}.`;
  return test(`${name}-${key}`, label, correct(slider.initial) && slider.samples.every(correct),
    correct(slider.initial) ? `Keep the ${name} slider’s ${setting} at ${amount} for every selection.` : hint);
}

const kind = node => String(node.name || '').toLowerCase().replace(/-/g, '');
const PRICE_COUNT = 20;

function inspectArticle(ast) {
  const sections = new Map();
  const ancestors = new Map();
  const displays = [];
  const declarations = [];
  let heading = '';
  let nodes = 0;
  const text = node => node.type === 'textnode' ? node.value : (node.children || []).map(text).join(' ');
  function inspect(node, parents) {
    if (!node || typeof node !== 'object' || ++nodes > 3000 || parents.length > 60) {
      throw Error('Program structure exceeds the supported limit.');
    }
    for (const key of Object.keys(node.properties || {})) {
      if (['style', 'class', 'classname', 'hidden', 'inert', 'aria-hidden', 'dangerouslysetinnerhtml'].includes(key.toLowerCase()) || /^on/i.test(key)) {
        throw Error('Use visible, unstyled built-in components without event handlers.');
      }
    }
    if (/^h[12]$/.test(kind(node))) heading = text(node).trim().toLowerCase();
    sections.set(node.id, heading);
    ancestors.set(node.id, parents);
    if (node.type === 'var') declarations.push(node);
    if (['display', 'dynamic'].includes(kind(node))) displays.push(node);
    for (const child of node.children || []) inspect(child, [...parents, node]);
  }
  inspect(ast, []);
  return {sections, ancestors, displays, declarations};
}

function findSlider(model, layout, heading, min, max) {
  const sliders = model.controls.filter(node => kind(node) === 'range');
  const prop = (node, key, state = {}) => model.evaluate(node.properties?.[key], state);
  // Match the bounds first so swapping the controls produces a placement hint.
  const node = sliders.find(s => prop(s, 'min') === min && prop(s, 'max') === max) ||
    sliders.find(s => layout.sections.get(s.id) === heading);
  if (!node) return null;

  const value = node.properties?.value;
  const binding = value?.type === 'variable' && model.mutable.has(value.value) ? value.value : null;
  const settings = state => ({
    min: prop(node, 'min', state), max: prop(node, 'max', state),
    step: prop(node, 'step', state), disabled: prop(node, 'disabled', state),
  });
  return {
    binding, section: layout.sections.get(node.id),
    initial: {...settings({}), value: prop(node, 'value')},
    samples: [],
    sample(state, visibleControls) {
      this.samples.push({...settings(state), visible: visibleControls.has(node.id)});
    },
  };
}

function isVisible(node, parents, model, inputs) {
  return parents.every(parent => {
    if (kind(parent) === 'conditional') return Boolean(model.evaluate(parent.properties?.if, inputs));
    if (kind(parent) !== 'switch') return true;
    const value = model.evaluate(parent.properties?.value, inputs);
    const children = parent.children || [];
    const chosen = children.find(child => kind(child) === 'case' && model.evaluate(child.properties?.test, inputs) === value)
      || children.find(child => kind(child) === 'default');
    return chosen === node || parents.includes(chosen);
  });
}

function readDisplay(node, parents, model, inputs) {
  const reads = new Set();
  const property = kind(node) === 'dynamic' && node.properties?.display
    ? node.properties.display : node.properties?.value || node.properties?.var;
  const raw = model.evaluate(property, inputs, new Set(), reads);
  // A literal 0 can depend on quantity through its enclosing conditional.
  for (const parent of parents) {
    if (kind(parent) === 'conditional') model.evaluate(parent.properties?.if, inputs, new Set(), reads);
    if (kind(parent) === 'switch') model.evaluate(parent.properties?.value, inputs, new Set(), reads);
  }
  const format = model.evaluate(node.properties?.format, inputs) || '0.2f';
  const rendered = typeof raw === 'number' ? formatNumber(format)(raw) : String(raw);
  const text = rendered.replace(/[$,]/g, '').trim();
  return {value: text ? Number(text) : NaN, reads};
}

function sampleCalculator(article, model, layout) {
  const q = article.quantity.binding;
  const p = article.price.binding;
  const displayIds = layout.displays.map(node => node.id);
  const candidates = {
    quantity: new Set(displayIds), price: new Set(displayIds),
    total: new Set(displayIds), zero: new Set(displayIds),
  };
  const states = [];
  for (let quantity = 0; quantity <= 10; quantity++) {
    for (let price = 1; price <= PRICE_COUNT; price++) {
      const inputs = {[q]: quantity, [p]: price};
      const {visibleControls} = model.render(inputs);
      article.quantity.sample(inputs, visibleControls);
      article.price.sample(inputs, visibleControls);

      const values = new Map();
      const matches = {quantity: [], price: [], total: []};
      for (const node of layout.displays) {
        const parents = layout.ancestors.get(node.id);
        if (!isVisible(node, parents, model, inputs)) continue;
        const {value, reads} = readDisplay(node, parents, model, inputs);
        if (Number.isFinite(value)) values.set(node.id, value);

        // A display can represent a field only if it tracks that field in
        // every state where it is visible. This rules out lists of constants.
        function match(field, target, reactive, pool = candidates[field]) {
          if (reactive && Math.abs(value - target) < 0.011) matches[field].push(node.id);
          else pool.delete(node.id);
        }
        match('quantity', quantity, reads.has(q));
        match('price', price, reads.has(p));
        match('total', quantity * price, reads.has(q) && (quantity === 0 || reads.has(p)),
          quantity === 0 ? candidates.zero : candidates.total);
      }
      states.push({quantity, price, matches, values});
    }
  }
  article.states = states;
  article.candidates = candidates;
}

function hasOutput({states, candidates}, key) {
  return states.every(state => state.matches[key].some(id => candidates[key].has(id)));
}

function hasDistinctTotal({matches, quantity}, candidates) {
  const totals = quantity === 0 ? candidates.zero : candidates.total;
  return matches.quantity.some(q => candidates.quantity.has(q) &&
    matches.price.some(p => candidates.price.has(p) && p !== q &&
      matches.total.some(id => totals.has(id) && id !== p && id !== q)));
}

// An incorrect formula can still react. Include unmatched numbers other than
// the input displays so a wrong result alone does not imply a frozen total.
function possibleTotals({values, matches}, candidates) {
  return [...values].filter(([id]) =>
    (matches.total.includes(id) && candidates.total.has(id)) ||
    (!candidates.quantity.has(id) && !candidates.price.has(id)));
}

function totalChanges(before, after, candidates) {
  return possibleTotals(before, candidates).some(([id, value]) => {
    if (after.values.has(id)) return after.values.get(id) !== value;
    return possibleTotals(after, candidates).some(([, next]) => next !== value);
  });
}

module.exports = {check};
