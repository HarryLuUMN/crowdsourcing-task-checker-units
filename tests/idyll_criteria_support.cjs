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

async function assertCriterion(task, criterion, from, to) {
  const expected = from === undefined;
  let source = sources[task];
  if (!expected) {
    assert.equal(source.split(from).length, 2, `Expected one fixture match for ${from}`);
    source = source.replace(from, to);
    assert.notEqual(source, sources[task], 'The negative example must change the article.');
  }
  const ast = await compile(source, {spellcheck: false});
  const tests = checkers[task](ast, data);
  const matches = tests.filter(test => test.id === criterion);
  assert.equal(matches.length, 1, `Missing or duplicate ${criterion}: ${JSON.stringify(tests.filter(t => !t.passed))}`);
  assert.equal(matches[0].passed, expected, JSON.stringify(matches[0]));
}

module.exports = {assertCriterion};
