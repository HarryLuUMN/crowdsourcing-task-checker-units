const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const platform = path.resolve(process.argv[2] || process.env.CROWDCODE_PLATFORM_ROOT || path.join(__dirname, '../../crowdsource-code-platform'));
const answers = path.resolve(process.argv[3] || path.join(__dirname, 'fixtures'));
const compile = require(path.join(platform, 'node_modules/idyll-compiler'));
const easyChecker = require('../idyll/task1_checker.cjs').check;
const hardChecker = require('../idyll/task2_checker.cjs').check;
const data = ['Books', 'Games', 'Music'].flatMap((category, c) => [[120,145,130,170,185,200], [90,110,150,140,175,190], [100,95,115,125,120,145]][c].map((sales,i) => ({month:`2025-0${i+1}-01`,category,sales})));
const easy = fs.readFileSync(path.join(answers, 'idyll/easy.idyll'), 'utf8');
const hard = fs.readFileSync(path.join(answers, 'idyll/hard.idyll'), 'utf8');
const pass = tests => tests.length > 0 && tests.every(test => test.passed);
const mutated = (source, from, to) => {
  assert.ok(source.includes(from), `Mutation target missing: ${from}`);
  return source.replace(from, to);
};

async function main() {
  let positive = 0;
  let negative = 0;
  const check = async (label, source, checker, expected) => {
    const ast = await compile(source, {spellcheck:false});
    const tests = checker(ast, data);
    assert.equal(pass(tests), expected, `${label}: ${JSON.stringify(tests)}`);
    assert.ok(tests.every(test => ['id','label','passed','message'].every(key => Object.hasOwn(test,key))));
    if (expected) positive++; else negative++;
  };
  await check('easy answer', easy, easyChecker, true);
  await check('easy renamed variables and no role attributes', easy.replace(/quantity/g,'amount').replace(/unitPrice/g,'costEach').replace(/total/g,'bill').replace(/ role:"[^"]+"/g,''), easyChecker, true);
  await check('easy reordered readouts', easy.replace('Quantity: [Display role:"quantity" value:quantity format:".0f" /]\nUnit price: [Display role:"unit-price" value:unitPrice format:"$.2f" /]\nTotal cost: [Display role:"total" value:total format:"$.2f" /]', 'Total cost: [Display value:total /]\nUnit price: [Display value:unitPrice /]\nQuantity: [Display value:quantity /]'), easyChecker, true);
  await check('easy extra useful readout', easy.replace('## Set the Unit Price', 'Chosen quantity: [Display value:quantity /]\n\n## Set the Unit Price'), easyChecker, true);
  await check('easy inline arithmetic', easy.replace('[derived name:"total" value:`quantity * unitPrice` /]', '').replace('role:"total" value:total', 'role:"total" value:`quantity * unitPrice`'), easyChecker, true);
  const branchedEasy = easy.replace('[Display role:"quantity" value:quantity format:".0f" /]', '[Conditional if:`quantity === 0`][Display value:0 /][/Conditional][Conditional if:`quantity > 0`][Display value:quantity /][/Conditional]').replace('[Display role:"total" value:total format:"$.2f" /]', '[Conditional if:`quantity === 0`][Display value:0 /][/Conditional][Conditional if:`quantity > 0`][Display value:total /][/Conditional]');
  await check('easy separate zero and nonzero readout branches', branchedEasy, easyChecker, true);
  for (const [label, from, to] of [
    ['nonreactive total initializer', '[derived name:"total"', '[var name:"total"'],
    ['fixed total', 'value:`quantity * unitPrice`', 'value:0'],
    ['wrong arithmetic', 'quantity * unitPrice', 'quantity + unitPrice'],
    ['one-input total', 'quantity * unitPrice', 'quantity * 5'],
    ['wrong quantity default', 'name:"quantity" value:0', 'name:"quantity" value:1'],
    ['wrong price default', 'name:"unitPrice" value:5', 'name:"unitPrice" value:6'],
    ['aliased controls', 'Range value:unitPrice', 'Range value:quantity'],
    ['disabled price', 'Range value:unitPrice', 'Range disabled:true value:unitPrice'],
    ['wrong quantity step', 'min:0 max:10 step:1', 'min:0 max:10 step:2'],
    ['misplaced control', '## Choose Your Quantity', '## Choose Your Price'],
    ['hidden output', 'Display role:"total"', 'Display hidden:true role:"total"'],
    ['fixed readout', 'role:"unit-price" value:unitPrice', 'role:"unit-price" value:5'],
    ['blank zero total', 'role:"total" value:total', 'role:"total" value:`total || ""`'],
    ['currency-only zero total', 'role:"total" value:total', 'role:"total" value:`total || "$"`'],
  ]) await check(label, mutated(easy, from, to), easyChecker, false);
  const possibleProducts = new Set();
  for (let quantity = 0; quantity <= 10; quantity++) for (let price = 1; price <= 20; price++) possibleProducts.add(quantity * price);
  const productBag = '[Conditional if:`quantity >= 0 && unitPrice >= 1`]\n' + [...possibleProducts].map(value => `[Display value:${value} /]`).join('\n') + '\n[/Conditional]';
  await check('easy bag of every possible fixed total', easy.replace('[Display role:"total" value:total format:"$.2f" /]', productBag), easyChecker, false);

  await check('hard answer without role attributes', hard, hardChecker, true);
  await check('hard renamed variables', hard.replace(/\bstep\b(?=\b(?!:))/g,'chapter').replace(/name:"step"/g,'name:"chapter"').replace(/\bcategory\b/g,'categoryChoice').replace(/row\.categoryChoice/g,'row.category').replace(/color:"categoryChoice"/g,'color:"category"').replace(/\bthreshold\b/g,'cutoff').replace('No sales exceed the cutoff.', 'No sales exceed the threshold.'), hardChecker, true);
  await check('hard selector options with labels', hard.replace('["Books", "Games", "Music"]','[{value:"Music",label:"Music"},{value:"Books",label:"Books"},{value:"Games",label:"Games"}]'), hardChecker, true);
  const stageBranches = ['Overview','Focus','Threshold'].map((label, i) => `[Conditional if:\`step === ${i}\`][Display value:"${label}" /][/Conditional]`).join('\n');
  const branchedStages = hard.replace('[Display value:stageName /]', stageBranches);
  const summaryPair = 'Highlighted observations: [Display value:`highlighted.length` format:".0f" /]\nHighlighted sales total: [Display value:highlightedTotal format:".0f" /]';
  assert.ok(hard.includes(summaryPair));
  const summaryBranches = '[Conditional if:`highlighted.length === 0`]\nHighlighted observations: [Display value:0 /]\nHighlighted sales total: [Display value:0 /]\n[/Conditional]\n[Conditional if:`highlighted.length > 0`]\n' + summaryPair + '\n[/Conditional]';
  await check('hard stage labels in separate conditional branches', branchedStages, hardChecker, true);
  await check('hard summary zero and nonzero branches', hard.replace(summaryPair, summaryBranches), hardChecker, true);
  await check('hard branched stage and summary displays', branchedStages.replace(summaryPair, summaryBranches), hardChecker, true);
  const possibleSummaryValues = new Set([0,1,2,3,4,5,6]);
  for (const category of ['Books','Games','Music']) for (let threshold = 0; threshold <= 500; threshold += 10) {
    possibleSummaryValues.add(data.filter(row => row.category === category && row.sales > threshold).reduce((sum, row) => sum + row.sales, 0));
  }
  const summaryBag = '[Conditional if:`sales.length > 0`]\n' + [...possibleSummaryValues].map(value => `[Display value:${value} /]`).join('\n') + '\n[/Conditional]';
  await check('hard bags of every possible fixed count and total', hard.replace(summaryPair, summaryBag), hardChecker, false);
  for (const [label, from, to] of [
    ['nonreactive chart initializer', '[derived name:"chartData"', '[var name:"chartData"'],
    ['inclusive highlight boundary', 'row.sales > threshold', 'row.sales >= threshold'],
    ['deletes context', 'data:chartData type:"line"', 'data:highlighted type:"line"'],
    ['all categories always', 'step === 0 ? sales : sales.filter(row => row.category === category)', 'sales'],
    ['highlights leak to Focus', 'step === 2 ? chartData.filter', 'step >= 1 ? chartData.filter'],
    ['wrong stage label', 'step === 1 ? "Focus"', 'step === 1 ? "Overview"'],
    ['wrong total', 'sum + row.sales', 'sum + 1'],
    ['empty message always', 'if:`highlighted.length === 0`', 'if:true'],
    ['empty message hidden', 'if:`highlighted.length === 0`', 'if:false'],
    ['summary leaks to every stage', 'if:`step === 2`', 'if:true'],
    ['wrong category default', 'name:"category" value:"Books"', 'name:"category" value:"Games"'],
    ['wrong threshold default', 'name:"threshold" value:150', 'name:"threshold" value:140'],
    ['wrong step initial', 'name:"step" value:0', 'name:"step" value:1'],
    ['disabled selector', 'Select value:category', 'Select disabled:true value:category'],
    ['wrong step index', '[Step index:2]', '[Step index:3]'],
    ['hidden chart', '[Chart data:', '[Chart hidden:true data:'],
    ['frozen input', '[Range value:threshold', '[Range value:150'],
    ['blank count at zero', 'value:`highlighted.length`', 'value:`highlighted.length || ""`'],
    ['blank total at zero', 'value:highlightedTotal', 'value:`highlightedTotal || ""`'],
    ['currency-only count at zero', 'value:`highlighted.length`', 'value:`highlighted.length || "$"`'],
    ['currency-only total at zero', 'value:highlightedTotal', 'value:`highlightedTotal || "$"`'],
  ]) await check(label, mutated(hard, from, to), hardChecker, false);
  await check('hard both summaries blank at zero', hard.replace('value:`highlighted.length`', 'value:`highlighted.length || ""`').replace('value:highlightedTotal', 'value:`highlightedTotal || ""`'), hardChecker, false);
  await check('hard all stage names shown simultaneously', hard.replace('[Display value:stageName /]', '[Display value:"Overview" /] [Display value:"Focus" /] [Display value:"Threshold" /]'), hardChecker, false);
  await check('stage section disappears', hard.replace('[Step index:1]', '[Conditional if:`step === 1`]\n[Step index:1]').replace('[/Step]\n[Step index:2]', '[/Step]\n[/Conditional]\n[Step index:2]'), hardChecker, false);
  const duplicate = hard.replace('No sales exceed the threshold.', 'No sales exceed the threshold. No sales exceed the threshold.');
  await check('duplicate empty message', duplicate, hardChecker, false);
  for (const [label, replacement] of [['unsafe statement','(()=>{return []})()'],['unsafe constructor','sales.constructor("return process")()']]) {
    await check(label, hard.replace('step === 0 ? sales : sales.filter(row => row.category === category)', replacement), hardChecker, false);
  }
  console.log(JSON.stringify({passed:true,positive_cases:positive,negative_cases:negative,easy_state_combinations:220,hard_state_combinations:765}));
}
main().catch(error => {console.error(error);process.exitCode=1;});
