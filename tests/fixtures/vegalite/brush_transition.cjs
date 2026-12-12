// Build two actual Vega selection-store states from the local task fixture.
// The criterion under test is the same pure predicate used by the checker.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const {checkBrushPersistence} = require(input.predicateModule);
const runtime = {console:{log(){},warn(){},error(){}},setTimeout,clearTimeout,structuredClone};
vm.createContext(runtime);
for (const file of ['vega-5.30.0.min.js','vega-lite-5.21.0.min.js']) {
  vm.runInContext(fs.readFileSync(path.join(input.platform,'static/vendor',file),'utf8'),runtime);
}
const {vega,vegaLite}=runtime;
const spec=input.spec;
spec.data={values:input.data};
let view;
(async()=>{
  view=new vega.View(vega.parse(vegaLite.compile(spec).spec),{
    renderer:'none',loader:{load:()=>Promise.reject(Error('External data disabled.'))}
  });
  await view.runAsync();
  const chosenMonths=[2,4];
  view.change('months_store',vega.changeset().remove(()=>true).insert([{
    unit:'sales_scatter',fields:[{field:'month_number',channel:'x',type:'R'}],values:[chosenMonths]
  }]));
  await view.runAsync();
  const before=JSON.parse(JSON.stringify(view.data('months_store')));
  view.signal('threshold',250);
  // A broken transition clears the user's brush as the threshold changes.
  if(input.resetOnChange)view.change('months_store',vega.changeset().remove(()=>true));
  await view.runAsync();
  const after=JSON.parse(JSON.stringify(view.data('months_store')));
  process.stdout.write(JSON.stringify({tests:[checkBrushPersistence(after,chosenMonths)],
    evidence:{before,after,threshold:view.signal('threshold')}}));
})().catch(error=>{process.stderr.write(error.message);process.exitCode=1;}).finally(()=>{if(view)view.finalize();});
