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
      if (controls.passed && story.stepVar && !bindings.passed) {
        results.push(bindings);
      }
      return results;
    }

    const program = checkProgram(story);
    if (!program.passed) {
      return [program];
    }
    const views = simulateScrolling(story, data);
    const overview = [];
    const focus = [];
    const threshold = [];
    for (const view of views) {
      if (view.stage === 0) {
        overview.push(view);
      } else if (view.stage === 1) {
        focus.push(view);
      } else {
        threshold.push(view);
      }
    }
    const summaries = identifySummaries(views);

    const results = [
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
    return results;
  } catch (error) {
    const failure = checkProgram(null, error);
    return [failure];
  }
}

/** Your article runs without errors. */
function checkProgram(story, error) {
  // Report model errors. A variable initialized from a control would also freeze
  // on the initial value because only derived expressions update in the browser.
  let passed = true;
  let message = 'Make the article update as readers scroll or change a setting instead of calculating the results only when the article opens.';
  if (error) {
    passed = false;
    if (/dataset|Unknown variable: sales/.test(error.message)) {
      message = 'Load the supplied sales-data.json file for the chart.';
    } else {
      message = 'Check that your article runs in all three sections for every category and sales target.';
    }
  } else if (story) {
    for (const variable of story.variables) {
      const initialValue = story.defaults.read(variable.properties?.value);
      const dependencies = initialValue.accessed;
      if (dependencies.has(story.stepVar) || dependencies.has(story.categoryVar) || dependencies.has(story.targetVar)) {
        passed = false;
        break;
      }
    }
  }

  const result = test('program', 'Your article runs without errors.', passed, message);
  return result;
}

/** The article includes the three sections in the correct order — Overview, Focus, and Threshold. */
function checkLayout(story, views = []) {
  // Match each numbered heading to its scroll index and recheck visible steps after each change.
  let passed = true;
  let message = 'Use the supplied headings and scroll from Overview to Focus to Threshold, starting at Overview.';
  if (story.scrollers.length !== 1 || !story.stepVar) {
    passed = false;
  } else if (story.defaults.read(story.scroll.properties.step).value !== 0) {
    passed = false;
  } else if (story.steps.length !== 3) {
    passed = false;
  } else {
    for (let index = 0; index < story.steps.length; index++) {
      const step = story.steps[index];
      if (!inside(step, story.scroll) || inside(step, story.pinned[0]?.node)) {
        passed = false;
        break;
      }
      const stepNumber = story.defaults.read(step.node.properties.index).value;
      if (stepNumber !== index || !hasHeading(step.node, STAGES[index])) {
        passed = false;
        break;
      }
    }
  }

  if (passed) {
    message = 'Keep Overview, Focus, and Threshold in that order for every selection.';
    for (const view of views) {
      if (view.scrollerCount !== 1 || view.steps.length !== 3) {
        passed = false;
        break;
      }
      for (let index = 0; index < view.steps.length; index++) {
        const step = view.steps[index];
        if (step.props.index !== index || !inside(step, story.scroll)) {
          passed = false;
          break;
        }
      }
    }
  }

  const result = test('layout', 'The article shows Overview, Focus, and Threshold in order.', passed, message);
  return result;
}

/** The line chart stays visible on the right as readers scroll. */
function checkPinnedChart(story, views = []) {
  // Check that one chart belongs to the scroller's pinned region and remains visible there.
  let passed = true;
  let message = 'Keep one chart on the right as readers scroll.';
  if (views.length > 0) {
    message = 'Keep the chart on the right as readers scroll.';
  }
  if (story.pinned.length !== 1 || !inside(story.pinned[0], story.scroll)) {
    passed = false;
  } else if (story.charts.length !== 1 || !inside(story.charts[0], story.pinned[0].node)) {
    passed = false;
  } else {
    for (const view of views) {
      if (view.pinnedCount !== 1 || !inside(view.chart, story.pinned[0].node)) {
        passed = false;
        break;
      }
    }
  }

  const result = test('pinned-chart', 'The chart stays visible on the right.', passed, message);
  return result;
}

/** Both controls stay visible as readers scroll. */
function checkControls(story, views = []) {
  // Look for one enabled selector and one enabled slider in the same pinned region.
  let passed = true;
  let message = 'Keep both working controls next to the chart as readers scroll.';
  if (views.length > 0) {
    message = 'Keep both controls available next to the chart as readers scroll.';
  }
  if (story.pinned.length !== 1 || !inside(story.pinned[0], story.scroll)) {
    passed = false;
  } else {
    const panel = story.pinned[0].node;
    for (const view of [story, ...views]) {
      if (view.selects.length !== 1 || view.ranges.length !== 1) {
        passed = false;
        break;
      }
      const selector = view.selects[0];
      const slider = view.ranges[0];
      if (selector.props.disabled || slider.props.disabled) {
        passed = false;
        break;
      }
      if (!inside(selector, panel) || !inside(slider, panel)) {
        passed = false;
        break;
      }
    }
  }

  const result = test('controls', 'Both controls stay visible as readers scroll.', passed, message);
  return result;
}

/** The chart shows sales over time. */
function checkMonthlySales(views) {
  // Require a line drawn from the sales dataset with month and sales axes and no reference series.
  let passed = true;
  for (const view of views) {
    const chart = view.chart;
    if (!chart || chart.props.type !== 'line') {
      passed = false;
      break;
    }
    // The built-in line chart defaults to month and sales.
    let horizontalAxis = chart.props.x;
    let verticalAxis = chart.props.y;
    if (horizontalAxis === undefined || horizontalAxis === null) {
      horizontalAxis = 'month';
    }
    if (verticalAxis === undefined || verticalAxis === null) {
      verticalAxis = 'sales';
    }
    if (horizontalAxis !== 'month' || verticalAxis !== 'sales') {
      passed = false;
      break;
    }
    if (!chart.dependencies.data?.has('sales') || !empty(chart.props.reference)) {
      passed = false;
      break;
    }
  }

  const result = test('monthly-sales', 'The chart shows sales over time.', passed,
    'Use a line chart to show monthly sales from sales-data.json.');
  return result;
}

/** Different product categories are shown in different colors. */
function checkCategoryColors(views) {
  // The built-in chart gives each category its own color unless focus fades other series.
  let passed = true;
  for (const view of views) {
    const chart = view.chart;
    if (!chart) {
      passed = false;
      break;
    }
    let colorField = chart.props.color;
    if (colorField === undefined || colorField === null) {
      colorField = 'category';
    }
    if (colorField !== 'category' || chart.props.focus) {
      passed = false;
      break;
    }
  }

  const result = test('colors', 'Different categories appear in different colors.', passed,
    'Give each category a different color without fading any of them.');
  return result;
}

/** The current section’s name is displayed correctly. */
function checkStageName(views) {
  // Compare the single visible stage readout to the section requested by the scroller.
  let passed = true;
  for (const view of views) {
    const expectedName = STAGES[view.stage];
    if (view.stageLabels.length !== 1 || view.stageLabels[0] !== expectedName) {
      passed = false;
      break;
    }
  }

  const result = test('stage-name', 'The current section’s name is displayed correctly.', passed,
    'Show the name of the current section next to the chart.');
  return result;
}

/** Readers can choose between Books, Games, and Music. */
function checkCategoryOptions(story, views) {
  // Accept strings or matching label/value options bound to the same category variable.
  let passed = true;
  for (const view of views) {
    const selector = view.select;
    const options = selector?.props.options || [];
    if (options.length !== 3) {
      passed = false;
      break;
    }
    const values = [];
    for (const option of options) {
      if (typeof option === 'string') {
        values.push(option);
      } else {
        let label = option.label;
        if (label === undefined || label === null) {
          label = option.value;
        }
        if (label !== option.value) {
          passed = false;
        }
        values.push(option.value);
      }
    }
    for (const category of CATEGORIES) {
      if (!values.includes(category)) {
        passed = false;
      }
    }
    if (!passed || binding(story.model, selector.node.properties.value) !== story.categoryVar) {
      passed = false;
      break;
    }
  }

  const result = test('categories', 'Readers can choose between Books, Games, and Music.', passed,
    'Let readers choose Books, Games, or Music.');
  return result;
}

/** Books is selected when the article first opens. */
function checkDefaultCategory(story) {
  // Read the selector before applying any simulated input.
  const initialCategory = story.selects[0].props.value;
  let passed = false;
  if (initialCategory === 'Books') {
    passed = true;
  }

  const result = test('default-category', 'Books is selected when the article opens.', passed,
    'Start with Books selected.');
  return result;
}

/** Changing the category does not reset the sales target. */
function checkKeepTarget(story, views = []) {
  // The section and both inputs need distinct mutable bindings. Check the slider
  // still reads the requested target for every category.
  const category = story.categoryVar;
  const target = story.targetVar;
  const section = story.stepVar;
  let message = 'Let readers change the category and sales target independently of each other and the current section.';
  let passed = true;
  if (!category || !target || !section) {
    passed = false;
  } else if (category === target || category === section || target === section) {
    passed = false;
  } else {
    message = 'Keep the selected sales target when the category changes.';
    for (const view of views) {
      if (view.range?.props.value !== view.target) {
        passed = false;
        break;
      }
    }
  }

  const result = test('keep-target', 'Changing the category keeps the selected sales target.', passed, message);
  return result;
}

/** The slider starts at $150. */
function checkDefaultTarget(story) {
  // Read the slider before applying any simulated input.
  const initialTarget = story.ranges[0].props.value;
  let passed = false;
  if (initialTarget === 150) {
    passed = true;
  }

  const result = test('default-target', 'The slider starts at $150.', passed,
    'Start the slider at $150.');
  return result;
}

/** The minimum sales target is $0. */
function checkMinimumTarget(views) {
  // Check the lower bound in every section and control state.
  let passed = true;
  for (const view of views) {
    if (view.range?.props.min !== 0) {
      passed = false;
      break;
    }
  }

  const result = test('min-target', 'The minimum sales target is $0.', passed,
    'Set the lowest sales target to $0.');
  return result;
}

/** The maximum sales target is $500. */
function checkMaximumTarget(views) {
  // Check the upper bound in every section and control state.
  let passed = true;
  for (const view of views) {
    if (view.range?.props.max !== 500) {
      passed = false;
      break;
    }
  }

  const result = test('max-target', 'The maximum sales target is $500.', passed,
    'Set the highest sales target to $500.');
  return result;
}

/** The slider moves in $10 increments. */
function checkTargetStep(views) {
  // Inspect the actual slider increment as readers scroll and change categories.
  let passed = true;
  for (const view of views) {
    if (view.range?.props.step !== 10) {
      passed = false;
      break;
    }
  }

  const result = test('target-step', 'The slider moves in $10 increments.', passed,
    'Make the slider move in steps of $10.');
  return result;
}

/** Changing the sales target does not reset the selected category. */
function checkKeepCategory(views) {
  // Compare the selector's value with the requested category at every slider setting.
  let passed = true;
  for (const view of views) {
    if (view.select?.props.value !== view.category) {
      passed = false;
      break;
    }
  }

  const result = test('keep-category', 'Changing the sales target keeps the selected category.', passed,
    'Keep the selected category when the sales target changes.');
  return result;
}

/** The chart shows all three product categories. */
function checkOverviewCategories(overview) {
  // Find at least one plotted record for each of Books, Games and Music.
  let passed = true;
  for (const view of overview) {
    const categories = new Set();
    for (const row of view.rows) {
      categories.add(row.category);
    }
    for (const category of CATEGORIES) {
      if (!categories.has(category)) {
        passed = false;
      }
    }
  }

  const result = test('overview-categories', 'Overview shows all three categories.', passed,
    'Show Books, Games, and Music together in Overview.');
  return result;
}

/** The chart shows all six months of sales for each category. */
function checkOverviewMonths(overview, data) {
  // Compare the plotted records with all 18 supplied category/month/sales triples.
  let passed = true;
  for (const view of overview) {
    if (!sameRows(view.rows, data)) {
      passed = false;
      break;
    }
  }

  const result = test('overview-months', 'Overview shows all six months for each category.', passed,
    'Show all six months of sales for each category in Overview.');
  return result;
}

/** No months are highlighted. */
function checkOverviewHighlights(overview) {
  // Inspect the highlighted rows each time Overview is visited.
  let passed = true;
  for (const view of overview) {
    if (view.marks.length !== 0) {
      passed = false;
      break;
    }
  }

  const result = test('overview-highlights', 'No months are highlighted in Overview.', passed,
    'Remove all highlights from Overview.');
  return result;
}

/** The chart shows only the selected category. */
function checkFocusCategory(focus) {
  // In Focus, reject an empty line or any point from another category.
  let passed = true;
  for (const view of focus) {
    if (view.rows.length === 0) {
      passed = false;
      break;
    }
    for (const row of view.rows) {
      if (row.category !== view.category) {
        passed = false;
        break;
      }
    }
  }

  const result = test('focus-category', 'Focus shows only the selected category.', passed,
    'Show only the selected category in Focus.');
  return result;
}

/** All six months of sales remain visible. */
function checkFocusMonths(focus) {
  // Compare the selected series to its six source records on both visits to Focus.
  let passed = true;
  for (const view of focus) {
    const selectedRows = [];
    for (const row of view.rows) {
      if (row.category === view.category) {
        selectedRows.push(row);
      }
    }
    if (!sameRows(selectedRows, view.selected)) {
      passed = false;
      break;
    }
  }

  const result = test('focus-months', 'Focus shows all six months of sales.', passed,
    'Keep all six months of sales visible in Focus.');
  return result;
}

/** No months are highlighted. */
function checkFocusHighlights(focus) {
  // Require no highlighted rows before or after visiting Threshold.
  let passed = true;
  for (const view of focus) {
    if (view.marks.length !== 0) {
      passed = false;
      break;
    }
  }

  const result = test('focus-highlights', 'No months are highlighted in Focus.', passed,
    'Remove all highlights from Focus.');
  return result;
}

/** The chart shows only the selected category. */
function checkThresholdCategory(threshold) {
  // In Threshold, reject an empty line or any point from another category.
  let passed = true;
  for (const view of threshold) {
    if (view.rows.length === 0) {
      passed = false;
      break;
    }
    for (const row of view.rows) {
      if (row.category !== view.category) {
        passed = false;
        break;
      }
    }
  }

  const result = test('threshold-category', 'Threshold shows only the selected category.', passed,
    'Show only the selected category in Threshold.');
  return result;
}

/** All six months of sales remain visible. */
function checkThresholdMonths(threshold) {
  // Compare the underlying line, including months below the target, with all six source records.
  let passed = true;
  for (const view of threshold) {
    const selectedRows = [];
    for (const row of view.rows) {
      if (row.category === view.category) {
        selectedRows.push(row);
      }
    }
    if (!sameRows(selectedRows, view.selected)) {
      passed = false;
      break;
    }
  }

  const result = test('threshold-months', 'Threshold shows all six months of sales.', passed,
    'Keep all six months of sales visible in Threshold, even those below the target.');
  return result;
}

/** Every month with sales above the target is highlighted. */
function checkAboveTarget(threshold) {
  // Match the above-target highlights to the selected category's qualifying rows.
  let passed = true;
  for (const view of threshold) {
    const highlightedAboveTarget = [];
    for (const month of view.marks) {
      if (month.sales > view.target) {
        highlightedAboveTarget.push(month);
      }
    }
    if (!sameRows(highlightedAboveTarget, view.qualifying)) {
      passed = false;
      break;
    }
  }

  const result = test('above-target', 'Threshold highlights every month above the target.', passed,
    'Highlight every month above the target for the chosen category in Threshold.');
  return result;
}

/** Months with sales equal to the target are not highlighted. */
function checkEqualTarget(threshold) {
  // An exact match must stay unmarked, even if all higher months are correct.
  let passed = true;
  for (const view of threshold) {
    for (const month of view.marks) {
      if (month.sales === view.target) {
        passed = false;
        break;
      }
    }
  }

  const result = test('chart-stages', 'Months with sales equal to the target are not highlighted.', passed,
    'Remove highlights from months that exactly match the sales target.');
  return result;
}

/** Months with sales below the target are not highlighted. */
function checkBelowTarget(threshold) {
  // Inspect the highlighted months at each target for any lower sales value.
  let passed = true;
  for (const view of threshold) {
    for (const month of view.marks) {
      if (month.sales < view.target) {
        passed = false;
        break;
      }
    }
  }

  const result = test('below-target', 'Months with sales below the target are not highlighted.', passed,
    'Remove highlights from months below the sales target.');
  return result;
}

/** The displayed number of highlighted months is correct. */
function checkHighlightCount(summaries) {
  // Require a consistent data-driven count matching the number of highlighted rows.
  let passed = true;
  for (const state of summaries.nonempty) {
    const expectedCount = state.qualifying.length;
    let found = false;
    for (const id of state.countIds) {
      const displayed = state.numbers.get(id);
      if (Math.abs(displayed - expectedCount) < 0.011) {
        found = true;
        break;
      }
    }
    if (!found) {
      passed = false;
      break;
    }
  }

  const result = test('highlight-count', 'The number of highlighted months is correct.', passed,
    'Show how many months exceeded the target.');
  return result;
}

/** The displayed combined sales of highlighted months are correct. */
function checkHighlightTotal(summaries) {
  // Require a consistent data-driven readout matching the sum of highlighted sales.
  let passed = true;
  for (const state of summaries.nonempty) {
    let expectedTotal = 0;
    for (const month of state.qualifying) {
      expectedTotal += month.sales;
    }
    let found = false;
    for (const id of state.totalIds) {
      const displayed = state.numbers.get(id);
      if (Math.abs(displayed - expectedTotal) < 0.011) {
        found = true;
        break;
      }
    }
    if (!found) {
      passed = false;
      break;
    }
  }

  const result = test('highlight-summary', 'The combined sales of highlighted months are correct.', passed,
    'Add up sales for the months that exceeded the target.');
  return result;
}

/** When no months exceed the target, the displayed count is zero. */
function checkZeroCount(summaries) {
  // Two distinct zeros suffice. A lone zero must belong to a possible count display.
  let passed = true;
  for (const state of summaries.empty) {
    if (state.zeroIds.length >= 2) {
      continue;
    }
    const onlyDisplay = state.zeroIds[0];
    if (state.zeroIds.length === 0 || !summaries.countCandidates.has(onlyDisplay)) {
      passed = false;
      break;
    }
  }

  const result = test('zero-count', 'The count is zero when no months exceed the target.', passed,
    'Show a count of 0 when no months exceed the target.');
  return result;
}

/** When no months exceed the target, the displayed total is $0. */
function checkZeroTotal(summaries) {
  // When only one zero is shown, it cannot serve as both count and total.
  let passed = true;
  for (const state of summaries.empty) {
    if (state.zeroIds.length >= 2) {
      continue;
    }
    const onlyDisplay = state.zeroIds[0];
    if (state.zeroIds.length === 0 || !summaries.totalCandidates.has(onlyDisplay)) {
      passed = false;
      break;
    }
    if (summaries.countCandidates.has(onlyDisplay)) {
      passed = false;
      break;
    }
  }

  const result = test('zero-total', 'The total is $0 when no months exceed the target.', passed,
    'Show a total of $0 when no months exceed the target.');
  return result;
}

/** When no months exceed the target, “No sales exceed the threshold.” appears exactly once. */
function checkEmptyMessage(threshold) {
  // Count exact occurrences in rendered text when the chart correctly has no highlights.
  let passed = true;
  for (const view of threshold) {
    if (view.qualifying.length > 0 || view.marks.length > 0) {
      continue;
    }
    if (view.messages !== 1) {
      passed = false;
      break;
    }
  }

  const result = test('empty-message', 'The message appears once when no months exceed the target.', passed,
    'When no months exceed the target, show “No sales exceed the threshold.” exactly once.');
  return result;
}

/** The message disappears when at least one month exceeds the target. */
function checkHideMessage(threshold) {
  // When the correct nonempty set is highlighted, the empty-state text must be absent.
  let passed = true;
  for (const view of threshold) {
    if (view.qualifying.length === 0 || !sameRows(view.marks, view.qualifying)) {
      continue;
    }
    if (view.messages !== 0) {
      passed = false;
      break;
    }
  }

  const result = test('hide-message', 'The message disappears when a month exceeds the target.', passed,
    'Hide “No sales exceed the threshold.” when any month exceeds the target.');
  return result;
}

/** The highlighted count appears only in Threshold. */
function checkThresholdCount(summaries) {
  // A matching count display must never be visible in Overview or Focus.
  let passed = true;
  for (const state of summaries.states) {
    if (state.countIds.length === 0) {
      continue;
    }
    let foundInThresholdOnly = false;
    for (const id of state.countIds) {
      if (!summaries.outsideThreshold.has(id)) {
        foundInThresholdOnly = true;
        break;
      }
    }
    if (!foundInThresholdOnly) {
      passed = false;
      break;
    }
  }

  const result = test('threshold-count', 'The highlighted count appears only in Threshold.', passed,
    'Show the number of highlighted months only in Threshold.');
  return result;
}

/** The combined sales total appears only in Threshold. */
function checkThresholdTotal(summaries) {
  // A matching total display must never be visible in Overview or Focus.
  let passed = true;
  for (const state of summaries.states) {
    if (state.totalIds.length === 0) {
      continue;
    }
    let foundInThresholdOnly = false;
    for (const id of state.totalIds) {
      if (!summaries.outsideThreshold.has(id)) {
        foundInThresholdOnly = true;
        break;
      }
    }
    if (!foundInThresholdOnly) {
      passed = false;
      break;
    }
  }

  const result = test('threshold-total', 'The combined sales total appears only in Threshold.', passed,
    'Show the combined sales of highlighted months only in Threshold.');
  return result;
}

/** The message appears only in Threshold. */
function checkThresholdMessage(views) {
  // Search both visits to Overview and Focus for the empty-state message.
  let passed = true;
  for (const view of views) {
    if (view.stage !== 2 && view.messages !== 0) {
      passed = false;
      break;
    }
  }

  const result = test('threshold-message', 'The message appears only in Threshold.', passed,
    'Show “No sales exceed the threshold.” only in Threshold.');
  return result;
}

/** Scrolling forward updates the chart to match the current section. */
function checkScrollForward(views) {
  // Compare each forward transition from Overview through Focus to Threshold.
  let passed = true;
  for (let index = 1; index < views.length; index++) {
    const current = views[index];
    if (current.visit !== 1 && current.visit !== 2) {
      continue;
    }
    const previous = views[index - 1];
    if (!current.chart) {
      continue;
    }
    // Focus and Threshold look alike when there is nothing to highlight.
    if (current.stage !== 0 && previous.stage !== 0 && current.qualifying.length === 0) {
      continue;
    }
    const sameData = sameRows(previous.rows, current.rows);
    const sameHighlights = sameRows(previous.marks, current.marks);
    if (current.currentStage !== current.stage || (sameData && sameHighlights)) {
      passed = false;
      break;
    }
  }

  const result = test('scroll-forward', 'Scrolling forward updates the chart for the current section.', passed,
    'Update the chart as readers scroll to the next section.');
  return result;
}

/** Scrolling backward updates the chart to match the current section. */
function checkScrollBack(views) {
  // Compare the return transitions to Focus and then back to Overview.
  let passed = true;
  for (let index = 1; index < views.length; index++) {
    const current = views[index];
    if (current.visit < 3) {
      continue;
    }
    const previous = views[index - 1];
    if (!current.chart) {
      continue;
    }
    // Focus and Threshold look alike when there is nothing to highlight.
    if (current.stage !== 0 && previous.stage !== 0 && current.qualifying.length === 0) {
      continue;
    }
    const sameData = sameRows(previous.rows, current.rows);
    const sameHighlights = sameRows(previous.marks, current.marks);
    if (current.currentStage !== current.stage || (sameData && sameHighlights)) {
      passed = false;
      break;
    }
  }

  const result = test('scroll-back', 'Scrolling backward updates the chart for the current section.', passed,
    'Restore the matching chart as readers scroll back to a previous section.');
  return result;
}

/** Scrolling does not reset the selected category. */
function checkScrollCategory(story, views) {
  // Verify both the selected value and the selector's binding at every scroll position.
  let passed = true;
  for (const view of views) {
    const control = view.select;
    if (!control || control.props.value !== view.category) {
      passed = false;
      break;
    }
    const variable = binding(story.model, control.node.properties.value);
    if (variable !== story.categoryVar) {
      passed = false;
      break;
    }
  }

  const result = test('scroll-category', 'Scrolling keeps the selected category.', passed,
    'Keep the selected category as readers scroll.');
  return result;
}

/** Scrolling does not reset the sales target. */
function checkScrollTarget(story, views) {
  // Verify both the slider value and its binding at every scroll position.
  let passed = true;
  for (const view of views) {
    const control = view.range;
    if (!control || control.props.value !== view.target) {
      passed = false;
      break;
    }
    const variable = binding(story.model, control.node.properties.value);
    if (variable !== story.targetVar) {
      passed = false;
      break;
    }
  }

  const result = test('scroll-target', 'Scrolling keeps the sales target.', passed,
    'Keep the selected target as readers scroll.');
  return result;
}

/** Changing the category updates the chart without leaving the current section. */
function checkChangeCategory(views) {
  // At a fixed section and target, only Overview should keep the same rows across categories.
  const previousRows = new Map();
  let passed = true;
  for (const view of views) {
    if (view.visit > 2 || !view.chart) {
      continue;
    }
    const key = view.stage + '-' + view.target;
    const lastRows = previousRows.get(key);
    previousRows.set(key, view.rows);
    if (!lastRows) {
      continue;
    }
    if (view.currentStage !== view.stage) {
      passed = false;
      break;
    }
    const sameSeries = sameRows(lastRows, view.rows);
    if (view.stage === 0 && !sameSeries) {
      passed = false;
      break;
    }
    if (view.stage !== 0 && sameSeries) {
      passed = false;
      break;
    }
  }

  const result = test('change-category', 'Changing the category updates the chart in the current section.', passed,
    'Update the chart for the selected category without changing sections.');
  return result;
}

/** Changing the sales target updates the highlights without leaving the current section. */
function checkChangeTarget(threshold) {
  // Compare the highlights at $0 and $500 for each category while remaining in Threshold.
  const atMinimum = new Map();
  let passed = true;
  for (const view of threshold) {
    if (!view.chart) {
      continue;
    }
    if (view.target === 0) {
      atMinimum.set(view.category, view.marks);
    }
    if (view.target === 500 && atMinimum.has(view.category)) {
      const initialHighlights = atMinimum.get(view.category);
      if (view.currentStage !== 2 || sameRows(initialHighlights, view.marks)) {
        passed = false;
        break;
      }
    }
  }

  const result = test('change-target', 'Changing the sales target updates highlights in the current section.', passed,
    'Update the highlights when the target changes without changing sections.');
  return result;
}

// Shared evidence comes from the bounded Idyll interpreter. Never evaluate article JavaScript.
function binding(model, property) {
  if (property?.type !== 'variable') {
    return null;
  }
  if (!model.mutable.has(property.value)) {
    return null;
  }
  return property.value;
}

function inside(item, ancestor) {
  if (!item) {
    return false;
  }
  const included = item.ancestors.includes(ancestor);
  return included;
}

function headingText(node) {
  if (node.type === 'textnode') {
    return node.value;
  }
  let text = '';
  for (const child of node.children || []) {
    text += headingText(child);
  }
  return text;
}

function hasHeading(step, expected) {
  for (const child of step.children || []) {
    if (!/^h[1-6]$/.test(kind(child))) {
      continue;
    }
    const text = headingText(child).trim();
    const title = text.replace(/^\d+\s*\.\s*/, '');
    if (title.toLowerCase() === expected.toLowerCase()) {
      return true;
    }
  }
  return false;
}

function collectVariables(node, variables) {
  if (node.type === 'var') {
    variables.push(node);
  }
  for (const child of node.children || []) {
    collectVariables(child, variables);
  }
}

function inspectArticle(ast, data) {
  const model = createModel(ast, data);
  const defaults = model.state({});
  const scrollers = [];
  const steps = [];
  const pinned = [];
  const charts = [];
  for (const item of model.nodes) {
    const name = kind(item.node);
    if (name === 'scroller') {
      scrollers.push(item);
    } else if (name === 'step') {
      steps.push(item);
    } else if (name === 'pinned') {
      pinned.push(item);
    } else if (name === 'chart') {
      charts.push(item);
    }
  }

  const selects = [];
  const ranges = [];
  for (const item of defaults.visible) {
    if (item.name === 'select') {
      selects.push(item);
    } else if (item.name === 'range') {
      ranges.push(item);
    }
  }

  const variables = [];
  collectVariables(ast, variables);
  const scroll = scrollers[0]?.node;
  const stepVar = binding(model, scroll?.properties?.step);
  const categoryVar = binding(model, selects[0]?.node.properties.value);
  const targetVar = binding(model, ranges[0]?.node.properties.value);
  return {
    model, defaults, variables, scrollers, scroll, steps, pinned, charts,
    selects, ranges, stepVar, categoryVar, targetVar,
  };
}

function simulateScrolling(story, data) {
  const views = [];
  const route = [0, 1, 2, 1, 0];
  for (const category of CATEGORIES) {
    const selected = [];
    for (const row of data) {
      if (row.category === category) {
        selected.push(row);
      }
    }
    for (let target = 0; target <= 500; target += 10) {
      const qualifying = [];
      for (const row of selected) {
        if (row.sales > target) {
          qualifying.push(row);
        }
      }
      for (let visit = 0; visit < route.length; visit++) {
        const stage = route[visit];
        const choices = {};
        choices[story.categoryVar] = category;
        choices[story.targetVar] = target;
        choices[story.stepVar] = stage;
        const shown = story.model.state(choices);
        const view = readView(story, shown);
        view.visit = visit;
        view.stage = stage;
        view.category = category;
        view.target = target;
        view.selected = selected;
        view.qualifying = qualifying;

        // A wrong highlight rule already gets its own feedback. Only grade
        // the numbers when the chart contains the intended highlighted rows.
        if (stage === 2 && sameRows(view.marks, qualifying)) {
          view.numbers = readSummaryNumbers(view.displays, shown);
        }
        views.push(view);
      }
    }
  }
  return views;
}

function readView(story, shown) {
  const view = {
    currentStage: shown.read(story.scroll.properties.step).value,
    scrollerCount: 0,
    pinnedCount: 0,
    steps: [],
    selects: [],
    ranges: [],
    displays: [],
    displayIds: [],
    stageLabels: [],
  };
  for (const item of shown.visible) {
    if (item.name === 'scroller') {
      view.scrollerCount++;
    } else if (item.name === 'pinned') {
      view.pinnedCount++;
    } else if (item.name === 'step') {
      view.steps.push(item);
    } else if (item.name === 'chart' && !view.chart) {
      view.chart = item;
    } else if (item.name === 'select' && view.selects.length < 2) {
      view.selects.push(item);
    } else if (item.name === 'range' && view.ranges.length < 2) {
      view.ranges.push(item);
    } else if (item.name === 'display' && inside(item, story.pinned[0].node)) {
      view.displays.push(item);
      view.displayIds.push(item.node.id);
      if (STAGES.includes(item.rendered)) {
        view.stageLabels.push(item.rendered);
      }
    }
  }
  view.select = view.selects[0];
  view.range = view.ranges[0];
  view.rows = view.chart?.props.data || [];
  view.marks = view.chart?.props.highlight || [];
  const text = shown.text.replace(/\s+/g, ' ');
  const messages = text.match(/No sales exceed the threshold\./g) || [];
  view.messages = messages.length;
  return view;
}

function readSummaryNumbers(displays, shown) {
  const numbers = new Map();
  for (const item of displays) {
    // A literal zero inside a sales-dependent branch is also a valid data readout.
    const dependencies = new Set(item.dependencies.value || item.dependencies.var);
    for (const ancestor of item.ancestors) {
      let condition;
      if (kind(ancestor) === 'conditional') {
        condition = ancestor.properties?.if;
      } else if (kind(ancestor) === 'switch') {
        condition = ancestor.properties?.value;
      }
      if (condition) {
        const inputs = shown.read(condition).accessed;
        for (const name of inputs) {
          dependencies.add(name);
        }
      }
    }
    const rendered = String(item.rendered).replace(/[$,]/g, '').trim();
    const numericValue = Number(rendered);
    if (dependencies.has('sales') && rendered && Number.isFinite(numericValue)) {
      numbers.set(item.node.id, numericValue);
    }
  }
  return numbers;
}

function identifySummaries(views) {
  const outsideThreshold = new Set();
  const countCandidates = new Set();
  const totalCandidates = new Set();
  const zeroCandidates = new Set();
  for (const view of views) {
    for (const id of view.displayIds) {
      if (view.stage !== 2) {
        outsideThreshold.add(id);
      }
      countCandidates.add(id);
      totalCandidates.add(id);
      zeroCandidates.add(id);
    }
  }

  // Keep hidden conditional readouts eligible. A readout that displays a wrong
  // value even once cannot stand in for the count or total in another state.
  const states = [];
  for (const view of views) {
    if (!view.numbers) {
      continue;
    }
    const count = view.qualifying.length;
    let total = 0;
    for (const month of view.qualifying) {
      total += month.sales;
    }
    for (const id of view.displayIds) {
      const value = view.numbers.get(id);
      if (count === 0) {
        if (value === undefined || Math.abs(value) >= 0.011) {
          zeroCandidates.delete(id);
        }
      } else {
        if (value === undefined || Math.abs(value - count) >= 0.011) {
          countCandidates.delete(id);
        }
        if (value === undefined || Math.abs(value - total) >= 0.011) {
          totalCandidates.delete(id);
        }
      }
    }
    states.push(view);
  }

  const empty = [];
  const nonempty = [];
  for (const state of states) {
    state.countIds = [];
    state.totalIds = [];
    state.zeroIds = [];
    if (state.qualifying.length === 0) {
      empty.push(state);
      for (const id of state.displayIds) {
        if (zeroCandidates.has(id)) {
          state.countIds.push(id);
          state.totalIds.push(id);
          if (!outsideThreshold.has(id)) {
            state.zeroIds.push(id);
          }
        }
      }
    } else {
      nonempty.push(state);
      for (const id of state.displayIds) {
        if (countCandidates.has(id)) {
          state.countIds.push(id);
        }
        if (totalCandidates.has(id)) {
          state.totalIds.push(id);
        }
      }
    }
  }
  return {states, outsideThreshold, countCandidates, totalCandidates, nonempty, empty};
}

module.exports = {check};
