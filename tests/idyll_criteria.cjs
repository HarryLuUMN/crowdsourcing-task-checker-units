const {test} = require('node:test');
const {assertCriterion} = require('./idyll_criteria_support.cjs');

// Explicit names let Node and VS Code run or debug one criterion/polarity pair.
test('easy/controls/pass', async () => { await assertCriterion('easy', 'controls', 'pass'); });
test('easy/controls/fail', async () => { await assertCriterion('easy', 'controls', 'fail'); });
test('easy/placement/pass', async () => { await assertCriterion('easy', 'placement', 'pass'); });
test('easy/placement/fail', async () => { await assertCriterion('easy', 'placement', 'fail'); });
test('easy/reactive-declarations/pass', async () => { await assertCriterion('easy', 'reactive-declarations', 'pass'); });
test('easy/reactive-declarations/fail', async () => { await assertCriterion('easy', 'reactive-declarations', 'fail'); });
test('easy/visible-controls/pass', async () => { await assertCriterion('easy', 'visible-controls', 'pass'); });
test('easy/visible-controls/fail', async () => { await assertCriterion('easy', 'visible-controls', 'fail'); });
test('easy/reactive-results/pass', async () => { await assertCriterion('easy', 'reactive-results', 'pass'); });
test('easy/reactive-results/fail', async () => { await assertCriterion('easy', 'reactive-results', 'fail'); });

test('hard/layout/pass', async () => { await assertCriterion('hard', 'layout', 'pass'); });
test('hard/layout/fail', async () => { await assertCriterion('hard', 'layout', 'fail'); });
test('hard/controls/pass', async () => { await assertCriterion('hard', 'controls', 'pass'); });
test('hard/controls/fail', async () => { await assertCriterion('hard', 'controls', 'fail'); });
test('hard/reactive-declarations/pass', async () => { await assertCriterion('hard', 'reactive-declarations', 'pass'); });
test('hard/reactive-declarations/fail', async () => { await assertCriterion('hard', 'reactive-declarations', 'fail'); });
test('hard/chart-stages/pass', async () => { await assertCriterion('hard', 'chart-stages', 'pass'); });
test('hard/chart-stages/fail', async () => { await assertCriterion('hard', 'chart-stages', 'fail'); });
test('hard/stage-name/pass', async () => { await assertCriterion('hard', 'stage-name', 'pass'); });
test('hard/stage-name/fail', async () => { await assertCriterion('hard', 'stage-name', 'fail'); });
test('hard/highlight-summary/pass', async () => { await assertCriterion('hard', 'highlight-summary', 'pass'); });
test('hard/highlight-summary/fail', async () => { await assertCriterion('hard', 'highlight-summary', 'fail'); });
test('hard/empty-message/pass', async () => { await assertCriterion('hard', 'empty-message', 'pass'); });
test('hard/empty-message/fail', async () => { await assertCriterion('hard', 'empty-message', 'fail'); });
test('hard/state-preservation/pass', async () => { await assertCriterion('hard', 'state-preservation', 'pass'); });
test('hard/state-preservation/fail', async () => { await assertCriterion('hard', 'state-preservation', 'fail'); });
