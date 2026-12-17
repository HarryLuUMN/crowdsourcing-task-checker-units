const {createScalarModel} = require('../shared/idyll_scalar_model.cjs');
const formatNumber = require('d3-format').format;

function check(ast, data) {
  const article = {};
  const program = checkProgram(ast, article);
  const tests = [program];
  if (!program.passed) {
    return tests;
  }

  const quantity = article.quantity;
  const price = article.price;
  tests.push(checkQuantityPlacement(quantity));
  if (quantity) {
    tests.push(checkQuantityStart(quantity));
    tests.push(checkQuantityMin(quantity));
    tests.push(checkQuantityMax(quantity));
    tests.push(checkQuantityStep(quantity));
  }

  tests.push(checkPricePlacement(price));
  if (price) {
    tests.push(checkPriceStart(price));
    tests.push(checkPriceMin(price));
    tests.push(checkPriceMax(price));
    tests.push(checkPriceStep(price));
  }

  // Only simulate both inputs when each slider has its own writable variable.
  if (!quantity?.binding || !price?.binding) {
    return tests;
  }
  tests.push(checkIndependentPrice(article));
  tests.push(checkIndependentQuantity(article));
  if (!article.states) {
    return tests;
  }

  const quantityResult = checkDisplayedQuantity(article);
  const priceResult = checkDisplayedPrice(article);
  const separateInputs = quantityResult.passed && priceResult.passed;
  tests.push(quantityResult);
  tests.push(priceResult);
  tests.push(checkTotal(article, separateInputs));
  tests.push(checkZeroTotal(article, separateInputs));
  tests.push(checkQuantityUpdatesTotal(article));
  tests.push(checkPriceUpdatesTotal(article));
  tests.push(checkResultPlacement(article));
  return tests;
}

/** Your article runs without errors. */
function checkProgram(ast, article) {
  // Set up the calculator once. Invalid expressions can fail on any of the 220 inputs.
  let passed = true;
  let hint = '';
  try {
    const model = createScalarModel(ast);
    const layout = inspectArticle(ast);
    article.sections = layout.sections;
    article.controlCount = model.controls.length;
    article.quantity = findSlider(model, layout, 'choose your quantity', 0, 10);
    article.price = findSlider(model, layout, 'set the unit price', 1, 20);

    const quantityName = article.quantity?.binding;
    const priceName = article.price?.binding;
    const bothBound = quantityName && priceName;
    if (bothBound && quantityName !== priceName && article.controlCount === 2) {
      // A variable initializer runs only once. A total calculated there would freeze.
      const initialInputs = {[quantityName]: 0, [priceName]: 5};
      for (const variable of layout.declarations) {
        const reads = new Set();
        model.evaluate(variable.properties.value, initialInputs, new Set(), reads);
        if (reads.has(quantityName) || reads.has(priceName)) {
          passed = false;
          hint = 'Make calculations update as the sliders move instead of calculating them only when the article opens.';
          break;
        }
      }
      if (passed) {
        sampleCalculator(article, model, layout);
      }
    }
  } catch {
    passed = false;
    hint = 'Check the calculator code so it runs for every quantity and price.';
  }

  const result = test('program', 'Your article runs without errors.', passed, hint);
  return result;
}

/** The quantity slider appears under “Choose Your Quantity.” */
function checkQuantityPlacement(slider) {
  // Check the heading and binding first, then try every slider combination.
  let passed = true;
  let hint = 'Add a working quantity slider under “Choose Your Quantity.”';
  if (!slider || slider.section !== 'choose your quantity') {
    passed = false;
  } else if (!slider.binding || slider.initial.disabled) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (!sample.visible || sample.disabled) {
        passed = false;
        hint = 'Keep the quantity slider available for every selection.';
        break;
      }
    }
  }

  const result = test('controls', 'The quantity slider appears under “Choose Your Quantity.”', passed, hint);
  return result;
}

/** The quantity slider starts at 0. */
function checkQuantityStart(slider) {
  // Read the quantity before either slider has moved.
  const initialValue = slider.initial.value;
  let passed = true;
  if (initialValue !== 0) {
    passed = false;
  }
  const hint = 'Start the quantity slider at 0.';

  const result = test('quantity-value', 'The quantity slider starts at 0.', passed, hint);
  return result;
}

/** The minimum quantity is 0. */
function checkQuantityMin(slider) {
  // Check the initial minimum and whether it changes as the reader moves either slider.
  let passed = true;
  let hint = 'Set the minimum quantity to 0.';
  if (slider.initial.min !== 0) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (sample.min !== 0) {
        passed = false;
        hint = 'Keep the quantity slider’s minimum at 0 for every selection.';
        break;
      }
    }
  }

  const result = test('quantity-min', 'The minimum quantity is 0.', passed, hint);
  return result;
}

/** The maximum quantity is 10. */
function checkQuantityMax(slider) {
  // Check the initial maximum and whether it changes as the reader moves either slider.
  let passed = true;
  let hint = 'Set the maximum quantity to 10.';
  if (slider.initial.max !== 10) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (sample.max !== 10) {
        passed = false;
        hint = 'Keep the quantity slider’s maximum at 10 for every selection.';
        break;
      }
    }
  }

  const result = test('quantity-max', 'The maximum quantity is 10.', passed, hint);
  return result;
}

/** The quantity slider moves in steps of 1. */
function checkQuantityStep(slider) {
  // Check the initial step size and whether it changes as the reader moves either slider.
  let passed = true;
  let hint = 'Make the quantity slider move in steps of 1.';
  // An omitted step uses the built-in increment of 1.
  if (slider.initial.step !== undefined && slider.initial.step !== 1) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (sample.step !== undefined && sample.step !== 1) {
        passed = false;
        hint = 'Keep the quantity slider’s step size at 1 for every selection.';
        break;
      }
    }
  }

  const result = test('quantity-step', 'The quantity slider moves in steps of 1.', passed, hint);
  return result;
}

/** The price slider appears under “Set the Unit Price.” */
function checkPricePlacement(slider) {
  // Check the heading and binding first, then try every slider combination.
  let passed = true;
  let hint = 'Add a working price slider under “Set the Unit Price.”';
  if (!slider || slider.section !== 'set the unit price') {
    passed = false;
  } else if (!slider.binding || slider.initial.disabled) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (!sample.visible || sample.disabled) {
        passed = false;
        hint = 'Keep the price slider available for every selection.';
        break;
      }
    }
  }

  const result = test('price-placement', 'The price slider appears under “Set the Unit Price.”', passed, hint);
  return result;
}

/** The price slider starts at $5. */
function checkPriceStart(slider) {
  // Read the price before either slider has moved.
  const initialValue = slider.initial.value;
  let passed = true;
  if (initialValue !== 5) {
    passed = false;
  }
  const hint = 'Start the price slider at $5.';

  const result = test('price-value', 'The price slider starts at $5.', passed, hint);
  return result;
}

/** The minimum price is $1. */
function checkPriceMin(slider) {
  // Check the initial minimum and whether it changes as the reader moves either slider.
  let passed = true;
  let hint = 'Set the minimum price to $1.';
  if (slider.initial.min !== 1) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (sample.min !== 1) {
        passed = false;
        hint = 'Keep the price slider’s minimum at $1 for every selection.';
        break;
      }
    }
  }

  const result = test('price-min', 'The minimum price is $1.', passed, hint);
  return result;
}

/** The maximum price is $20. */
function checkPriceMax(slider) {
  // Check the initial maximum and whether it changes as the reader moves either slider.
  let passed = true;
  let hint = 'Set the maximum price to $20.';
  if (slider.initial.max !== 20) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (sample.max !== 20) {
        passed = false;
        hint = 'Keep the price slider’s maximum at $20 for every selection.';
        break;
      }
    }
  }

  const result = test('price-max', 'The maximum price is $20.', passed, hint);
  return result;
}

/** The price slider moves in steps of $1. */
function checkPriceStep(slider) {
  // Check the initial step size and whether it changes as the reader moves either slider.
  let passed = true;
  let hint = 'Make the price slider move in steps of $1.';
  // An omitted step uses the built-in increment of 1.
  if (slider.initial.step !== undefined && slider.initial.step !== 1) {
    passed = false;
  } else {
    for (const sample of slider.samples) {
      if (sample.step !== undefined && sample.step !== 1) {
        passed = false;
        hint = 'Keep the price slider’s step size at $1 for every selection.';
        break;
      }
    }
  }

  const result = test('price-step', 'The price slider moves in steps of $1.', passed, hint);
  return result;
}

/** Changing the quantity does not change the selected price. */
function checkIndependentPrice(article) {
  // Moving the quantity slider writes to its variable. Check that the price has its own variable.
  let passed = true;
  if (article.controlCount !== 2) {
    passed = false;
  } else if (article.quantity.binding === article.price.binding) {
    passed = false;
  }

  const result = test('independent-price', 'Changing the quantity keeps the selected price.', passed,
    'Give the price its own slider so changing the quantity keeps the price unchanged.');
  return result;
}

/** Changing the price does not change the selected quantity. */
function checkIndependentQuantity(article) {
  // A shared variable lets the price slider overwrite the selected quantity.
  let passed = true;
  if (article.controlCount !== 2) {
    passed = false;
  } else if (article.price.binding === article.quantity.binding) {
    passed = false;
  }

  const result = test('independent-quantity', 'Changing the price keeps the selected quantity.', passed,
    'Give the quantity its own slider so changing the price keeps the quantity unchanged.');
  return result;
}

/** The displayed quantity matches the quantity slider. */
function checkDisplayedQuantity(article) {
  // For each selection, find a visible quantity that also tracks the slider across selections.
  let passed = true;
  for (const state of article.states) {
    let foundQuantity = false;
    for (const displayId of state.matches.quantity) {
      if (article.candidates.quantity.has(displayId)) {
        foundQuantity = true;
        break;
      }
    }
    if (!foundQuantity) {
      passed = false;
      break;
    }
  }

  const result = test('display-quantity', 'The displayed quantity matches the quantity slider.', passed,
    'Show the quantity selected on the quantity slider.');
  return result;
}

/** The displayed unit price matches the price slider. */
function checkDisplayedPrice(article) {
  // A number that matches one price by coincidence fails at other prices.
  let passed = true;
  for (const state of article.states) {
    let foundPrice = false;
    for (const displayId of state.matches.price) {
      if (article.candidates.price.has(displayId)) {
        foundPrice = true;
        break;
      }
    }
    if (!foundPrice) {
      passed = false;
      break;
    }
  }

  const result = test('display-price', 'The displayed unit price matches the price slider.', passed,
    'Show the price selected on the price slider.');
  return result;
}

/** The total cost equals the selected quantity multiplied by the unit price. */
function checkTotal(article, separateInputs) {
  // Check nonempty baskets. At quantity 1 the price and total must still have separate displays.
  let passed = true;
  for (const state of article.states) {
    if (state.quantity === 0) {
      continue;
    }

    const expectedTotal = state.quantity * state.price;
    let foundTotal = false;
    for (const displayId of state.matches.total) {
      if (!article.candidates.total.has(displayId)) {
        continue;
      }
      const displayedTotal = state.values.get(displayId);
      if (Math.abs(displayedTotal - expectedTotal) >= 0.011) {
        continue;
      }
      if (separateInputs && !hasSeparateInputDisplays(state, article.candidates, displayId)) {
        continue;
      }
      foundTotal = true;
      break;
    }
    if (!foundTotal) {
      passed = false;
      break;
    }
  }

  const result = test('reactive-results', 'The total cost equals the quantity multiplied by the unit price.',
    passed, 'Multiply the selected quantity by the selected unit price to show the total cost.');
  return result;
}

/** The total cost is $0 when the quantity is 0. */
function checkZeroTotal(article, separateInputs) {
  // Check every price with an empty basket. The article may use a separate display for zero.
  let passed = true;
  for (const state of article.states) {
    if (state.quantity !== 0) {
      continue;
    }

    let foundZero = false;
    if (separateInputs) {
      for (const displayId of state.matches.total) {
        if (!article.candidates.zero.has(displayId)) {
          continue;
        }
        if (hasSeparateInputDisplays(state, article.candidates, displayId)) {
          foundZero = true;
          break;
        }
      }
    } else {
      // If an input display is missing, still grade the total on its own.
      for (const [displayId, amount] of possibleTotals(state, article.candidates)) {
        if (Math.abs(amount) < 0.011 && state.matches.total.includes(displayId)) {
          foundZero = true;
          break;
        }
      }
    }
    if (!foundZero) {
      passed = false;
      break;
    }
  }

  const result = test('zero-total', 'The total cost is $0 when the quantity is 0.', passed,
    'Show $0 for the total when the quantity is 0.');
  return result;
}

/** Changing the quantity immediately updates the total cost. */
function checkQuantityUpdatesTotal(article) {
  // The samples group 20 prices per quantity. Go back one group to keep the same price.
  let passed = true;
  for (let index = 0; index < article.states.length; index++) {
    const current = article.states[index];
    if (current.quantity === 0) {
      continue;
    }
    const previous = article.states[index - PRICE_COUNT];
    if (!totalChanges(previous, current, article.candidates)) {
      passed = false;
      break;
    }
  }

  const result = test('quantity-updates-total', 'Changing the quantity immediately updates the total cost.',
    passed, 'Update the total cost whenever the quantity changes.');
  return result;
}

/** Changing the unit price immediately updates the total cost. */
function checkPriceUpdatesTotal(article) {
  // Compare adjacent prices at a fixed quantity. An empty basket always costs zero.
  let passed = true;
  for (let index = 0; index < article.states.length; index++) {
    const current = article.states[index];
    if (current.quantity === 0 || current.price === 1) {
      continue;
    }
    const previous = article.states[index - 1];
    if (!totalChanges(previous, current, article.candidates)) {
      passed = false;
      break;
    }
  }

  const result = test('price-updates-total', 'Changing the unit price immediately updates the total cost.',
    passed, 'Update the total cost whenever the price changes for a nonzero quantity.');
  return result;
}

/** The quantity, unit price, and total cost remain visible under “Review Your Total.” */
function checkResultPlacement(article) {
  // Only assign a number to a field if it tracks that field across all selections.
  // This keeps a wrong calculation from also producing a misleading placement error.
  const identifiableFields = [];
  for (const field of ['quantity', 'price', 'total']) {
    let alwaysPresent = true;
    for (const state of article.states) {
      let foundField = false;
      for (const displayId of state.matches[field]) {
        if (article.candidates[field].has(displayId)) {
          foundField = true;
          break;
        }
      }
      if (!foundField) {
        alwaysPresent = false;
        break;
      }
    }
    if (alwaysPresent) {
      identifiableFields.push(field);
    }
  }

  let passed = true;
  for (const state of article.states) {
    const reviewDisplays = new Set();
    for (const displayId of state.values.keys()) {
      if (article.sections.get(displayId) === 'review your total') {
        reviewDisplays.add(displayId);
      }
    }
    if (reviewDisplays.size < 3) {
      passed = false;
      break;
    }

    for (const field of identifiableFields) {
      let foundInReview = false;
      for (const displayId of state.matches[field]) {
        if (reviewDisplays.has(displayId) && article.candidates[field].has(displayId)) {
          foundInReview = true;
          break;
        }
      }
      if (!foundInReview) {
        passed = false;
        break;
      }
    }
    if (!passed) {
      break;
    }
  }

  const result = test('placement', 'The quantity, unit price, and total remain visible under “Review Your Total.”',
    passed, 'Keep the quantity, unit price, and total visible under “Review Your Total.”');
  return result;
}

function test(id, label, passed, hint) {
  let message = hint;
  if (passed) {
    message = 'Requirement satisfied.';
  }
  return {id, label, passed: Boolean(passed), message};
}

function hasSeparateInputDisplays(state, candidates, totalId) {
  for (const quantityId of state.matches.quantity) {
    if (quantityId === totalId || !candidates.quantity.has(quantityId)) {
      continue;
    }
    for (const priceId of state.matches.price) {
      if (priceId === totalId || priceId === quantityId) {
        continue;
      }
      if (candidates.price.has(priceId)) {
        return true;
      }
    }
  }
  return false;
}


const PRICE_COUNT = 20;

function kind(node) {
  const name = String(node.name || '');
  const normalizedName = name.toLowerCase().replace(/-/g, '');
  return normalizedName;
}

function headingText(node) {
  if (node.type === 'textnode') {
    return node.value;
  }

  const parts = [];
  for (const child of node.children || []) {
    const text = headingText(child);
    parts.push(text);
  }
  const text = parts.join(' ');
  return text;
}

function inspectArticle(ast) {
  const sections = new Map();
  const ancestors = new Map();
  const displays = [];
  const declarations = [];
  const unsupportedProperties = [
    'style', 'class', 'classname', 'hidden', 'inert', 'aria-hidden', 'dangerouslysetinnerhtml',
  ];
  let heading = '';
  let nodeCount = 0;

  function inspect(node, parents) {
    nodeCount++;
    if (!node || typeof node !== 'object' || nodeCount > 3000 || parents.length > 60) {
      throw Error('Program structure exceeds the supported limit.');
    }
    for (const key of Object.keys(node.properties || {})) {
      const property = key.toLowerCase();
      if (unsupportedProperties.includes(property) || property.startsWith('on')) {
        throw Error('Use visible, unstyled built-in components without event handlers.');
      }
    }

    // Remember the most recent heading and the components surrounding each item.
    const component = kind(node);
    if (component === 'h1' || component === 'h2') {
      heading = headingText(node).trim().toLowerCase();
    }
    sections.set(node.id, heading);
    ancestors.set(node.id, parents);
    if (node.type === 'var') {
      declarations.push(node);
    }
    if (component === 'display' || component === 'dynamic') {
      displays.push(node);
    }
    for (const child of node.children || []) {
      inspect(child, [...parents, node]);
    }
  }

  inspect(ast, []);
  return {sections, ancestors, displays, declarations};
}

function readSliderSettings(node, model, inputs) {
  const properties = node.properties || {};
  const min = model.evaluate(properties.min, inputs);
  const max = model.evaluate(properties.max, inputs);
  const step = model.evaluate(properties.step, inputs);
  const disabled = model.evaluate(properties.disabled, inputs);
  return {min, max, step, disabled};
}

function findSlider(model, layout, heading, min, max) {
  // Match the bounds first so swapping the controls produces a placement hint.
  let slider = null;
  let sliderUnderHeading = null;
  for (const control of model.controls) {
    if (kind(control) !== 'range') {
      continue;
    }
    const minimum = model.evaluate(control.properties?.min, {});
    if (minimum === min) {
      const maximum = model.evaluate(control.properties?.max, {});
      if (maximum === max) {
        slider = control;
        break;
      }
    }
    if (!sliderUnderHeading && layout.sections.get(control.id) === heading) {
      sliderUnderHeading = control;
    }
  }
  if (!slider) {
    slider = sliderUnderHeading;
  }
  if (!slider) {
    return null;
  }

  let binding = null;
  const value = slider.properties?.value;
  if (value?.type === 'variable' && model.mutable.has(value.value)) {
    binding = value.value;
  }
  const section = layout.sections.get(slider.id);
  const initial = readSliderSettings(slider, model, {});
  initial.value = model.evaluate(value, {});
  const samples = [];
  return {node: slider, binding, section, initial, samples};
}

function isVisible(node, parents, model, inputs) {
  for (const parent of parents) {
    const component = kind(parent);
    if (component === 'conditional') {
      const showContent = model.evaluate(parent.properties?.if, inputs);
      if (!showContent) {
        return false;
      }
    }
    if (component !== 'switch') {
      continue;
    }

    // A switch shows its first matching case, or its default if no case matches.
    const value = model.evaluate(parent.properties?.value, inputs);
    let chosen = null;
    let defaultCase = null;
    for (const child of parent.children || []) {
      const childType = kind(child);
      if (childType === 'case') {
        const caseValue = model.evaluate(child.properties?.test, inputs);
        if (caseValue === value) {
          chosen = child;
          break;
        }
      }
      if (childType === 'default' && !defaultCase) {
        defaultCase = child;
      }
    }
    if (!chosen) {
      chosen = defaultCase;
    }
    if (chosen !== node && !parents.includes(chosen)) {
      return false;
    }
  }
  return true;
}

function readDisplay(node, parents, model, inputs) {
  const reads = new Set();
  const properties = node.properties || {};
  let property = properties.value || properties.var;
  if (kind(node) === 'dynamic' && properties.display) {
    property = properties.display;
  }
  const raw = model.evaluate(property, inputs, new Set(), reads);

  // A literal 0 can depend on quantity through its enclosing conditional.
  for (const parent of parents) {
    if (kind(parent) === 'conditional') {
      model.evaluate(parent.properties?.if, inputs, new Set(), reads);
    }
    if (kind(parent) === 'switch') {
      model.evaluate(parent.properties?.value, inputs, new Set(), reads);
    }
  }

  const format = model.evaluate(properties.format, inputs) || '0.2f';
  let rendered;
  if (typeof raw === 'number') {
    const formatValue = formatNumber(format);
    rendered = formatValue(raw);
  } else {
    rendered = String(raw);
  }
  const text = rendered.replace(/[$,]/g, '').trim();
  let value = NaN;
  if (text !== '') {
    value = Number(text);
  }
  return {value, reads};
}

function sampleCalculator(article, model, layout) {
  const quantityName = article.quantity.binding;
  const priceName = article.price.binding;
  const displayIds = [];
  for (const display of layout.displays) {
    displayIds.push(display.id);
  }
  const candidates = {
    quantity: new Set(displayIds),
    price: new Set(displayIds),
    total: new Set(displayIds),
    zero: new Set(displayIds),
  };

  const states = [];
  for (let quantity = 0; quantity <= 10; quantity++) {
    for (let price = 1; price <= PRICE_COUNT; price++) {
      const inputs = {[quantityName]: quantity, [priceName]: price};
      const {visibleControls} = model.render(inputs);
      for (const slider of [article.quantity, article.price]) {
        const sample = readSliderSettings(slider.node, model, inputs);
        sample.visible = visibleControls.has(slider.node.id);
        slider.samples.push(sample);
      }

      const values = new Map();
      const matches = {quantity: [], price: [], total: []};
      for (const node of layout.displays) {
        const parents = layout.ancestors.get(node.id);
        if (!isVisible(node, parents, model, inputs)) {
          continue;
        }
        const {value, reads} = readDisplay(node, parents, model, inputs);
        if (Number.isFinite(value)) {
          values.set(node.id, value);
        }

        // A display can represent a field only if it tracks that field in
        // every state where it is visible. This rules out lists of constants.
        const readsQuantity = reads.has(quantityName);
        const readsPrice = reads.has(priceName);
        if (readsQuantity && Math.abs(value - quantity) < 0.011) {
          matches.quantity.push(node.id);
        } else {
          candidates.quantity.delete(node.id);
        }
        if (readsPrice && Math.abs(value - price) < 0.011) {
          matches.price.push(node.id);
        } else {
          candidates.price.delete(node.id);
        }

        // A zero total may be shown separately without reading the unit price.
        const expectedTotal = quantity * price;
        const correctTotal = Math.abs(value - expectedTotal) < 0.011;
        if (quantity === 0) {
          if (readsQuantity && correctTotal) {
            matches.total.push(node.id);
          } else {
            candidates.zero.delete(node.id);
          }
        } else if (readsQuantity && readsPrice && correctTotal) {
          matches.total.push(node.id);
        } else {
          candidates.total.delete(node.id);
        }
      }
      states.push({quantity, price, matches, values});
    }
  }
  article.states = states;
  article.candidates = candidates;
}

// An incorrect formula can still react. Include unmatched numbers other than
// the input displays so a wrong result alone does not imply a frozen total.
function possibleTotals(state, candidates) {
  const totals = [];
  for (const [id, value] of state.values) {
    const matchesTotal = state.matches.total.includes(id) && candidates.total.has(id);
    const isInput = candidates.quantity.has(id) || candidates.price.has(id);
    if (matchesTotal || !isInput) {
      totals.push([id, value]);
    }
  }
  return totals;
}

function totalChanges(before, after, candidates) {
  const previousTotals = possibleTotals(before, candidates);
  const nextTotals = possibleTotals(after, candidates);
  for (const [id, value] of previousTotals) {
    if (after.values.has(id)) {
      const nextValue = after.values.get(id);
      if (nextValue !== value) {
        return true;
      }
      continue;
    }

    // A conditional may replace the old display with a different one.
    for (const [, nextValue] of nextTotals) {
      if (nextValue !== value) {
        return true;
      }
    }
  }
  return false;
}

module.exports = {check};
