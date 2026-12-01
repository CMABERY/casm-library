// No built-in filesystem, web, shell, retrieval or delegation tool is part of this surface.
import { appendFileSync, readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import type { ExtensionAPI } from '@oh-my-pi/pi-coding-agent';
type Wire = {model?:string; tools?:{name?:string;function?:{name:string}}[]; system?:string|{text?:string}[];
  thinking?:{type:string}; output_config?:{effort:string}; temperature?:number; max_tokens?:number;
  messages?:{role:string;content:unknown}[]};
export default function (pi: ExtensionAPI) {
  const root = process.env.CASM_TRIAL!;
  const names = ['read_file', 'write_file', 'run_check'];
  const note = (data: object) => appendFileSync(`${root}/surface.jsonl`, JSON.stringify(data) + '\n');
  const system = readFileSync(`${root}/system.txt`, 'utf8');
  for (const [name, op, keys, hint] of [
    ['read_file', 'read', ['path'], 'Read a workspace-relative fixture or catalog file. Use . or protocols to list available paths.'],
    ['write_file', 'write', ['path','content'], 'Write the complete UTF-8 content of a fixture file. Catalog files are read-only.'],
    ['run_check', 'check', ['name'], 'Run a named project check on the current fixture and return its exit status and output.'],
  ] as const) {
    pi.registerTool({name, label: name, description: hint, exposure: 'direct', defaultActive: true,
      executionMode: 'sequential', parameters: {type:'object', properties:Object.fromEntries(keys.map(k => [k,{type:'string'}])), required:keys, additionalProperties:false},
      execute:async (_id: string, args: object) => {
        const p = spawnSync('/usr/bin/python3', ['-IB', process.env.CASM_BROKER!, op],
          {input:JSON.stringify(args), encoding:'utf8', timeout:8000, maxBuffer:512*1024, env:{PATH:'/usr/bin:/bin',CASM_TRIAL:root}});
        if (p.status !== 0) {note({event:'broker_failure', status:p.status}); throw Error('Fixture broker refused or failed');}
        const r=JSON.parse(p.stdout); return {content:[{type:'text',text:r.text || '(no output)'}],isError:!r.ok,details:{ok:r.ok}};
      }});
  }
  pi.on('before_agent_start', async (_ev, ctx) => {
    pi.setActiveTools(names);
    const tools=pi.getActiveTools().map((x:string|{name:string})=>typeof x==='string'?x:x.name).sort();
    const model=ctx.model;
    const ok=JSON.stringify(tools)===JSON.stringify([...names].sort()) && model?.id==='claude-haiku-5-5' && model?.provider==='anthropic';
    note({event:'projection', tools, provider:model?.provider, model:model?.id, systemSha256:createHash('sha256').update(system).digest('hex'),ok});
    if (!ok) process.exit(79);
    return {systemPrompt:system};
  });
  let turns=0;
  pi.on('turn_start', () => { if (++turns>14) {note({event:'turn_cap'}); process.exit(78);} });
  // When exposed by the installed transport, capture only allowlisted metadata, never payloads or auth.
  pi.on('before_provider_request', (ev) => {
    const p=ev.payload as Wire; if (!p || typeof p!=='object') return;
    // OMP's Anthropic adapter prefixes tool names and adds a harness goal tool after registration.
    // Remove that extra capability at the outgoing boundary; keep the provider's wire spelling.
    const keep=(p.tools||[]).filter(t=>names.includes((t.name||'').replace(/^_/,'')));
    const tools=keep.map(t=>t.name!.replace(/^_/,'')).sort();
    const sys=typeof p.system==='string'?p.system:Array.isArray(p.system)?p.system.map(x=>x.text||'').join('\n'):'';
    const initial=turns===1; const first=JSON.stringify(p.messages||[]);
    const texts=(p.messages||[]).map(m=>typeof m.content==='string' ? m.content :
      Array.isArray(m.content) ? m.content.map(b=>typeof b?.text==='string'?b.text:`[${b?.type}]`).join('\n'):'');
    const frame=sys.replace(system.trim(),'<assigned router>').replace(/^x-anthropic-billing-header:.*$/gmi,'<provider billing header>');
    const foreign=initial && /pi1-design-scoping|sigma2-systematic-root-cause-debugging|upsilon3-control-layer-allocation/.test(sys.replace(system.trim(),'')+first);
    const ok=p.model==='claude-haiku-5-5' && sys.includes(system.trim()) && !foreign && p.output_config?.effort==='low' && JSON.stringify(tools)===JSON.stringify([...names].sort());
    note({event:'transport',model:p.model,tools,hasRouter:sys.includes(system.trim()),foreign,ok,thinking:p.thinking?.type??null,effort:p.output_config?.effort??null,sampling:p.temperature??null,maxTokens:Math.min(p.max_tokens||4096,4096),
      ...(initial?{initialRoles:p.messages?.map(m=>m.role),initialMessagesSha256:createHash('sha256').update(first).digest('hex'),
        inputTextSha256:createHash('sha256').update(JSON.stringify(texts)).digest('hex'),frameSha256:createHash('sha256').update(frame).digest('hex'),
        toolSchemaSha256:createHash('sha256').update(JSON.stringify(keep)).digest('hex')}: {})});
    if (!ok) process.exit(79);
    return {...p,tools:keep,max_tokens:Math.min(p.max_tokens || 4096,4096)};
  });
}
