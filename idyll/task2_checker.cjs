const {createModel, kind, sameRows, empty, test} = require('../shared/idyll_model.cjs');

const CATEGORIES = ['Books', 'Games', 'Music'];
const STAGES = ['Overview', 'Focus', 'Threshold'];

function check(ast, data) {
  try {
    const story = inspectArticle(ast, data);

    // A missing component cannot be exercised. Report only the prerequisites
    // that can be checked before simulating any scrolling or control changes.
    const layout = checkLayout(story);
    const chart = checkPinnedChart(story);
    const controls = checkControls(story);
    const bindings = checkKeepTarget(story);
    if (!layout.passed || !chart.passed || !controls.passed || !bindings.passed) {
      const results = [checkProgram(), layout, chart, controls];
      if (controls.passed && story.stepVar && !bindings.passed) results.push(bindings);
      return results;
    }

    const program = checkProgram(story);
    if (!program.passed) return [program];
    const views = simulateScrolling(story, data);
    const overview = views.filter(view => view.stage === 0);
    const focus = views.filter(view => view.stage === 1);
    const threshold = views.filter(view => view.stage === 2);
    const summaries = identifySummaries(views);

    return [
      program,
      checkLayout(story, views),
      checkPinnedChart(story, views),
      checkControls(story, views),
      checkMonthlySales(views),
      checkCategoryColors(views),
      checkStageName(views),
      checkCategoryOptions(story, views),
      checkDefaultCategory(story),
      checkKeepTarget(story, views),
      checkDefaultTarget(story),
      checkMinimumTarget(views),
      checkMaximumTarget(views),
      checkTargetStep(views),
      checkKeepCategory(views),
      checkOverviewCategories(overview),
      checkOverviewMonths(overview, data),
      checkOverviewHighlights(overview),
      checkFocusCategory(focus),
      checkFocusMonths(focus),
      checkFocusHighlights(focus),
      checkThresholdCategory(threshold),
      checkThresholdMonths(threshold),
      checkAboveTarget(threshold),
      checkEqualTarget(threshold),
      checkBelowTarget(threshold),
      checkHighlightCount(summaries),
      checkHighlightTotal(summaries),
      checkZeroCount(summaries),
      checkZeroTotal(summaries),
      checkEmptyMessage(threshold),
      checkHideMessage(threshold),
      checkThresholdCount(summaries),
      checkThresholdTotal(summaries),
      checkThresholdMessage(views),
      checkScrollForward(views),
      checkScrollBack(views),
      checkScrollCategory(story, views),
      checkScrollTarget(story, views),
      checkChangeCategory(views),
      checkChangeTarget(threshold),
    ];
  } catch (error) {
    return [checkProgram(null, error)];
  }
}

/** Your article runs without errors. */
function checkProgram(story, error) {
  // Report model errors. A variable initialized from a control would also freeze
  // on the initial value because only derived expressions update in the browser.
  if (error) {
    const message = /dataset|Unknown variable: sales/.test(error.message)
      ? 'Load the supplied sales-data.json file for the chart.'
      : 'Check that your article runs in all three sections for every category and sales target.';
    return test('program', 'Your article runs without errors.', false, message);
  }
  const passed = !story || story.variables.every(node => {
    const dependencies = story.defaults.read(node.properties?.value).accessed;
    return ![story.stepVar, story.categoryVar, story.targetVar].some(name => dependencies.has(name));
  });
  return test('program', 'Your article runs without errors.', passed,
    'Make the article update as readers scroll or change a setting instead of calculating the results only when the article opens.');
}

/** The article includes the three sections in the correct order — Overview, Focus, and Threshold. */
function checkLayout(story, views = []) {
  // Match each numbered heading to its scroll index and recheck visible steps after each change.
  const {scrollers, scroll, steps, pinned, defaults, stepVar} = story;
  const startsInOrder = scrollers.length === 1 && stepVar && defaults.read(scroll.properties.step).value === 0 &&
    steps.length === 3 && steps.every((step, i) =>
      inside(step, scroll) && !inside(step, pinned[0]?.node) &&
      defaults.read(step.node.properties.index).value === i && hasHeading(step.node, STAGES[i]));
  const passed = startsInOrder && views.every(view =>
    view.scrollerCount === 1 && view.steps.length === 3 &&
    view.steps.every((step, i) => step.props.index === i && inside(step, scroll)));
  return test('layout', 'The article shows Overview, Focus, and Threshold in order.', passed,
    startsInOrder ? 'Keep Overview, Focus, and Threshold in that order for every selection.'
      : 'Use the supplied headings and scroll from Overview to Focus to Threshold, starting at Overview.');
}

/** The line chart stays visible on the right as readers scroll. */
function checkPinnedChart(story, views = []) {
  // Check that one chart belongs to the scroller's pinned region and remains visible there.
  const {pinned, scroll, charts} = story;
  const passed = pinned.length === 1 && inside(pinned[0], scroll) &&
    charts.length === 1 && inside(charts[0], pinned[0].node) &&
    views.every(view => view.pinnedCount === 1 && inside(view.chart, pinned[0].node));
  return test('pinned-chart', 'The chart stays visible on the right.', passed,
    views.length ? 'Keep the chart on the right as readers scroll.'
      : 'Keep one chart on the right as readers scroll.');
}

/** Both controls stay visible as readers scroll. */
function checkControls(story, views = []) {
  // Look for one enabled selector and one enabled slider in the same pinned region.
  const {pinned, scroll} = story;
  const bothVisible = ({selects, ranges}) => selects.length === 1 && ranges.length === 1 &&
    [selects[0], ranges[0]].every(item => !item.props.disabled && inside(item, pinned[0].node));
  const passed = pinned.length === 1 && inside(pinned[0], scroll) && bothVisible(story) && views.every(bothVisible);
  return test('controls', 'Both controls stay visible as readers scroll.', passed,
    views.length ? 'Keep both controls available next to the chart as readers scroll.'
      : 'Keep both working controls next to the chart as readers scroll.');
}

/** The chart shows sales over time. */
function checkMonthlySales(views) {
  // Require a line drawn from the sales dataset with month and sales axes and no reference series.
  const passed = views.every(({chart}) => chart && chart.props.type === 'line' &&
    (chart.props.x ?? 'month') === 'month' && (chart.props.y ?? 'sales') === 'sales' &&
    chart.dependencies.data?.has('sales') && empty(chart.props.reference));
  return test('monthly-sales', 'The chart shows sales over time.', passed,
    'Use a line chart to show monthly sales from sales-data.json.');
}

/** Different product categories are shown in different colors. */
function checkCategoryColors(views) {
  // The built-in chart gives each category its own color unless focus fades other series.
  const passed = views.every(({chart}) =>
    chart && (chart.props.color ?? 'category') === 'category' && !chart.props.focus);
  return test('colors', 'Different categories appear in different colors.', passed,
    'Give each category a different color without fading any of them.');
}

/** The current section’s name is displayed correctly. */
function checkStageName(views) {
  // Compare the single visible stage readout to the section requested by the scroller.
  const passed = views.every(({stageLabels, stage}) =>
    stageLabels.length === 1 && stageLabels[0] === STAGES[stage]);
  return test('stage-name', 'The current section’s name is displayed correctly.', passed,
    'Show the name of the current section next to the chart.');
}

/** Readers can choose between Books, Games, and Music. */
function checkCategoryOptions(story, views) {
  // Accept strings or matching label/value options bound to the same category variable.
  const passed = views.every(({select}) => {
    const options = select?.props.options || [];
    const values = options.map(option => typeof option === 'string' ? option : option.value);
    return values.length === 3 && CATEGORIES.every(name => values.includes(name)) &&
      options.every(option => typeof option === 'string' || (option.label ?? option.value) === option.value) &&
      binding(story.model, select.node.properties.value) === story.categoryVar;
  });
  return test('categories', 'Readers can choose between Books, Games, and Music.', passed,
    'Let readers choose Books, Games, or Music.');
}

/** Books is selected when the article first opens. */
function checkDefaultCategory(story) {
  // Read the selector before applying any simulated input.
  const passed = story.selects[0].props.value === 'Books';
  return test('default-category', 'Books is selected when the article opens.', passed,
    'Start with Books selected.');
}

/** Changing the category does not reset the sales target. */
function checkKeepTarget(story, views = []) {
  // The section and both inputs need distinct mutable bindings. Check the slider
  // still reads the requested target for every category.
  const variables = [story.categoryVar, story.targetVar, story.stepVar];
  const independent = variables.every(Boolean) && new Set(variables).size === 3;
  const passed = independent && views.every(({range, target}) => range?.props.value === target);
  return test('keep-target', 'Changing the category keeps the selected sales target.', passed,
    independent ? 'Keep the selected sales target when the category changes.'
      : 'Let readers change the category and sales target independently of each other and the current section.');
}

/** The slider starts at $150. */
function checkDefaultTarget(story) {
  // Read the slider before applying any simulated input.
  const passed = story.ranges[0].props.value === 150;
  return test('default-target', 'The slider starts at $150.', passed,
    'Start the slider at $150.');
}

/** The minimum sales target is $0. */
function checkMinimumTarget(views) {
  // Check the lower bound in every section and control state.
  const passed = views.every(({range}) => range?.props.min === 0);
  return test('min-target', 'The minimum sales target is $0.', passed,
    'Set the lowest sales target to $0.');
}

/** The maximum sales target is $500. */
function checkMaximumTarget(views) {
  // Check the upper bound in every section and control state.
  const passed = views.every(({range}) => range?.props.max === 500);
  return test('max-target', 'The maximum sales target is $500.', passed,
    'Set the highest sales target to $500.');
}

/** The slider moves in $10 increments. */
function checkTargetStep(views) {
  // Inspect the actual slider increment as readers scroll and change categories.
  const passed = views.every(({range}) => range?.props.step === 10);
  return test('target-step', 'The slider moves in $10 increments.', passed,
    'Make the slider move in steps of $10.');
}

/** Changing the sales target does not reset the selected category. */
function checkKeepCategory(views) {
  // Compare the selector's value with the requested category at every slider setting.
  const passed = views.every(({select, category}) => select?.props.value === category);
  return test('keep-category', 'Changing the sales target keeps the selected category.', passed,
    'Keep the selected category when the sales target changes.');
}

/** The chart shows all three product categories. */
function checkOverviewCategories(overview) {
  // Find at least one plotted record for each of Books, Games and Music.
  const passed = overview.every(({rows}) =>
    CATEGORIES.every(name => rows.some(row => row.category === name)));
  return test('overview-categories', 'Overview shows all three categories.', passed,
    'Show Books, Games, and Music together in Overview.');
}

/** The chart shows all six months of sales for each category. */
function checkOverviewMonths(overview, data) {
  // Compare the plotted records with all 18 supplied category/month/sales triples.
  const passed = overview.every(({rows}) => sameRows(rows, data));
  return test('overview-months', 'Overview shows all six months for each category.', passed,
    'Show all six months of sales for each category in Overview.');
}

/** No months are highlighted. */
function checkOverviewHighlights(overview) {
  // Inspect the highlighted rows each time Overview is visited.
  const passed = overview.every(({marks}) => marks.length === 0);
  return test('overview-highlights', 'No months are highlighted in Overview.', passed,
    'Remove all highlights from Overview.');
}

/** The chart shows only the selected category. */
function checkFocusCategory(focus) {
  // In Focus, reject an empty line or any point from another category.
  const passed = focus.every(({category, rows}) =>
    rows.length > 0 && rows.every(row => row.category === category));
  return test('focus-category', 'Focus shows only the selected category.', passed,
    'Show only the selected category in Focus.');
}

/** All six months of sales remain visible. */
function checkFocusMonths(focus) {
  // Compare the selected series to its six source records on both visits to Focus.
  const passed = focus.every(({category, rows, selected}) =>
    sameRows(rows.filter(row => row.category === category), selected));
  return test('focus-months', 'Focus shows all six months of sales.', passed,
    'Keep all six months of sales visible in Focus.');
}

/** No months are highlighted. */
function checkFocusHighlights(focus) {
  // Require no highlighted rows before or after visiting Threshold.
  const passed = focus.every(({marks}) => marks.length === 0);
  return test('focus-highlights', 'No months are highlighted in Focus.', passed,
    'Remove all highlights from Focus.');
}

/** The chart shows only the selected category. */
function checkThresholdCategory(threshold) {
  // In Threshold, reject an empty line or any point from another category.
  const passed = threshold.every(({category, rows}) =>
    rows.length > 0 && rows.every(row => row.category === category));
  return test('threshold-category', 'Threshold shows only the selected category.', passed,
    'Show only the selected category in Threshold.');
}

/** All six months of sales remain visible. */
function checkThresholdMonths(threshold) {
  // Compare the underlying line, including months below the target, with all six source records.
  const passed = threshold.every(({category, rows, selected}) =>
    sameRows(rows.filter(row => row.category === category), selected));
  return test('threshold-months', 'Threshold shows all six months of sales.', passed,
    'Keep all six months of sales visible in Threshold, even those below the target.');
}

/** Every month with sales above the target is highlighted. */
function checkAboveTarget(threshold) {
  // Match the above-target highlights to the selected category's qualifying rows.
  const passed = threshold.every(({marks, target, qualifying}) =>
    sameRows(marks.filter(row => row.sales > target), qualifying));
  return test('above-target', 'Threshold highlights every month above the target.', passed,
    'Highlight every month above the target for the chosen category in Threshold.');
}

/** Months with sales equal to the target are not highlighted. */
function checkEqualTarget(threshold) {
  // An exact match must stay unmarked, even if all higher months are correct.
  const passed = threshold.every(({marks, target}) => !marks.some(row => row.sales === target));
  return test('chart-stages', 'Months with sales equal to the target are not highlighted.', passed,
    'Remove highlights from months that exactly match the sales target.');
}

/** Months with sales below the target are not highlighted. */
function checkBelowTarget(threshold) {
  // Inspect the highlighted months at each target for any lower sales value.
  const passed = threshold.every(({marks, target}) => !marks.some(row => row.sales < target));
  return test('below-target', 'Months with sales below the target are not highlighted.', passed,
    'Remove highlights from months below the sales target.');
}

/** The displayed number of highlighted months is correct. */
function checkHighlightCount(summaries) {
  // Require a consistent data-driven count matching the number of highlighted rows.
  const passed = summaries.nonempty.every(({countIds}) => countIds.length > 0);
  return test('highlight-count', 'The number of highlighted months is correct.', passed,
    'Show how many months exceeded the target.');
}

/** The displayed combined sales of highlighted months are correct. */
function checkHighlightTotal(summaries) {
  // Require a consistent data-driven readout matching the sum of highlighted sales.
  const passed = summaries.nonempty.every(({totalIds}) => totalIds.length > 0);
  return test('highlight-summary', 'The combined sales of highlighted months are correct.', passed,
    'Add up sales for the months that exceeded the target.');
}

/** When no months exceed the target, the displayed count is zero. */
function checkZeroCount(summaries) {
  // Two distinct zeros suffice. A lone zero must belong to a possible count display.
  const passed = summaries.empty.every(({zeroIds}) =>
    zeroIds.length >= 2 || zeroIds.some(id => summaries.countCandidates.has(id)));
  return test('zero-count', 'The count is zero when no months exceed the target.', passed,
    'Show a count of 0 when no months exceed the target.');
}

/** When no months exceed the target, the displayed total is $0. */
function checkZeroTotal(summaries) {
  // When only one zero is shown, it cannot serve as both count and total.
  const passed = summaries.empty.every(({zeroIds}) =>
    zeroIds.length >= 2 || zeroIds.some(id =>
      summaries.totalCandidates.has(id) && !summaries.countCandidates.has(id)));
  return test('zero-total', 'The total is $0 when no months exceed the target.', passed,
    'Show a total of $0 when no months exceed the target.');
}

/** When no months exceed the target, “No sales exceed the threshold.” appears exactly once. */
function checkEmptyMessage(threshold) {
  // Count exact occurrences in rendered text when the chart correctly has no highlights.
  const passed = threshold.every(({marks, qualifying, messages}) =>
    qualifying.length > 0 || marks.length > 0 || messages === 1);
  return test('empty-message', 'The message appears once when no months exceed the target.', passed,
    'When no months exceed the target, show “No sales exceed the threshold.” exactly once.');
}

/** The message disappears when at least one month exceeds the target. */
function checkHideMessage(threshold) {
  // When the correct nonempty set is highlighted, the empty-state text must be absent.
  const passed = threshold.every(({marks, qualifying, messages}) =>
    !qualifying.length || !sameRows(marks, qualifying) || messages === 0);
  return test('hide-message', 'The message disappears when a month exceeds the target.', passed,
    'Hide “No sales exceed the threshold.” when any month exceeds the target.');
}

/** The highlighted count appears only in Threshold. */
function checkThresholdCount(summaries) {
  // A matching count display must never be visible in Overview or Focus.
  const passed = summaries.states.every(({countIds}) =>
    !countIds.length || countIds.some(id => !summaries.outsideThreshold.has(id)));
  return test('threshold-count', 'The highlighted count appears only in Threshold.', passed,
    'Show the number of highlighted months only in Threshold.');
}

/** The combined sales total appears only in Threshold. */
function checkThresholdTotal(summaries) {
  // A matching total display must never be visible in Overview or Focus.
  const passed = summaries.states.every(({totalIds}) =>
    !totalIds.length || totalIds.some(id => !summaries.outsideThreshold.has(id)));
  return test('threshold-total', 'The combined sales total appears only in Threshold.', passed,
    'Show the combined sales of highlighted months only in Threshold.');
}

/** The message appears only in Threshold. */
function checkThresholdMessage(views) {
  // Search both visits to Overview and Focus for the empty-state message.
  const passed = views.every(({stage, messages}) => stage === 2 || messages === 0);
  return test('threshold-message', 'The message appears only in Threshold.', passed,
    'Show “No sales exceed the threshold.” only in Threshold.');
}

/** Scrolling forward updates the chart to match the current section. */
function checkScrollForward(views) {
  // Compare each forward transition from Overview through Focus to Threshold.
  const passed = views.every((view, i) => {
    if (view.visit !== 1 && view.visit !== 2) return true;
    return updatedForScroll(views[i - 1], view);
  });
  return test('scroll-forward', 'Scrolling forward updates the chart for the current section.', passed,
    'Update the chart as readers scroll to the next section.');
}

/** Scrolling backward updates the chart to match the current section. */
function checkScrollBack(views) {
  // Compare the return transitions to Focus and then back to Overview.
  const passed = views.every((view, i) =>
    view.visit < 3 || updatedForScroll(views[i - 1], view));
  return test('scroll-back', 'Scrolling backward updates the chart for the current section.', passed,
    'Restore the matching chart as readers scroll back to a previous section.');
}

/** Scrolling does not reset the selected category. */
function checkScrollCategory(story, views) {
  // Verify both the selected value and the selector's binding at every scroll position.
  const passed = views.every(({select, category}) => select?.props.value === category &&
    binding(story.model, select.node.properties.value) === story.categoryVar);
  return test('scroll-category', 'Scrolling keeps the selected category.', passed,
    'Keep the selected category as readers scroll.');
}

/** Scrolling does not reset the sales target. */
function checkScrollTarget(story, views) {
  // Verify both the slider value and its binding at every scroll position.
  const passed = views.every(({range, target}) => range?.props.value === target &&
    binding(story.model, range.node.properties.value) === story.targetVar);
  return test('scroll-target', 'Scrolling keeps the sales target.', passed,
    'Keep the selected target as readers scroll.');
}

/** Changing the category updates the chart without leaving the current section. */
function checkChangeCategory(views) {
  // At a fixed section and target, only Overview should keep the same rows across categories.
  const previous = new Map();
  const passed = views.every(({visit, chart, stage, target, rows, currentStage}) => {
    if (visit > 2 || !chart) return true;
    const key = stage + '-' + target;
    const lastRows = previous.get(key);
    previous.set(key, rows);
    if (!lastRows) return true;
    const sameSeries = sameRows(lastRows, rows);
    return currentStage === stage && (stage === 0 ? sameSeries : !sameSeries);
  });
  return test('change-category', 'Changing the category updates the chart in the current section.', passed,
    'Update the chart for the selected category without changing sections.');
}

/** Changing the sales target updates the highlights without leaving the current section. */
function checkChangeTarget(threshold) {
  // Compare the highlights at $0 and $500 for each category while remaining in Threshold.
  const atMinimum = new Map();
  const passed = threshold.every(({chart, category, target, marks, currentStage}) => {
    if (!chart) return true;
    if (target === 0) atMinimum.set(category, marks);
    if (target !== 500 || !atMinimum.has(category)) return true;
    return currentStage === 2 && !sameRows(atMinimum.get(category), marks);
  });
  return test('change-target', 'Changing the sales target updates highlights in the current section.', passed,
    'Update the highlights when the target changes without changing sections.');
}

// Shared evidence comes from the bounded Idyll interpreter. Never evaluate article JavaScript.
function binding(model, property) {
  return property?.type === 'variable' && model.mutable.has(property.value) ? property.value : null;
}

function inside(item, ancestor) {
  return item?.ancestors.includes(ancestor);
}

function hasHeading(step, expected) {
  const text = node => node.type === 'textnode' ? node.value : (node.children || []).map(text).join('');
  return (step.children || []).some(child => /^h[1-6]$/.test(kind(child)) &&
    text(child).trim().replace(/^\d+\s*\.\s*/, '').toLowerCase() === expected.toLowerCase());
}

function inspectArticle(ast, data) {
  const model = createModel(ast, data);
  const defaults = model.state({});
  const ofKind = name => model.nodes.filter(item => kind(item.node) === name);
  const scrollers = ofKind('scroller');
  const scroll = scrollers[0]?.node;
  const selects = defaults.visible.filter(item => item.name === 'select');
  const ranges = defaults.visible.filter(item => item.name === 'range');
  const variables = [];
  function collect(node) {
    if (node.type === 'var') variables.push(node);
    for (const child of node.children || []) collect(child);
  }
  collect(ast);
  return {
    model, defaults, variables, scrollers, scroll, selects, ranges,
    steps: ofKind('step'), pinned: ofKind('pinned'), charts: ofKind('chart'),
    stepVar: binding(model, scroll?.properties?.step),
    categoryVar: binding(model, selects[0]?.node.properties.value),
    targetVar: binding(model, ranges[0]?.node.properties.value),
  };
}

function simulateScrolling(story, data) {
  const {model, categoryVar, targetVar, stepVar, scroll, pinned} = story;
  const views = [];
  for (const category of CATEGORIES) {
    const selected = data.filter(row => row.category === category);
    for (let target = 0; target <= 500; target += 10) {
      const qualifying = selected.filter(row => row.sales > target);
      for (const [visit, stage] of [0, 1, 2, 1, 0].entries()) {
        const shown = model.state({[categoryVar]: category, [targetVar]: target, [stepVar]: stage});
        const visible = name => shown.visible.filter(item => item.name === name);
        const [chart] = visible('chart');
        // Keep at most two candidates per control. A second already breaks uniqueness.
        const selects = visible('select').slice(0, 2);
        const ranges = visible('range').slice(0, 2);
        const displays = visible('display').filter(item => inside(item, pinned[0].node));
        const marks = chart?.props.highlight || [];
        const view = {
          visit, stage, category, target, selected, qualifying,
          currentStage: shown.read(scroll.properties.step).value,
          scrollerCount: visible('scroller').length,
          pinnedCount: visible('pinned').length,
          steps: visible('step'),
          selects, ranges, select: selects[0], range: ranges[0],
          chart, rows: chart?.props.data || [], marks,
          stageLabels: displays.map(item => item.rendered).filter(label => STAGES.includes(label)),
          messages: (shown.text.replace(/\s+/g, ' ').match(/No sales exceed the threshold\./g) || []).length,
          displayIds: displays.map(item => item.node.id),
        };
        // A wrong highlight rule already gets its own feedback. Only grade
        // the numbers when the chart contains the intended highlighted rows.
        if (stage === 2 && sameRows(marks, qualifying)) {
          view.numbers = readSummaryNumbers(displays, shown);
        }
        views.push(view);
      }
    }
  }
  return views;
}

function updatedForScroll(previous, view) {
  if (!view.chart) return true;
  // With no qualifying sales, Focus and Threshold can legitimately look identical.
  if (view.stage !== 0 && previous.stage !== 0 && !view.qualifying.length) return true;
  const changed = !sameRows(previous.rows, view.rows) || !sameRows(previous.marks, view.marks);
  return view.currentStage === view.stage && changed;
}

function readSummaryNumbers(displays, shown) {
  const numbers = new Map();
  for (const item of displays) {
    // A literal zero inside a sales-dependent branch is also a valid data readout.
    const dependencies = new Set(item.dependencies.value || item.dependencies.var);
    for (const ancestor of item.ancestors) {
      const condition = kind(ancestor) === 'conditional' ? ancestor.properties?.if :
        kind(ancestor) === 'switch' ? ancestor.properties?.value : null;
      if (condition) shown.read(condition).accessed.forEach(name => dependencies.add(name));
    }
    const rendered = String(item.rendered).replace(/[$,]/g, '').trim();
    if (dependencies.has('sales') && rendered && Number.isFinite(Number(rendered))) {
      numbers.set(item.node.id, Number(rendered));
    }
  }
  return numbers;
}

function identifySummaries(views) {
  const outsideThreshold = new Set();
  const states = [];
  const counts = new Set();
  const totals = new Set();
  const zeros = new Set();
  for (const view of views) {
    for (const id of view.displayIds) {
      if (view.stage !== 2) outsideThreshold.add(id);
      counts.add(id);
      totals.add(id);
      zeros.add(id);
    }
  }
  // Keep hidden conditional readouts eligible. A readout that displays a wrong
  // value even once cannot stand in for the count or total in another state.
  for (const {numbers, displayIds, qualifying} of views) {
    if (!numbers) continue;
    const count = qualifying.length;
    const total = qualifying.reduce((sum, row) => sum + row.sales, 0);
    for (const id of displayIds) {
      const value = numbers.get(id);
      if (!count) {
        if (value === undefined || Math.abs(value) >= 0.011) zeros.delete(id);
      } else {
        if (value === undefined || Math.abs(value - count) >= 0.011) counts.delete(id);
        if (value === undefined || Math.abs(value - total) >= 0.011) totals.delete(id);
      }
    }
    states.push({displayIds, empty: count === 0});
  }
  for (const state of states) {
    const {displayIds, empty} = state;
    state.countIds = displayIds.filter(id => (empty ? zeros : counts).has(id));
    state.totalIds = displayIds.filter(id => (empty ? zeros : totals).has(id));
    if (empty) state.zeroIds = state.countIds.filter(id => !outsideThreshold.has(id));
  }
  return {
    states, outsideThreshold, countCandidates: counts, totalCandidates: totals,
    nonempty: states.filter(state => !state.empty),
    empty: states.filter(state => state.empty),
  };
}

module.exports = {check};
