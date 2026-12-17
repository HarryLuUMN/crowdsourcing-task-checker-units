const {test} = require('node:test');
const {assertCriterion} = require('./idyll_criteria_support.cjs');

// Each pair uses a complete article, then changes one part of that article.
// Keep the two named tests separate so either can be selected in the debugger.
function pair(task, criterion, from, to) {
  test(`${task}/${criterion}/pass`, () => assertCriterion(task, criterion));
  test(`${task}/${criterion}/fail`, () => assertCriterion(task, criterion, from, to));
}

// Shopping calculator
pair('easy', 'program', 'quantity * unitPrice', 'quantity * missingPrice');
pair('easy', 'controls', '## Choose Your Quantity', '## Other Settings');
pair('easy', 'quantity-value', 'name:"quantity" value:0', 'name:"quantity" value:1');
pair('easy', 'quantity-min', 'min:0', 'min:1');
pair('easy', 'quantity-max', 'max:10', 'max:9');
pair('easy', 'quantity-step', 'max:10 step:1', 'max:10 step:2');
pair('easy', 'price-placement', '## Set the Unit Price', '## Other Settings');
pair('easy', 'price-value', 'name:"unitPrice" value:5', 'name:"unitPrice" value:6');
pair('easy', 'price-min', 'min:1', 'min:0');
pair('easy', 'price-max', 'max:20', 'max:19');
pair('easy', 'price-step', 'max:20 step:1', 'max:20 step:2');
pair('easy', 'independent-price', 'Range value:unitPrice', 'Range value:quantity');
pair('easy', 'independent-quantity', 'Range value:quantity', 'Range value:unitPrice');
pair('easy', 'display-quantity', 'role:"quantity" value:quantity', 'role:"quantity" value:0');
pair('easy', 'display-price', 'role:"unit-price" value:unitPrice', 'role:"unit-price" value:5');
pair('easy', 'reactive-results', 'quantity * unitPrice', 'quantity * unitPrice * 2');
pair('easy', 'zero-total', 'quantity * unitPrice', 'quantity === 0 ? 1 : quantity * unitPrice');
pair('easy', 'quantity-updates-total', 'quantity * unitPrice', '2 * unitPrice');
pair('easy', 'price-updates-total', 'quantity * unitPrice', 'quantity * 5');
pair('easy', 'placement', '## Review Your Total', '## Subtotal');

// Sales story, layout and controls
const select = '[Select value:category options:`["Books", "Games", "Music"]` /]';
const range = '[Range value:threshold min:0 max:500 step:10 /]';
const resetSelect = select.replace('value:category', 'value:"Books"');
const resetRange = range.replace('value:threshold', 'value:150');
const chartData = 'step === 0 ? sales : sales.filter(row => row.category === category)';
const withoutJune = 'sales.filter(row => row.month !== "2025-06-01")';
const selected = 'sales.filter(row => row.category === category)';
const count = 'Highlighted observations: [Display value:`highlighted.length` format:".0f" /]';
const total = 'Highlighted sales total: [Display value:highlightedTotal format:".0f" /]';
const thresholdOnly = '[Conditional if:`step === 2`]';
const emptyMessage = 'No sales exceed the threshold.';

pair('hard', 'program', 'source:"sales-data.json"', 'source:"missing.json"');
pair('hard', 'layout', '[Step index:2]', '[Step index:3]');
pair('hard', 'pinned-chart', '[Chart data:chartData type:"line" x:"month" y:"sales" color:"category" highlight:highlighted /]', '');
pair('hard', 'controls', 'Select value:category', 'Select disabled:true value:category');
pair('hard', 'monthly-sales', 'type:"line"', 'type:"point"');
pair('hard', 'colors', 'color:"category"', 'color:"category" focus:"Books"');
pair('hard', 'stage-name', 'step === 1 ? "Focus"', 'step === 1 ? "Overview"');
pair('hard', 'categories', '["Books", "Games", "Music"]', '["Books", "Games"]');
pair('hard', 'default-category', 'name:"category" value:"Books"', 'name:"category" value:"Music"');
pair('hard', 'keep-target', range,
  `[Conditional if:\`category === "Books"\`]${range}[/Conditional]` +
  `[Conditional if:\`category !== "Books"\`]${resetRange}[/Conditional]`);
pair('hard', 'default-target', 'name:"threshold" value:150', 'name:"threshold" value:140');
pair('hard', 'min-target', 'min:0', 'min:10');
pair('hard', 'max-target', 'max:500', 'max:490');
pair('hard', 'target-step', 'step:10', 'step:5');
pair('hard', 'keep-category', select,
  `[Conditional if:\`threshold === 150\`]${select}[/Conditional]` +
  `[Conditional if:\`threshold !== 150\`]${resetSelect}[/Conditional]`);

// Each section shows a different set of rows or highlights.
pair('hard', 'overview-categories', chartData, selected);
pair('hard', 'overview-months', chartData, `step === 0 ? ${withoutJune} : ${selected}`);
pair('hard', 'overview-highlights', 'step === 2 ? chartData.filter', 'step !== 1 ? chartData.filter');
pair('hard', 'focus-category', 'step === 0 ? sales', 'step !== 2 ? sales');
pair('hard', 'focus-months', chartData,
  `step === 1 ? sales.filter(row => row.category === category && row.month !== "2025-06-01") : ${chartData}`);
pair('hard', 'focus-highlights', 'step === 2 ? chartData.filter', 'step >= 1 ? chartData.filter');
pair('hard', 'threshold-category', 'step === 0 ? sales', 'step !== 1 ? sales');
pair('hard', 'threshold-months', chartData,
  `step === 2 ? sales.filter(row => row.category === category && row.month !== "2025-06-01") : ${chartData}`);
pair('hard', 'above-target', 'row.sales > threshold', 'row.sales > threshold + 10');
pair('hard', 'chart-stages', 'row.sales > threshold', 'row.sales >= threshold');
pair('hard', 'below-target', 'row.sales > threshold', 'row.sales !== threshold');

// Summary readouts, including empty and nonempty selections
pair('hard', 'highlight-count', 'value:`highlighted.length`', 'value:`highlighted.length * 2`');
pair('hard', 'highlight-summary', 'sum + row.sales', 'sum + 1');
pair('hard', 'zero-count', 'value:`highlighted.length`', 'value:`highlighted.length || ""`');
pair('hard', 'zero-total', 'value:highlightedTotal', 'value:`highlightedTotal || ""`');
pair('hard', 'empty-message', emptyMessage, `${emptyMessage} ${emptyMessage}`);
pair('hard', 'hide-message', 'if:`highlighted.length === 0`', 'if:true');
pair('hard', 'threshold-count', `${thresholdOnly}\n${count}`, `${count}\n${thresholdOnly}`);
pair('hard', 'threshold-total', `${thresholdOnly}\n${count}\n${total}`, `${total}\n${thresholdOnly}\n${count}`);
pair('hard', 'threshold-message', thresholdOnly, `[Conditional if:\`step === 1\`]${emptyMessage}[/Conditional]\n${thresholdOnly}`);

// Scrolling and live updates
pair('hard', 'scroll-forward', 'step === 0 ? sales', 'step !== 2 ? sales');
pair('hard', 'scroll-back', 'step === 2 ? chartData.filter', 'step >= 1 ? chartData.filter');
pair('hard', 'scroll-category', select,
  `[Conditional if:\`step === 0\`]${select}[/Conditional]` +
  `[Conditional if:\`step !== 0\`]${resetSelect}[/Conditional]`);
pair('hard', 'scroll-target', range,
  `[Conditional if:\`step === 0\`]${range}[/Conditional]` +
  `[Conditional if:\`step !== 0\`]${resetRange}[/Conditional]`);
pair('hard', 'change-category', 'row.category === category', 'row.category === "Books"');
pair('hard', 'change-target', 'row.sales > threshold', 'row.sales > 150');
