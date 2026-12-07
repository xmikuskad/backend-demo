'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const root=path.join(__dirname,'..');
const shell=fs.readFileSync(path.join(root,'template.html'),'utf8');
const embedded=shell.split('<script>')[1].split('</script>')[0];
const moduleShim={exports:{}};
require('node:vm').runInNewContext(embedded.split('if(typeof module')[0]+'; module.exports=Model;', {module:moduleShim,URL});
const Model=moduleShim.exports;
const fact=(name,value,origin='synthetic')=>({name,label:name,value,origin,description:'Illustrative input'});
const actors=['Client','Backend','Account ledger','Cards','Investments','Loan service','Document service','Messages','Payment service','Workflow DB','Audit job','Fallback service'].map((label,i)=>({
  id:'p'+i,label,kind:['client','backend','external','external','external','external','external','broker','external','database','job','external'][i],description:'Synthetic participant'
}));
const ev={id:'E1',kind:'assumption',revision:'both',ref:null,path:null,symbol:null,lineStart:null,lineEnd:null,url:null,description:'Fictional fixture, not runtime evidence'};
const op=(id,change='unchanged',over={})=>({id,matchKey:id,type:'internal',from:'p1',to:null,title:id,businessLabel:id,description:'Illustrative behavior',change,
  technicalStatus:'not_applicable',businessStatus:'neutral',operation:{method:null,path:null,httpStatus:null,durationMs:null},
  request:[],response:[],facts:[],evidenceLevel:'illustrative',evidenceIds:['E1'],parallelGroup:null,fieldGroups:[],mappings:[],decision:null,...over});
const makeRun=(steps,label,branchPath=[],status='success',availability='available')=>({
  availability,evidenceLevel:'illustrative',outcome:{label,status,description:'Illustrative outcome',data:[],evidenceIds:['E1']},steps,notes:['Illustrative data only'],branchPath
});
const missing=makeRun([],'No baseline',[],'not_applicable','not_applicable');
const scenario=(id,before,after,over={})=>({id,title:id,description:'Illustrative scenario',category:'Standard flow',change:'modified',recommended:false,
  inputs:[fact('requestId','synthetic-request-001')],before,after,
  diffs:[{id:'D1',label:'Illustrative differences',description:'Reconstructed; no live request',kind:'modified',beforeValue:null,afterValue:null,
    beforeStepIds:before.steps.slice(0,1).map(x=>x.id),afterStepIds:after.steps.slice(0,1).map(x=>x.id),evidenceIds:['E1']}],takeaway:'Illustrative',...over});
const value=(presence, value=null, origin='synthetic')=>({presence,value,origin,
  type:presence==='present'?'string':null,required:presence==='present'?false:null,constraints:presence==='present'?['length ≤ 50']:[],source:presence==='present'?'illustrative schema':null});
const field=(p,change)=>({path:p,label:p,change,before:change==='added'?value('absent'):value('present',change==='modified'?'old':null),
  after:change==='removed'?value('absent'):p.endsWith('field[99]')?value('unknown',null,'unknown'):value('present',change==='modified'?'new':null),evidenceIds:['E1']});
const largeFields=(size)=>{
  const groups=['Identity','Request','Settlement','Checks'].map((label,i)=>({id:'group'+i,label,scope:'public_request',fields:[]}));
  for(let n=0;n<size;n++){
    const c=n<24?'added':n<29?'modified':n<32?'removed':'unchanged';
    groups[n%groups.length].fields.push(field('request.nested.field['+n+']',c));
  }
  return groups;
};
const mapping={id:'outbound-country',targetPath:'outbound.account.country',label:'Outbound country mapping',change:'modified',
  before:{sources:[{participantId:'p1',path:'customer.country',value:'SK',origin:'synthetic'}],expression:'customer.country',result:'SK',origin:'synthetic'},
  after:{sources:[{participantId:'p1',path:'customer.country',value:'SK',origin:'synthetic'},{participantId:'p0',path:'request.override',value:'CZ',origin:'synthetic'}],
    expression:'request.override ?? customer.country',result:'CZ',origin:'synthetic'},evidenceIds:['E1']};
function makeGraph(n){
  const node=(id,kind,label=id)=>({id,label,kind,participantId:'p1',evidenceIds:['E1']});
  const edge=(from,to,id=from+'_'+to)=>({id,from,to,label:to,condition:null,evidenceIds:['E1']});
  const nodes=[node('entry','entry'),node('level-one','decision'),node('level-two','decision'),node('level-three','decision'),node('manual','operation'),
    node('technical','operation'),node('shared-merge','merge'),node('settled','outcome')];
  const edges=[edge('entry','level-one'),edge('level-one','level-two'),edge('level-one','manual'),edge('level-two','level-three'),
    edge('level-two','technical'),edge('manual','shared-merge'),edge('technical','shared-merge'),edge('shared-merge','settled'),edge('technical','level-two','retry-loop')];
  for(let i=0;i<n;i++){const id='branch-'+i;nodes.push(node(id,'operation','Leaf '+i+' only'));edges.push(edge('level-three',id),edge(id,'shared-merge'));}
  return {nodes,edges,entryNodeIds:['entry'],completeness:'known_scope'};
}
const decision=(id,to)=>op(id,'modified',{type:'decision',decision:{rule:'Decision '+id,expression:'synthetic rule',
  nodeId:id,selectedEdgeId:id+'_'+to},facts:[fact('decisionFact',true)]});
const graph=makeGraph(50);
const mkLong=(n,stress)=>{
  const leaf='branch-'+n;
  const branchPath=['entry_level-one','level-one_level-two','level-two_level-three','level-three_'+leaf,leaf+'_shared-merge','shared-merge_settled'];
  const steps=[
    op('Start request','modified',{type:'api_request',from:'p0',to:'p1',fieldGroups:largeFields(stress?100:32),request:[fact('requestId','synthetic-request-001')],
      operation:{method:'POST',path:'/example',httpStatus:null,durationMs:null}}),
    decision('level-one','level-two'),
    op('Read accounts','unchanged',{type:'db_read',to:'p2'}),
    decision('level-two','level-three'),
    op('Outbound mapping','modified',{type:'api_request',to:'p3',mappings:[mapping]}),
    decision('level-three',leaf),
    op('Settled response','modified',{type:'api_response',from:'p4',to:'p1',response:[fact('afterDecisionValue','Step-seven payload')]}),
    op('State transition','unchanged',{type:'state_change',facts:[fact('previous','READY'),fact('new','COMPLETED')]}),
    op('Publish event','unchanged',{type:'event_publish',to:'p7'}),
    op('Read loan','unchanged',{type:'api_request',to:'p5'}),
    op('Persist record','unchanged',{type:'db_write',to:'p9'}),
    op('Compute fee','unchanged',{type:'calculation',facts:[fact('units',2),fact('result',50)]}),
    op('Retry','unchanged',{type:'retry',to:'p6'}),
    op('Consume event','unchanged',{type:'event_consume',from:'p8',to:'p10'}),
    op('Fallback','unchanged',{type:'internal',from:'p11'})
  ];
  if(stress)for(let i=steps.length;i<100;i++)steps.push(op('step-'+i+' Synthetic long label to wrap safely at the side of the canvas','unchanged',{from:'p'+(i%12),to:'p'+((i+1)%12)}));
  if(!stress){
    const reuse={p8:'p6',p9:'p2',p10:'p7',p11:'p1'};
    for(const step of steps){step.from=reuse[step.from]??step.from;step.to=reuse[step.to]??step.to;}
  }
  const other=structuredClone(steps);
  steps[1].decision.expression='before condition';
  other[1].decision.expression='after condition';
  other[6].response[0].value='Step-seven changed payload';
  const base=makeRun(steps,'Before final outcome',branchPath,'success');
  const target=makeRun(other,'After final outcome',branchPath,'blocked');
  const change=['modified','unchanged','added','removed'][n%4];
  return scenario('Scenario '+String(n+1).padStart(2,'0')+(stress?' — very long label for readability':''),base,target,
    {category:['Standard flow','Product checks','Additional review','Technical paths'][n%4],change,recommended:n===0});
};
const makeFeat=(id,title,scenarios,graphs=null)=>({id,title,summary:'Illustrative only',businessImpact:'Illustrative only',ticketRefs:[],tags:['fixture'],
  primaryView:'sequence',branchGraph:{before:graphs,after:graphs},participants:actors,
  scenarios,changes:[],evidence:[ev]});
const newApi=makeFeat('new','New API',[
  scenario('New operation',missing,makeRun([op('New API request','added',{type:'api_request',from:'p0',to:'p1'})],'New result'),{change:'added'})
]);
const oneField=makeFeat('field','One field',[
  scenario('One changed field',
    makeRun([op('Field delta','modified',{fieldGroups:[{id:'only',label:'Request',scope:'public_request',fields:[field('request.single.name','modified')]}]})],'Before'),
    makeRun([op('Field delta','modified',{fieldGroups:[{id:'only',label:'Request',scope:'public_request',fields:[field('request.single.name','modified')]}]})],'After'))
]);
const ordered=makeFeat('order','Reordered and removed operations',[scenario('Causality check',
  makeRun([op('a'),op('Removed integration','removed',{type:'api_request',to:'p6'}),op('b'),op('c')],'Old order'),
  makeRun([op('b'),op('a'),op('New downstream','added',{type:'api_request',to:'p5'}),op('c')],'New order'))]);
const mappingOnly=makeFeat('mapping','Mapping only',[scenario('Same public shape',
  makeRun([op('Call service','modified',{type:'api_request',to:'p6',mappings:[mapping]})],'Old destination'),
  makeRun([op('Call service','modified',{type:'api_request',to:'p6',mappings:[mapping]})],'New destination'))]);
const unknown=makeFeat('unknown','Unknown run',[scenario('Unverified',makeRun([],'Unknown state',[],'unknown','unknown'),
  makeRun([],'Unknown state',[],'unknown','unknown'))]);
const logicOnly=makeFeat('logic','Logic only',[scenario('Same public contract',
  makeRun([op('Decision','modified',{type:'decision',decision:{rule:'Before check',expression:'count > 0',nodeId:null,selectedEdgeId:null}})],'Before decision outcome',[],'success'),
  makeRun([op('Decision','modified',{type:'decision',decision:{rule:'After check',expression:'count > 1',nodeId:null,selectedEdgeId:null}})],'After decision outcome',[],'blocked'))]);
const guideActors=[
  {id:'p0',label:'Klient',kind:'client',description:'Ilustračný klient'},
  {id:'p1',label:'Platobná služba',kind:'backend',description:'Ilustračný backend'},
  {id:'p2',label:'Kontrola limitu',kind:'external',description:'Ilustračný systém limitov'}
];
function paymentScenario(amount, limit, title){
  const limited=amount>limit;
  const decision=(result,side)=>op('decision','modified',{
    type:'decision',title:'validateTransfer',businessLabel:'Backend rozhodne, či platbu pustí',
    description:result,
    decision:{rule:result,expression:side==='before'?'amount > 0':'amount > 0 && amount <= dailyLimit',nodeId:null,selectedEdgeId:null},
    facts:[{...fact('amount',amount),label:'Suma (EUR)'},...(side==='after'?[{...fact('dailyLimit',limit),label:'Denný limit (EUR)'}]:[])],
    businessStatus:side==='after'&&limited?'block':'pass'
  });
  const start=op('receive','unchanged',{type:'api_request',from:'p0',to:'p1',
    title:'POST /transfers',businessLabel:'Klient zadá platbu',description:'Klient odoslal požiadavku na prevod.',
    operation:{method:'POST',path:'/transfers',httpStatus:null,durationMs:null},request:[{...fact('amount',amount),label:'Suma (EUR)'}]});
  const lookup=op('limit','added',{type:'api_request',from:'p1',to:'p2',
    title:'GET /limits',businessLabel:'Backend si vyžiada denný limit',
    description:'Nový krok načíta limit pred rozhodnutím.',
    operation:{method:'GET',path:'/limits',httpStatus:null,durationMs:null}});
  const readLimit=op('limit-response','added',{type:'api_response',from:'p2',to:'p1',
    title:'GET /limits',businessLabel:'Systém vráti limit',
    description:'Backend použije limit pri rozhodovaní.',
    operation:{method:'GET',path:'/limits',httpStatus:200,durationMs:null},response:[{...fact('dailyLimit',limit),label:'Denný limit (EUR)'}],technicalStatus:'ok',
    mappings:[{id:'map-limit',label:'Denný limit v centoch',targetPath:'transferPolicy.dailyLimitCents',change:'added',before:null,
      after:{sources:[{participantId:'p2',path:'response.dailyLimit',value:limit,origin:'synthetic'}],
        expression:'response.dailyLimit × 100',result:limit*100,origin:'synthetic'},evidenceIds:['E1']}]});
  const before=makeRun([start,decision('Stačí kladná suma.','before')],'Platba by pokračovala');
  const after=makeRun([start,lookup,readLimit,decision(limited?'Suma prekročila denný limit.':'Suma je v dennom limite.','after')],
    limited?'Platba by sa zastavila':'Platba by pokračovala',[],limited?'blocked':'success');
  before.notes=[];after.notes=[];
  before.outcome.description='Platobná služba pustí prevod na ďalšie spracovanie.';
  after.outcome.description=limited?'Platobná služba zamietne prevod, pretože suma prekračuje denný limit.':'Platobná služba pustí prevod na ďalšie spracovanie.';
  return scenario(title,before,after,{category:'Denný limit',description:'Rovnaká požiadavka na prevod pred a po zavedení denného limitu.',
    inputs:[fact('amount',amount)],recommended:limited,
    diffs:[{id:'limits',label:'Pribudla kontrola limitu',description:'Ilustračný rozdiel pred a po.',kind:'modified',
      beforeValue:'Kladná suma',afterValue:'Kladná suma v dennom limite',beforeStepIds:['decision'],afterStepIds:['limit','limit-response','decision'],evidenceIds:['E1']}]});
}
const guide={...makeFeat('guide','Platba a denný limit',[
  paymentScenario(600,500,'Platba nad limitom'),
  paymentScenario(400,500,'Platba v limite')
]),participants:guideActors};
const caseData={schemaVersion:'2.0',title:'Illustrative backend sprint demo',subtitle:'Synthetic only',language:'en',
  scope:{repository:null,baseRef:null,targetRef:null,baseSha:null,targetSha:null,selection:'Illustrative fixture',notes:[]},
  summary:{businessValue:'Illustrative',highlights:[],limitations:[]},
  features:[makeFeat('complex','Complex feature',Array.from({length:15},(_,i)=>mkLong(i,false)),makeGraph(15)),
    makeFeat('stress','Stress feature',Array.from({length:50},(_,i)=>mkLong(i,true)),graph),newApi,oneField,ordered,mappingOnly,logicOnly,unknown]};
function embed(input){
  const json=JSON.stringify(input).replace(/[<>&\u2028\u2029]/g,k=>'\\u'+k.charCodeAt(0).toString(16).padStart(4,'0'));
  assert.equal((shell.match(/__DEMO_DATA_JSON__/g)||[]).length,1);
  return shell.replace('__DEMO_DATA_JSON__',()=>json);
}
assert.equal(Model.validate(caseData),caseData);
const pair=ordered.scenarios[0];let c=Model.compare(pair.before.steps,pair.after.steps);
assert.equal(c.split,true);assert.equal(c.moved.has('a')&&c.moved.has('b'),true);assert.equal(c.moved.has('c'),false);
for(const [i,r] of ['before','after'].entries())assert.equal(JSON.stringify(c.rows.flatMap(x=>x[r]?[x[r].id]:[])),JSON.stringify(pair[r].steps.map(x=>x.id)));
c=Model.compare([op('a'),op('b')],[op('a'),op('new','added'),op('b')]);assert.equal(c.moved.size,0);
const first=caseData.features[0].scenarios[0];const group=Model.fields([first.before.steps[0],first.after.steps[0]]);
assert.equal(group.length,4);assert.equal(group.reduce((sum,g)=>sum+g.fields.length,0),32);
assert.equal(Model.mappings([first.before.steps[4],first.after.steps[4]]).length,1);
const duplicate=structuredClone(caseData);duplicate.features[0].scenarios[0].after.steps[1].matchKey=duplicate.features[0].scenarios[0].after.steps[0].matchKey;
assert.throws(()=>Model.validate(duplicate),/duplicate matchKey/);
const bad=structuredClone(caseData);bad.features[0].scenarios[0].after.steps[0].from='no-such-participant';
assert.throws(()=>Model.validate(bad),/unknown reference/);
const unsafe=structuredClone(caseData);unsafe.features[0].evidence[0].url='javascript:alert(1)';
assert.throws(()=>Model.validate(unsafe),/unsafe evidence link/);
const hostile=structuredClone(newApi);hostile.scenarios[0].after.steps[0].businessLabel='</script><img src=x onerror=alert(1)>';
const hostileData={...caseData,features:[hostile]};
assert.equal(embed(hostileData).includes('<img src=x'),false);
assert.deepEqual(JSON.parse(embed(hostileData).split('type="application/json">')[1].split('</script>')[0]),hostileData);
if(process.argv[2]){
  if(process.argv[2]==='--pages'){
    const dir=process.argv[3];
    assert.ok(dir,'Pages output directory required');
    fs.mkdirSync(dir,{recursive:true});
    const sample={...caseData,title:'Backend demo · Ilustračná platba',subtitle:'Syntetický príklad',language:'sk',features:[guide,...caseData.features.filter(f=>f.id!=='stress')]};
    Model.validate(sample);
    fs.writeFileSync(path.join(dir,'index.html'),embed(sample));
  } else {
  const dir=process.argv[2];fs.mkdirSync(dir,{recursive:true});
  for(const [name,html] of [['demo',embed(caseData)],['hostile',embed(hostileData)],['unsafe',embed(unsafe)],['invalid',shell.replace('__DEMO_DATA_JSON__','{invalid')],['badref',embed(bad)]])fs.writeFileSync(path.join(dir,name+'.html'),html);
  }
}
console.log('Schema, referential integrity, before/after order, field and mapping deduplication, and safe embedding passed.');
