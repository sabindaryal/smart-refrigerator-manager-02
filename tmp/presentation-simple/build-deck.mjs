import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';
import sharp from 'sharp';
const root=process.cwd();
const build=path.join(root,'tmp/presentation-simple');
const out=path.join(root,'output/presentations/Smart-Refrigerator-Manager-Simple-Assessment-Presentation-v2.pptx');
const skill='/Users/sabindaryal/.codex/plugins/cache/openai-primary-runtime/presentations/26.1110.11613/skills/presentations';
await fs.mkdir(build,{recursive:true}); await fs.mkdir(path.dirname(out),{recursive:true});
const useSrc='/var/folders/xz/d75w7q0d3lscc5zphpt3vl8m0000gn/T/codex-clipboard-4ebd1060-f95e-4ccb-ac0b-b9b4986e139d.png';
const classSrc='/var/folders/xz/d75w7q0d3lscc5zphpt3vl8m0000gn/T/codex-clipboard-d6784af0-9589-4e2d-9d67-d75dbdacd612.png';
const sequenceSrc='/Users/sabindaryal/Downloads/donesmart-refrigerator-final-sequence.drawio.svg';
const useMeta=await sharp(useSrc).metadata();
const useH=Math.floor(useMeta.height/2);
for(let i=0;i<2;i++) await sharp(useSrc).extract({left:0,top:i*useH,width:useMeta.width,height:i===1?useMeta.height-i*useH:useH}).png().toFile(path.join(build,`usecase-part-${i+1}.png`));
const sequencePath=path.join(build,'sequence-full.png');
const browser=(await import('playwright')).chromium;
const b=await browser.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--no-sandbox']});
const pg=await b.newPage({viewport:{width:1852,height:3013},deviceScaleFactor:1});
await pg.goto('file://'+sequenceSrc,{waitUntil:'load'}); await pg.waitForTimeout(400); await pg.screenshot({path:sequencePath}); await b.close();
const seqMeta=await sharp(sequencePath).metadata(), seqH=Math.floor(seqMeta.height/3);
for(let i=0;i<3;i++) await sharp(sequencePath).extract({left:0,top:i*seqH,width:seqMeta.width,height:i===2?seqMeta.height-i*seqH:seqH}).png().toFile(path.join(build,`sequence-part-${i+1}.png`));
const C={bg:'#F7F8F5',ink:'#15251F',muted:'#66736C',green:'#267B5A',lime:'#BFE3D2',line:'#D9E2DB',white:'#FFFFFF',soft:'#EAF3EE',orange:'#C48034'};
const deck=Presentation.create({slideSize:{width:1280,height:720}});
function box(slide,pos,fill='none',lineFill='none',lw=0,geometry='rect') {return slide.shapes.add({geometry,position:pos,fill,line:{style:'solid',fill:lineFill,width:lw}})}
function txt(slide,str,pos,{size=24,color=C.ink,bold=false,font='Arial',align='left',italic=false}={}) {const s=box(slide,pos); s.text=str; s.text.style={fontFamily:font,fontSize:size,color,bold,italic,alignment:align,verticalAlignment:'middle',wrap:true}; return s;}
function base(title,section='',number='') {const s=deck.slides.add(); s.background.fill=C.bg; if(section)txt(s,section.toUpperCase(),{left:72,top:42,width:760,height:24},{size:13,color:C.green,bold:true}); txt(s,title,{left:72,top:78,width:1136,height:60},{size:40,bold:true}); box(s,{left:72,top:151,width:58,height:4},C.green,'none',0); if(number)txt(s,String(number).padStart(2,'0'),{left:1150,top:665,width:58,height:26},{size:15,color:C.muted,align:'right'}); return s;}
async function img(s,p,pos,alt){const bytes=await fs.readFile(p); s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',alt,fit:'contain',position:pos});}
function notes(s,t){s.speakerNotes.text=t;}

// 1. Cover
{
 const s=deck.slides.add(); s.background.fill=C.bg;
 box(s,{left:0,top:0,width:22,height:720},C.green);
 txt(s,'GROUP 10  /  CN7021 COMPONENT 1',{left:84,top:90,width:800,height:34},{size:17,color:C.green,bold:true});
 txt(s,'Smart Refrigerator\nManager',{left:82,top:180,width:980,height:170},{size:64,bold:true});
 txt(s,'A concise system analysis and development plan',{left:86,top:370,width:830,height:48},{size:27,color:C.muted});
 box(s,{left:86,top:460,width:66,height:5},C.green);
 txt(s,'Sabind Daryal  ·  Harsha',{left:86,top:490,width:650,height:38},{size:23,color:C.ink,bold:true});
 txt(s,'Case study, requirements, supplied UML diagrams, Scrum, COCOMO and prototype',{left:86,top:550,width:1000,height:34},{size:18,color:C.muted});
 notes(s,'Project evidence: current Smart Refrigerator Manager repository and the student-supplied diagrams and lecture material.');
}
// 2. Case study
{
 const s=base('Case study','The problem in everyday use',2);
 txt(s,'A household buys food in different units, forgets what is already stored, and throws food away when it expires.',{left:72,top:184,width:1090,height:84},{size:30,bold:true});
 const rows=[
  ['01','Record stock','Add 3 tomatoes as pieces and 1 litre of milk as volume, each with an expiry date.'],
  ['02','Use part of an item','Record using 1 tomato and 250 mL of milk. The remaining stock is 2 tomatoes and 750 mL.'],
  ['03','Choose what to do next','See expiry reminders, record discarded food in waste history, and request menu ideas using current stock.']
 ];
 rows.forEach((r,i)=>{const y=315+i*104; txt(s,r[0],{left:76,top:y,width:54,height:44},{size:23,color:C.green,bold:true}); txt(s,r[1],{left:150,top:y,width:270,height:42},{size:25,bold:true}); txt(s,r[2],{left:440,top:y,width:710,height:60},{size:21,color:C.muted}); if(i<2)box(s,{left:150,top:y+78,width:990,height:1},C.line);});
 notes(s,'Scenario synthesised from the project features: quantity and unit management, partial consumption, expiry reminders, waste history and inventory-based menu suggestions. See README.md and docs/03-requirements.md in the project.');
}
// 3. Functional requirements
{
 const s=base('Functional requirements','System behaviour',3);
 const items=[
  ['FR1  Accounts','Register, sign in and sign out. Reset a forgotten password using a one-time email code.'],
  ['FR2  Profile and language','Update display name and preferences. Switch between English and Japanese.'],
  ['FR3  Inventory','Add and edit food, quantity, unit, category, storage state and expiry date.'],
  ['FR4  Partial use','Consume a measured amount and keep the remaining quantity in stock.'],
  ['FR5  Waste history','Record quantity and reason for discarded food. View dated waste records and insights.'],
  ['FR6  Menu suggestions','Suggest meals from available ingredients and saved dietary preferences.'],
  ['FR7  Find and prioritise','Search, filter and sort food. Show items approaching or past expiry.']
 ];
 items.forEach((it,i)=>{const col=i<4?0:1;const row=i<4?i:i-4;const x=72+col*578,y=182+row*118;txt(s,it[0],{left:x,top:y,width:510,height:32},{size:22,color:C.green,bold:true});txt(s,it[1],{left:x,top:y+38,width:520,height:66},{size:18,color:C.ink});});
 txt(s,'AI provider integration is optional. Local ingredient matching works without it.',{left:650,top:570,width:540,height:44},{size:17,color:C.muted,italic:true});
 notes(s,'Requirements reflect the project README, docs/03-requirements.md and current implementation. Optional AI provider configuration is documented in README.md.');
}
// 4-5 Use case diagram, exact supplied image split only for legibility
for(let i=1;i<=2;i++){
 const s=base(`Use case diagram · part ${i} of 2`,'Original student diagram',3+i);
 await img(s,path.join(build,`usecase-part-${i}.png`),{left:144,top:170,width:992,height:490},`Supplied Smart Refrigerator use case diagram, section ${i} of 2`);
 notes(s,`Source: exact user-supplied use case diagram PNG. The source image is divided into two horizontal crops for slide readability; no UML elements or labels were redrawn. Original image: ${useSrc}`);
}
// 6 Class diagram, unchanged user diagram
{
 const s=base('Class diagram','Original student diagram',6);
 await img(s,classSrc,{left:72,top:200,width:1136,height:430},'Supplied Smart Refrigerator Manager UML class diagram');
 txt(s,'Main entities shown: User, Food, WasteEvent, ShoppingItem and HouseholdShare.',{left:90,top:646,width:1080,height:28},{size:17,color:C.muted,align:'center'});
 notes(s,`Source: exact user-supplied class diagram PNG. The class diagram was placed without redrawing. Original image: ${classSrc}`);
}
// 7-9 Main sequence diagram, exact supplied SVG rendered and segmented without altering content
for(let i=1;i<=3;i++){
 const s=base(`Main sequence diagram · part ${i} of 3`,'Original student diagram',6+i);
 await img(s,path.join(build,`sequence-part-${i}.png`),{left:72,top:173,width:1136,height:465},`Supplied main sequence diagram, section ${i} of 3`);
 txt(s,['Inventory load and add food','Partial consumption and waste recording','Menu suggestions and response flow'][i-1],{left:120,top:650,width:1040,height:26},{size:16,color:C.muted,align:'center'});
 notes(s,`Source: exact user-supplied final draw.io SVG sequence diagram. The SVG was rendered and divided into three horizontal crops only to improve legibility; the sequence content was not redrawn or edited. Original: ${sequenceSrc}`);
}
// 10 Scrum plan
{
 const s=base('Two-month Scrum plan','Four two-week sprints',10);
 const rows=[
  ['Weeks 1–2','Sprint 1','Confirm stories and acceptance criteria; account flows, profile and English/Japanese interface.'],
  ['Weeks 3–4','Sprint 2','Inventory quantities and units; expiry reminders; measured partial consumption.'],
  ['Weeks 5–6','Sprint 3','Waste recording and history; inventory-based menu suggestion and preference handling.'],
  ['Weeks 7–8','Sprint 4','Integration, usability review, defect fixes, demonstration and assessment evidence.']
 ];
 txt(s,'Two months = four planned two-week sprints. Review working software at every sprint review.',{left:72,top:178,width:1100,height:42},{size:22,color:C.muted});
 rows.forEach((r,i)=>{const y=250+i*77;txt(s,r[0],{left:76,top:y,width:145,height:34},{size:18,color:C.green,bold:true});txt(s,r[1],{left:240,top:y,width:150,height:34},{size:20,bold:true});txt(s,r[2],{left:410,top:y,width:740,height:48},{size:18});if(i<3)box(s,{left:76,top:y+60,width:1080,height:1},C.line);});
 box(s,{left:72,top:575,width:1136,height:1},C.line);
 txt(s,'Sabind Daryal',{left:78,top:595,width:175,height:28},{size:18,color:C.green,bold:true});txt(s,'Application coding and implementation',{left:250,top:595,width:335,height:28},{size:17,color:C.muted});
 txt(s,'Harsha',{left:640,top:595,width:90,height:28},{size:18,color:C.green,bold:true});txt(s,'ScrumDesk, backlog, acceptance, documentation and evidence',{left:735,top:595,width:440,height:42},{size:16,color:C.muted});
 notes(s,'Proposed two-month Scrum schedule, not a verified record of completed sprint events. Four two-week sprints are a planning assumption. Role split follows the project assessment instructions: Sabind handles application coding; Harsha handles ScrumDesk/backlog, acceptance, documentation and evidence. Scrum is the iterative delivery framework, separate from COCOMO estimation.');
}
// 11 COCOMO
{
 const s=base('COCOMO estimate for a two-month target','Basic COCOMO 1981 · organic mode assumed',11);
 txt(s,'Project code size',{left:78,top:194,width:320,height:30},{size:19,color:C.muted});txt(s,'1.749 KLOC',{left:78,top:232,width:420,height:58},{size:38,bold:true});
 txt(s,'Effort',{left:520,top:194,width:260,height:30},{size:19,color:C.muted});txt(s,'4.32 person-months',{left:520,top:232,width:600,height:58},{size:34,bold:true});
 txt(s,'Nominal schedule',{left:78,top:330,width:330,height:30},{size:19,color:C.muted});txt(s,'4.36 months',{left:78,top:368,width:420,height:58},{size:38,bold:true});
 box(s,{left:72,top:458,width:1136,height:1},C.line);
 txt(s,'E = 2.4 × KLOC¹·⁰⁵',{left:78,top:484,width:500,height:40},{size:24,color:C.green,bold:true});
 txt(s,'D = 2.5 × E⁰·³⁸',{left:610,top:484,width:500,height:40},{size:24,color:C.green,bold:true});
 txt(s,'The two-month Scrum schedule is shorter than this nominal estimate. Treat it as a reduced-scope target or revise the staffing and schedule.',{left:78,top:550,width:1085,height:68},{size:21,bold:true});
 txt(s,'LOC count: 1,749 nonblank, non-comment production lines across Java, HTML, CSS and JavaScript. Estimates cover this codebase size, not verified remaining work.',{left:78,top:632,width:1085,height:36},{size:14,color:C.muted});
 notes(s,'Source: Lecture 6 COCOMO for CN7021, slide 24 gives Basic COCOMO 1981 organic coefficients a=2.4, b=1.05, c=2.5, d=0.38; formulas E=a×KLOC^b and D=c×E^d. Calculation from 1.749 KLOC: E=2.4×1.749^1.05=4.3166 person-months, rounded 4.32; D=2.5×4.3166^0.38=4.3581 months, rounded 4.36. Code size counts nonblank, non-comment production lines across src/main Java, HTML, CSS and JS files; this differs from raw physical SLOC conventions. Organic mode is an assumption for a small standalone application. Two months is a target Scrum timebox, not an output supported by this nominal COCOMO estimate.');
}
// 12 Prototype
{
 const s=base('Prototype','Current application dashboard',12);
 await img(s,path.join(build,'prototype-dashboard-viewport.png'),{left:72,top:180,width:940,height:472},'Screenshot of the running Smart Refrigerator Manager dashboard in English');
 txt(s,'20',{left:1045,top:214,width:120,height:62},{size:50,bold:true,color:C.green});
 txt(s,'sample food items',{left:1045,top:273,width:165,height:45},{size:17,color:C.muted});
 txt(s,'The dashboard shows inventory, expiry reminders, waste history, shopping list and menu ideas.',{left:1045,top:344,width:165,height:142},{size:18});
 txt(s,'Language selector: English / 日本語',{left:1045,top:525,width:170,height:55},{size:16,color:C.green,bold:true});
 notes(s,'Prototype evidence: screenshot captured from the running project in the local development profile using the seeded demo account, with the dashboard language set to English. The screenshot shows current UI, not a new speculative mock-up.');
}

const candidate=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidate);
for(let i=0;i<deck.slides.items.length;i++){
 const slide=deck.slides.items[i];
 const blob=await deck.export({slide,format:'png',scale:1}); await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));
}
const {finalizePresentation}=await import('file://'+path.join(skill,'container_tools/artifact_tool_utils.mjs'));
const final=await finalizePresentation({
 workspaceDir:root,candidatePath:candidate,finalPath:out,pythonExecutable:'/Users/sabindaryal/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
 explicitTotalSlideCount:12,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation-v2.json')
});
console.log(JSON.stringify({out,slideCount:deck.slides.items.length,final},null,2));
