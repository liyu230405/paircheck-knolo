// Independent check for this particular public fixture. No Python imports.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const raw = path => readFileSync(new URL(path, import.meta.url));
const json = path => JSON.parse(raw(path));
const sha = b => createHash('sha256').update(b).digest('hex');
const report = json('proof/report.json');
const c = json('contract.json');
const reviewed = json('reviewed.json');
const expected = structuredClone(c);
expected.protect[0][1] = 'knolo verify core';
assert.deepEqual(expected,reviewed);
for (const [name,n] of Object.entries({box:2,core:2,mcp:2,tools:3,cli:3})) {
  const upstream = raw('node_modules/@knolo/'+name+'/README.md').toString();
  const excerpt = upstream.split('\n\n').slice(1,n+1).join('\n\n');
  assert.equal(raw('docs/'+name+'/SKILL.md').toString(),
    '---\nname: '+name+'\ndescription: Knolo '+name+' package notes.\n---\n# Knolo '+name+'\n'+excerpt+'\n');
}
const masks = new Set();
const matches = (hits, name, phrase) => hits.some(({excerpt}) =>
  excerpt.startsWith('source: skills/'+name+'/SKILL.md\n') &&
  excerpt.slice(excerpt.indexOf('\n\n')+2).includes(phrase));
for (const [i,run] of report.runs.entries()) {
  const mask = run.add.reduce((m,x)=>m | ({cli:1,mcp:2,tools:4})[x],0);
  masks.add(mask);
  const pack = raw('proof/'+i+'/skills.v5');
  assert.equal(sha(pack),run.pin.sha256);
  const v = run.queries.verify;
  assert.equal(v.request.limit,2);
  assert.equal(v.request.query,'knolo verify');
  assert.equal(matches(v.hits,'core','pack, mount, and verify knowledge'),(mask&6)!==6);
  for (const [id,,name,needle] of [...c.protect,...(mask===7?c.require:[])]) {
    const obs = run.queries[id];
    assert.equal(matches(obs.hits,name,needle),obs.ok);
    if(id!=='verify') assert(obs.ok);
  }
}
assert.equal(masks.size,8);
assert.equal(report.runs.length,8);
assert.deepEqual(report.decision.minimalFailures.verify,[['mcp','tools']]);
const final = report.runs.at(-1).queries;
for (const key of ['verify.wide','verify.scoped']) {
  const obs = final[key];
  assert(matches(obs.hits,'core',c.protect[0][3]));
  console.log(key, obs.hits.reduce((s,h)=>s+Buffer.byteLength(h.excerpt),0),'excerpt bytes');
}
assert.deepEqual(final['verify.scoped'].request,report.decision.patch.verify);
console.log('Oracle passed: upstream excerpts, all subsets, expected interaction and repair.');
