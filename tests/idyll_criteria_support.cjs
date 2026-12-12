const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const platform = path.resolve(process.env.CROWDCODE_PLATFORM_ROOT || path.join(__dirname, '../../crowdsource-code-platform'));
const compile = require(path.join(platform, 'node_modules/idyll-compiler'));
const fixtures = path.join(__dirname, 'fixtures/idyll');
const sources = {
  easy: fs.readFileSync(path.join(fixtures, 'easy.idyll'), 'utf8'),
  hard: fs.readFileSync(path.join(fixtures, 'hard.idyll'), 'utf8'),
};
const data = JSON.parse(fs.readFileSync(path.join(fixtures, 'sales-data.json'), 'utf8'));
const checkers = {
  easy: require('../idyll/task1_checker.cjs').check,
  hard: require('../idyll/task2_checker.cjs').check,
};

function replace(source, from, to) {
  assert.ok(source.includes(from), `Missing fixture mutation target: ${from}`);
  return source.replace(from, to);
}

// Each negative makes one small, named change to a complete local source fixture.
// A test checks its requested criterion directly, never merely the overall pass.
function failingSource(task, criterion) {
  const source = sources[task];
  if (task === 'easy') {
    switch (criterion) {
      case 'controls': return replace(source, 'min:0 max:10 step:1', 'min:0 max:9 step:1');
      case 'placement': return replace(source, '## Choose Your Quantity', '## Choose Your Price');
      case 'reactive-declarations': return replace(source, '[derived name:"total"', '[var name:"total"');
      case 'visible-controls': return replace(source, '[Range value:quantity min:0 max:10 step:1 /]', '[Conditional if:`quantity > 0`][Range value:quantity min:0 max:10 step:1 /][/Conditional]');
      case 'reactive-results': return replace(source, 'quantity * unitPrice', 'quantity + unitPrice');
      default: throw Error(`Unknown easy criterion: ${criterion}`);
    }
  }
  if (task === 'hard') {
    switch (criterion) {
      case 'layout': return replace(replace(source, '[Pinned]', '[Div]'), '[/Pinned]', '[/Div]');
      case 'controls': return replace(source, 'name:"threshold" value:150', 'name:"threshold" value:140');
      case 'reactive-declarations': return replace(source, '[derived name:"chartData"', '[var name:"chartData"');
      case 'chart-stages': return replace(source, 'row.sales > threshold', 'row.sales >= threshold');
      case 'stage-name': return replace(source, 'step === 1 ? "Focus"', 'step === 1 ? "Overview"');
      case 'highlight-summary': return replace(source, 'sum + row.sales', 'sum + 1');
      case 'empty-message': return replace(source, 'if:`highlighted.length === 0`', 'if:false');
      case 'state-preservation': return replace(replace(source, '[Step index:1]', '[Conditional if:`step === 1`]\n[Step index:1]'), '[/Step]\n[Step index:2]', '[/Step]\n[/Conditional]\n[Step index:2]');
      default: throw Error(`Unknown hard criterion: ${criterion}`);
    }
  }
  throw Error(`Unknown task: ${task}`);
}

async function assertCriterion(task, criterion, polarity) {
  assert.ok(['pass', 'fail'].includes(polarity), 'Choose pass or fail.');
  const source = polarity === 'pass' ? sources[task] : failingSource(task, criterion);
  const ast = await compile(source, {spellcheck:false});
  const tests = checkers[task](ast, data);
  const matches = tests.filter(test => test.id === criterion);
  assert.equal(matches.length, 1, `${task}/${criterion}/${polarity}: named criterion must exist exactly once: ${JSON.stringify(tests)}`);
  assert.equal(matches[0].passed, polarity === 'pass', `${task}/${criterion}/${polarity}: ${JSON.stringify(matches[0])}`);
}

module.exports = {assertCriterion};
