from pathlib import Path as P
import re,sys,subprocess,os,shutil
docs=P('documentation/docs/02-runes')
state=(docs/'02-$state.md').read_text()
inspect=(docs/'07-$inspect.md').read_text()
todo=re.search(r'class Todo \{.*?\n\}',state,re.S)[0]
assert '### Classes' in state and '## $inspect(...).with' in inspect
if '($state#Classes)' not in inspect:sys.exit('Missing class field inspection example')
expr=re.findall(r'`(\$inspect\(todo[^)]*\))`',inspect)
assert len(expr)==2
sample=P('packages/svelte/tests/runtime-runes/samples/inspect-class-fields')
sample.mkdir()
try:
 (sample/'main.svelte').write_text('<script>\n'+todo+'\nconst todo = new Todo("read");\n'+';\n'.join(expr)+';\n</script>\n<button onclick={()=>todo.done=true}>done</button><button onclick={()=>todo.text="write"}>edit</button>')
 (sample/'_config.js').write_text("""import { flushSync } from 'svelte';
import { test } from '../../test';
import { normalise_inspect_logs } from '../../../helpers.js';
export default test({
 compileOptions: { dev: true },
 async test({ assert, target, logs }) {
  const [done,edit] = target.querySelectorAll('button');
  assert.deepEqual(logs, [{}, false, 'read']);
  flushSync(() => done.click());
  flushSync(() => edit.click());
  assert.deepEqual(normalise_inspect_logs(logs).filter(x=>typeof x!=='string'||!x.startsWith('at ')), [{}, false, 'read', true, 'read', true, 'write']);
 }
});""")
 run=subprocess.run(['pnpm','test','runtime-runes'],env=dict(os.environ,FILTER=sample.name),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 print(run.stdout);run.check_returncode();assert '2 passed' in run.stdout
 print('Todo logs {} then field pairs (false, read), (true, read), (true, write)')
finally:shutil.rmtree(sample)
