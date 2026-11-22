import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const ROOT = '/Users/sabindaryal/Downloads/smart-refrigerator-manager-02-main 2';
const BUILD = path.join(ROOT, 'tmp/presentation-build');
const OUT = path.join(BUILD, 'candidate.pptx');
const W = 1280, H = 720;
const C = {
  bg: '#F6F8F4', paper: '#FFFFFF', ink: '#17312A', muted: '#68776F',
  green: '#2F7D5A', green2: '#4A9A70', mint: '#E2F1E7', mint2: '#F0F7F2',
  teal: '#287F83', tealBg: '#E2F2F1', orange: '#E28A57', orangeBg: '#FBEEE5',
  yellow: '#D5A938', yellowBg: '#F7F0D9', border: '#D8E2DB',
  gray: '#F0F3F0', dark: '#10251F', white: '#FFFFFF', red: '#B65B51', redBg: '#F9E9E7',
};
const FONT = 'Arial';
const pres = Presentation.create({slideSize:{width:W,height:H}});

function shape(slide, geometry, x,y,w,h, fill='none', stroke='none', strokeWidth=0, name) {
  return slide.shapes.add({
    geometry, name,
    position:{left:x,top:y,width:w,height:h},
    fill,
    line:{style:'solid',fill:stroke,width:strokeWidth},
  });
}
function text(slide, x,y,w,h, value, opts={}) {
  const s=shape(slide,'textbox',x,y,w,h,opts.fill??'none',opts.stroke??'none',opts.strokeWidth??0,opts.name);
  s.text=value;
  s.text.style={
    typeface:opts.font??FONT,
    fontSize:opts.size??20,
    color:opts.color??C.ink,
    bold:opts.bold??false,
    alignment:opts.align??'left',
    verticalAlignment:opts.valign??'middle',
    wrap:'square',
    autoFit:opts.autoFit??'shrinkText',
    insets:opts.insets??0,
    lineSpacing:opts.lineSpacing,
  };
  return s;
}
function box(slide,x,y,w,h,fill=C.paper,stroke=C.border,r=16) {
  return slide.shapes.add({geometry:'roundRect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width:1},borderRadius:r});
}
function line(slide,x1,y1,x2,y2,color=C.border,width=2,style='solid') {
  const left=Math.min(x1,x2), top=Math.min(y1,y2), ww=Math.max(1,Math.abs(x2-x1)), hh=Math.max(1,Math.abs(y2-y1));
  const p1={x:x1-left,y:y1-top}, p2={x:x2-left,y:y2-top};
  return slide.shapes.add({geometry:'custom',position:{left,top,width:ww,height:hh},fill:'none',line:{style,fill:color,width},customPaths:[{width:ww,height:hh,commands:[{moveTo:p1},{lineTo:p2}]}]});
}
function hArrow(slide,x1,x2,y,label,{color=C.green,dashed=false,returning=false,labelSize=14,labelColor=C.ink}={}) {
  const left=Math.min(x1,x2), right=Math.max(x1,x2);
  line(slide,left,y,right-7,y,color,1.8,dashed?'dashed':'solid');
  const t=returning?left:right-8;
  const pts=returning?[[8,0],[0,5],[8,10]]:[[0,0],[8,5],[0,10]];
  slide.shapes.add({geometry:'custom',position:{left:t,top:y-5,width:8,height:10},fill:color,line:{style:'solid',fill:color,width:1},customPaths:[{width:8,height:10,commands:[{moveTo:{x:pts[0][0],y:pts[0][1]}},{lineTo:{x:pts[1][0],y:pts[1][1]}},{lineTo:{x:pts[2][0],y:pts[2][1]}},{close:{}}]}]});
  const mid=(left+right)/2;
  const tw=Math.min(380,Math.max(180,right-left+20));
  if (label) text(slide,mid-tw/2,y-23,tw,20,label,{size:labelSize,color:labelColor,align:'center',valign:'middle',fill:C.bg});
}
function actor(slide,x,y,label) {
  shape(slide,'ellipse',x-10,y-44,20,20,C.paper,C.ink,1.7);
  line(slide,x,y-24,x,y+14,C.ink,1.8);
  line(slide,x-17,y-7,x+17,y-7,C.ink,1.8);
  line(slide,x,y+14,x-15,y+34,C.ink,1.8);
  line(slide,x,y+14,x+15,y+34,C.ink,1.8);
  text(slide,x-62,y+38,124,30,label,{size:14,bold:true,align:'center',color:C.ink});
}
function addFooter(slide,n,total=15) {
  line(slide,60,678,1220,678,C.border,1);
  text(slide,60,682,500,22,'SMART REFRIGERATOR MANAGER  ·  GROUP 10',{size:11,bold:true,color:C.muted});
  text(slide,1150,682,70,22,`${String(n).padStart(2,'0')} / ${String(total).padStart(2,'0')}`,{size:11,color:C.muted,align:'right'});
}
function baseSlide(n,title,subtitle='') {
  const s=pres.slides.add(); s.background.fill=C.bg;
  shape(s,'rect',0,0,12,H,C.green,'none',0);
  text(s,58,34,1090,26,'CN7021  /  COMPONENT 1',{size:12,bold:true,color:C.green});
  text(s,58,62,1160,56,title,{size:34,bold:true,color:C.dark});
  if(subtitle) text(s,60,116,1130,28,subtitle,{size:16,color:C.muted});
  addFooter(s,n);
  return s;
}
function note(slide,textValue) { slide.speakerNotes.text=textValue; }
function pill(slide,x,y,w,label,fill=C.mint,color=C.green) {
  box(slide,x,y,w,28,fill,fill,14); text(slide,x+6,y,w-12,28,label,{size:12,bold:true,color,align:'center'});
}
function card(slide,x,y,w,h,kicker,title,body,accent=C.green) {
  box(slide,x,y,w,h,C.paper,C.border,14);
  shape(slide,'rect',x,y,5,h,accent,'none',0);
  text(slide,x+18,y+13,w-36,20,kicker,{size:12,bold:true,color:accent});
  text(slide,x+18,y+37,w-36,30,title,{size:19,bold:true,color:C.ink});
  text(slide,x+18,y+70,w-36,h-80,body,{size:15,color:C.muted,valign:'top'});
}

// 1. Cover
{
 const s=pres.slides.add(); s.background.fill=C.dark;
 shape(s,'rect',0,0,18,H,C.green2,'none',0);
 text(s,72,72,580,26,'CN7021  ·  COMPONENT 1  ·  GROUP 10',{size:15,bold:true,color:'#A5D7B5'});
 text(s,72,150,610,150,'Smart Refrigerator\nManager',{size:54,bold:true,color:C.white,valign:'top'});
 text(s,74,330,570,74,'A web system for accurate food stock, lower waste and practical meal planning',{size:24,color:'#D1E2D8',valign:'top'});
 line(s,74,440,560,440,'#537263',2);
 text(s,74,465,530,40,'Sabind Daryal  ·  Harsha',{size:22,bold:true,color:C.white});
 text(s,74,515,510,28,'Software engineering project presentation',{size:16,color:'#AABDB2'});
 // Refrigerator illustration
 box(s,820,92,330,525,'#F7FAF7','#C2D5C9',28);
 shape(s,'rect',845,120,280,3,'#D8E4DC','none',0);
 shape(s,'rect',845,366,280,3,'#D8E4DC','none',0);
 shape(s,'roundRect',1090,205,9,92,C.green,'none',0,undefined);
 shape(s,'roundRect',1090,430,9,92,C.green,'none',0,undefined);
 // Simple food silhouettes on shelves
 pill(s,862,154,100,'INVENTORY',C.mint,C.green);
 box(s,865,218,74,104,'#E8F3EA','#C7DACD',12); text(s,870,220,64,25,'Milk',{size:14,bold:true,align:'center'}); shape(s,'rect',884,248,36,52,'#FFFFFF','#BCD2C2',7); shape(s,'rect',888,240,28,10,C.yellow,'none');
 shape(s,'ellipse',972,243,48,48,'#D85C4E','#C9493C',1); shape(s,'ellipse',1008,258,42,42,'#E58B4F','#D47A40',1); shape(s,'ellipse',958,289,40,40,'#E6B846','#D5A63A',1);
 pill(s,865,395,114,'WASTE HISTORY',C.orangeBg,C.red);
 box(s,865,444,235,100,'#FFF8F2','#F0D7C4',12);
 text(s,882,455,190,22,'Use what you have',{size:15,bold:true,color:C.ink});
 text(s,882,483,190,40,'Simple stock updates keep\nquantities meaningful.',{size:13,color:C.muted,valign:'top'});
 text(s,845,570,280,24,'TRACK  ·  USE  ·  REDUCE WASTE',{size:11,bold:true,color:C.green,align:'center'});
 note(s,'Introduce Group 10: Sabind Daryal and Harsha. The application extends an existing web-based refrigerator inventory system. The presentation covers the case study, requirements, UML models, prototype, Scrum process and a COCOMO estimate. Team role allocation is described later. Sources: README.md; docs/01-project-overview.md; docs/10-release-3-enhancement-plan.md.');
}

// 2. Case study
{
 const s=baseSlide(2,'The household problem is simple — the data is not','Illustrative household case study');
 box(s,60,165,660,450,C.paper,C.border,20);
 text(s,88,188,520,28,'A SHARED FRIDGE, ONE WEEK OF MEALS',{size:13,bold:true,color:C.green});
 text(s,88,232,560,56,'What is still in the fridge?',{size:30,bold:true,color:C.dark});
 const items=[['3','tomatoes','pieces'],['1','milk','litre'],['1','cooked rice','portion']];
 items.forEach((it,i)=>{
   const x=90+i*198;
   box(s,x,322,176,110,[C.mint2,C.tealBg,C.yellowBg][i],C.border,16);
   text(s,x+16,335,58,48,it[0],{size:34,bold:true,color:[C.green,C.teal,C.yellow][i]});
   text(s,x+72,339,90,25,it[1],{size:17,bold:true});
   text(s,x+72,369,90,23,it[2],{size:14,color:C.muted});
 });
 text(s,90,464,580,98,'One tomato is used → two remain.\n250 mL of spoiled milk is recorded as waste → 750 mL remains, with a history event.',{size:20,color:C.ink,valign:'top'});
 box(s,760,165,460,450,C.dark,C.dark,20);
 text(s,796,198,380,26,'WHY THE EXTENSION MATTERS',{size:13,bold:true,color:'#A5D7B5'});
 const problems=[
  ['01','Stock is forgotten','Users buy duplicates or discover food after it expires.'],
  ['02','Units are unclear','“1” cannot tell a user whether milk is one litre or one piece.'],
  ['03','Waste disappears','Deleting food loses the reason and quantity discarded.'],
 ];
 problems.forEach((p,i)=>{
   const y=250+i*105;
   text(s,796,y,46,32,p[0],{size:15,bold:true,color:'#A5D7B5'});
   text(s,850,y,322,28,p[1],{size:20,bold:true,color:C.white});
   text(s,850,y+34,320,52,p[2],{size:15,color:'#CEDDD4',valign:'top'});
 });
 note(s,'This is an illustrative scenario, not a reported user study. A household has three tomatoes, one litre of milk and one portion of cooked rice. When one tomato is consumed, the inventory should retain two pieces. If 250 mL of milk is discarded, active stock should fall to 750 mL and a WasteEvent should record the discarded amount and reason. The distinction between consume and waste is central to the project. Sources: README.md; FoodService.java; WasteService.java; WasteEvent.java.');
}

// 3. Project evolution/scope
{
 const s=baseSlide(3,'One system, developed in releases','The extension builds on the original inventory rather than replacing it');
 const stages=[
  {x:62,title:'Existing foundation',tag:'BASE SYSTEM',color:C.teal,fill:C.tealBg,items:['Accounts and sign-in','Food inventory','Expiry status and search']},
  {x:455,title:'Core enhancement',tag:'RELEASE 2',color:C.green,fill:C.mint,items:['English / Japanese UI','Measured use and waste history','Inventory-aware menu suggestions']},
  {x:848,title:'Household tools',tag:'RELEASE 3',color:C.orange,fill:C.orangeBg,items:['Sharing and shopping list','Expiry reminders and preferences','Waste insights and sorting']},
 ];
 stages.forEach((a,i)=>{
   box(s,a.x,196,350,360,C.paper,C.border,20);
   pill(s,a.x+24,220,110,a.tag,a.fill,a.color);
   text(s,a.x+24,270,300,48,a.title,{size:26,bold:true,color:C.dark});
   a.items.forEach((it,j)=>{
      shape(s,'ellipse',a.x+26,341+j*57,12,12,a.color,a.color,0);
      text(s,a.x+50,330+j*57,270,40,it,{size:17,color:C.ink});
   });
   if(i<2){
     line(s,a.x+350,376,a.x+382,376,C.green,2);
     shape(s,'chevron',a.x+366,366,26,20,C.green,'none',0);
   }
 });
 box(s,62,579,1136,60,C.yellowBg,C.yellowBg,16);
 text(s,84,592,1090,32,'Future scope: a Flutter QR-scanning client is planned separately; it is not part of this web release.',{size:16,bold:true,color:'#7A5E13'});
 note(s,'The project starts from an existing Java/Spring Boot web app with accounts, inventory, expiry status and search. The described enhancements add English/Japanese localization, measured consumption, waste history, and inventory-aware menu suggestions. The current release plan adds household sharing, shopping lists, reminders, recipe preferences, waste insights and enhanced sorting. The Flutter QR app was explicitly deferred. Sources: README.md; docs/01-project-overview.md; docs/10-release-3-enhancement-plan.md.');
}

// 4. Functional requirements
{
 const s=baseSlide(4,'Functional requirements','The core system must support these user-visible actions');
 const reqs=[
  ['FR-01','Accounts and recovery','Register, sign in/out, edit profile and reset a password using a single-use email code.'],
  ['FR-02','Language selection','Use English or Japanese across login and dashboard; retain the signed-in user’s preference.'],
  ['FR-03','Inventory records','Add, update and remove food with expiry date, storage type, decimal quantity and explicit unit.'],
  ['FR-04','Measured consumption','Enter the amount used; subtract it from stock and remove the item only when it reaches zero.'],
  ['FR-05','Waste tracking','Record discarded amount and reason; update stock and save the waste event together.'],
  ['FR-06','Find and prioritize','Search, filter, sort and review items due within the configured reminder window.'],
  ['FR-07','Menu suggestions','Suggest recipes from available food; use local matching or an optionally configured AI provider.'],
  ['FR-08','Household planning','Share fridge access, manage shopping items, save recipe preferences and review waste insights.'],
 ];
 reqs.forEach((r,i)=>{
   const col=i%2, row=Math.floor(i/2), x=60+col*590, y=156+row*119;
   card(s,x,y,560,104,r[0],r[1],r[2],[C.green,C.teal,C.green,C.orange,C.orange,C.teal,C.green,C.yellow][i]);
 });
 note(s,'These are presentation-level functional requirements based on the current README, the release 3 plan, and implemented controller/service behavior. Password reset codes are single use and expire after 10 minutes. English and Japanese are offered by the profile language control; a Nepali message bundle exists but is not an offered user setting. AI suggestions are optional and require configuration plus an appropriate privacy notice. Sources: README.md; docs/10-release-3-enhancement-plan.md; FeatureController.java; UserController.java; FoodController.java.');
}

// 5. Non-functional requirements
{
 const s=baseSlide(5,'Quality requirements protect trust','The system must keep behavior predictable as features grow');
 const nfr=[
  ['SECURITY','Authenticated requests','Protect accounts with Spring Security and BCrypt password hashing.'],
  ['OWNERSHIP','Per-user / household access','Check access on the server before returning or changing fridge data.'],
  ['INTEGRITY','Atomic waste recording','Commit stock reduction and its WasteEvent together, or roll both back.'],
  ['USABILITY','Clear quantities and feedback','Show units, remaining stock, expiry state and non-blocking confirmation feedback.'],
  ['LOCALIZATION','Consistent English / Japanese','Translate forms, placeholders, messages and dynamic dashboard text.'],
  ['MAINTAINABILITY','Separate responsibilities','Keep controllers, services, repositories and UI concerns cohesive.'],
 ];
 nfr.forEach((r,i)=>{
   const col=i%3,row=Math.floor(i/3),x=60+col*390,y=168+row*215;
   card(s,x,y,360,184,r[0],r[1],r[2],[C.green,C.teal,C.orange,C.yellow,C.green,C.teal][i]);
 });
 box(s,60,607,1140,42,C.mint2,C.mint2,12);
 text(s,80,612,1090,32,'Privacy boundary: inventory and preferences go to an external AI provider only when the optional provider is configured.',{size:15,bold:true,color:C.green});
 note(s,'The security requirements are grounded in current Spring Security, BCrypt, authenticated principal handling and household-service access checks. WasteService.recordWaste is transactional. The browser uses custom styled confirmations/toasts. Localization supports English/Japanese in the user-facing setting. Coupling and cohesion are supported by the controller/service/repository separation. For privacy, menu inventory and profile preferences are sent to the configured AI service only if AI is enabled; the README warns to add a privacy notice before enabling it. Sources: README.md; SecurityConfig.java; HouseholdService.java; WasteService.java; i18n.js; docs/04-system-design.md.');
}

// 6. Use case diagram (redrawn from supplied image)
{
 const s=baseSlide(6,'UML use-case diagram','Main guest and authenticated-user interactions');
 // Boundary and group labels
 box(s,258,138,942,524,'#FBFDFB',C.border,12);
 text(s,286,145,400,26,'SMART REFRIGERATOR MANAGER',{size:12,bold:true,color:C.muted});
 actor(s,130,253,'Guest');
 actor(s,130,510,'Authenticated user');
 const rows=[
   ['Create account',160,'guest'],['Sign in',201,'guest'],['Request password reset',242,'guest'],['Verify reset code',283,'guest'],['Set new password',324,'guest'],
   ['Manage profile, language and recipe preferences',374,'user'],['Manage accessible food inventory',415,'user'],['Consume a measured quantity',456,'user'],['Record waste and view history',497,'user'],['Get menu suggestions',538,'user'],['Get AI-assisted suggestions (optional)',579,'user'],['Manage shopping list and fridge sharing',620,'user'],
 ];
 for(const [label,y,role] of rows){
   const cy=y+16, originY=role==='guest'?253:510;
   line(s,150,originY,406,cy,'#9AACA1',1.1);
 }
 rows.forEach(([label,y])=>{
   shape(s,'ellipse',405,y,555,32,C.white,'#8EAA99',1.2);
   text(s,420,y+1,525,30,label,{size:14,bold:false,color:C.ink,align:'center'});
 });
 // UML relationships: base use case points to included reset-code verification; optional AI case extends regular menu suggestions.
 line(s,960,340,985,340,C.teal,1.6,'dashed');
 line(s,960,299,985,299,C.teal,1.6,'dashed');
 line(s,985,340,985,299,C.teal,1.6,'dashed');
 shape(s,'triangle',979,291,12,10,C.teal,C.teal,0);
 text(s,1000,307,130,21,'«include»',{size:12,bold:true,color:C.teal});
 line(s,960,595,985,595,C.orange,1.6,'dashed');
 line(s,960,554,985,554,C.orange,1.6,'dashed');
 line(s,985,595,985,554,C.orange,1.6,'dashed');
 shape(s,'triangle',979,546,12,10,C.orange,C.orange,0);
 text(s,1000,562,125,21,'«extend»',{size:12,bold:true,color:'#B4683D'});
 pill(s,1020,174,144,'Guest flows',C.tealBg,C.teal);
 pill(s,1020,389,170,'Signed-in flows',C.mint,C.green);
 note(s,'This is a simplified, slide-sized redraw of the supplied use-case diagram. It keeps only the two actors requested: Guest and Authenticated user. UML include: setting a new password includes verifying the reset code. UML extend: AI-assisted suggestions are an optional extension of menu suggestions. Other authenticated features shown include profile/preferences, accessible inventory, measured consumption, waste history, shopping list and fridge sharing. The Flutter QR scanner and external AI/SMTP actors are not shown. Sources: supplied use-case image; UserController.java; FeatureController.java; HouseholdController.java; ShoppingController.java; FoodController.java.');
}

// 7. Architecture
{
 const s=baseSlide(7,'Layered architecture keeps changes focused','A browser client calls Spring APIs; services contain the business rules');
 const y=212, h=220, w=230, xs=[68,344,620,896];
 const nodes=[
  ['PRESENTATION','Thymeleaf views','HTML · CSS · Vanilla JS',C.teal,C.tealBg],
  ['API','Spring controllers','Auth · Food · Waste\nShopping · Household',C.green,C.mint],
  ['BUSINESS','Application services','Validation · ownership\ntransactions · suggestions',C.orange,C.orangeBg],
  ['PERSISTENCE','JPA repositories','MySQL / PostgreSQL\nH2 for local demo',C.yellow,C.yellowBg],
 ];
 nodes.forEach((n,i)=>{
  box(s,xs[i],y,w,h,C.paper,C.border,18);
  pill(s,xs[i]+18,y+18,110,n[0],n[4],n[3]);
  text(s,xs[i]+18,y+68,w-36,44,n[1],{size:21,bold:true,color:C.dark});
  text(s,xs[i]+18,y+120,w-36,68,n[2],{size:16,color:C.muted,valign:'top'});
  if(i<3) hArrow(s,xs[i]+w+4,xs[i+1]-4,y+111,'',{color:C.green,labelSize:1});
 });
 box(s,68,470,1058,80,C.dark,C.dark,18);
 text(s,94,485,220,30,'SPRING SECURITY',{size:15,bold:true,color:'#A5D7B5'});
 text(s,310,480,780,48,'Authentication, session handling and authorization checks surround protected API requests.',{size:18,color:C.white});
 const stack=['Java 21','Spring Boot 3','Spring Security','Spring Data JPA','Vanilla JS','Maven'];
 stack.forEach((label,i)=>pill(s,68+i*174,588,148,label,i===2?C.orangeBg:C.mint2,i===2?'#B4683D':C.green));
 note(s,'Architecture follows a cohesive three-layer application design: browser presentation, controllers, services and repositories. Spring Security protects the API and session. HouseholdService centralizes data access decisions; WasteService owns transactional waste logic; MenuSuggestionService contains local matching and optional provider use; ShoppingListService owns shopping validation. Local profile uses H2; MySQL is optional and production profile uses PostgreSQL. Sources: README.md; docs/04-system-design.md; controllers and services under src/main/java/com/example/springphoto.');
}

// 8. Class diagram
{
 const s=baseSlide(8,'UML class diagram','Core persistent entities and their ownership relationships');
 // User class
 box(s,445,144,390,183,C.paper,C.border,10);
 shape(s,'rect',445,144,390,38,C.dark,C.dark,0);
 text(s,458,146,360,34,'User',{size:19,bold:true,color:C.white,align:'center'});
 text(s,463,190,354,126,'id · username · email · displayName\npreferredLanguage · password · enabled\nexpiryReminderDays · dietaryPreference\nallergies · servings · maxCookingMinutes\nresetCodeHash · resetCodeExpiresAt',{size:14,color:C.ink,valign:'top'});
 const classes=[
  {x:35,title:'Food',lines:'id · name · category · expiryDate\nquantity: BigDecimal · unit\nstorageType · needsRestock\nuser: User (optional)\ngetStatus() · getStatusMessage()',accent:C.green},
  {x:345,title:'WasteEvent',lines:'id · foodName · category\nquantity: BigDecimal · unit\nreason · recordedAt\nuser: User (required)',accent:C.orange},
  {x:655,title:'ShoppingItem',lines:'id · name\nquantity: BigDecimal · unit\npurchased: boolean\nuser: User (required)',accent:C.teal},
  {x:965,title:'HouseholdShare',lines:'id\nowner: User (required)\nmember: User (required)\nunique owner/member pair',accent:C.yellow},
 ];
 classes.forEach(c=>{
   box(s,c.x,412,280,176,C.paper,C.border,10);
   shape(s,'rect',c.x,412,280,36,c.accent,c.accent,0);
   text(s,c.x+8,413,264,32,c.title,{size:18,bold:true,color:C.white,align:'center'});
   text(s,c.x+14,458,252,120,c.lines,{size:14,color:C.ink,valign:'top'});
   line(s,640,327,c.x+140,412,'#71867B',1.5);
 });
 // Relationship labels and explanatory strip
 text(s,50,365,265,31,'User 1  →  0..* Food; Food 0..1 User',{size:13,bold:true,color:C.green,align:'center'});
 text(s,352,365,270,31,'User 1  →  0..* WasteEvent',{size:13,bold:true,color:'#B4683D',align:'center'});
 text(s,657,365,270,31,'User 1  →  0..* ShoppingItem',{size:13,bold:true,color:C.teal,align:'center'});
 text(s,965,365,280,31,'Share has owner + member User roles',{size:13,bold:true,color:'#8B6D17',align:'center'});
 box(s,60,611,1135,43,C.mint2,C.mint2,12);
 text(s,78,616,1095,31,'Quantities use BigDecimal; WasteEvent stores a snapshot of food name, amount, unit, reason and time.',{size:15,bold:true,color:C.green});
 note(s,'This is a clean redraw based on the supplied class diagram and current JPA entities. User owns zero or more Food, WasteEvent and ShoppingItem rows. Food.user is optional at the mapping level; services assign the current user on create and enforce access. WasteEvent and ShoppingItem user references are mandatory. HouseholdShare stores required owner and member references and has a unique pair constraint. Quantity is BigDecimal with precision 10 and scale 3. Sources: supplied class diagram; User.java; Food.java; WasteEvent.java; ShoppingItem.java; HouseholdShare.java; docs/diagrams/diagrams.md.');
}

// 9. Main sequence diagram
{
 const s=baseSlide(9,'Main sequence: use stock, record waste, review history','Example: consume one of three tomatoes; two remain');
 const laneX=[95,335,575,815,1055];
 const laneW=170;
 const laneNames=['User','Dashboard UI','Controllers','Services','Repositories + DB'];
 laneNames.forEach((n,i)=>{
  box(s,laneX[i]-72,150,laneW,48,[C.dark,C.teal,C.green,C.orange,C.yellow][i],[C.dark,C.teal,C.green,C.orange,C.yellow][i],10);
  text(s,laneX[i]-64,155,laneW-16,38,n,{size:14,bold:true,color:i===4?C.dark:C.white,align:'center'});
  line(s,laneX[i],201,laneX[i],648,'#B7C6BD',1.2,'dashed');
 });
 const msgs=[
  [95,335,220,'Open inventory'],
  [335,575,244,'GET /api/foods'],
  [575,815,268,'getAllFoods(currentUser)'],
  [815,1055,292,'Load household-visible food records'],
  [335,1055,316,'200 OK · food list returned',{returning:true,dashed:true}],
  [95,335,350,'Consume 1 tomato'],
  [335,575,374,'POST /api/foods/{id}/consume'],
  [575,815,398,'consumeFood(id, quantity, user)'],
  [815,1055,422,'Check access and quantity; save 3 → 2'],
  [335,95,446,'200 OK · refresh inventory',{returning:true,dashed:true}],
  [95,335,480,'Record 250 mL as waste'],
  [335,575,504,'POST /api/foods/{id}/waste'],
  [575,815,528,'recordWaste(id, quantity, reason, user)'],
  [815,1055,552,'@Transactional: reduce stock + save WasteEvent'],
  [575,335,576,'200 OK · saved WasteEvent',{returning:true,dashed:true}],
  [95,335,600,'Open waste history'],
  [335,575,624,'GET /api/waste'],
  [575,335,648,'200 OK · List<WasteEvent>',{returning:true,dashed:true}],
 ];
 msgs.forEach(m=>hArrow(s,m[0],m[1],m[2],m[3],m[4]||{}));
 note(s,'The supplied final sequence diagram was used as the journey reference, then the API labels were checked against the current code. Correct endpoints: GET /api/foods; POST /api/foods/{id}/consume; POST /api/foods/{id}/waste; GET /api/waste. Controllers: FoodController and FeatureController. Consume validation checks access and amount; FoodService returns void, so a successful request is HTTP 200 by default. WasteService is transactional and returns a WasteEvent; the controller has no explicit status annotation, so successful response is 200, not 201. History returns a List<WasteEvent>, not a DTO with totals. Repository class is WasteEventRepository. Sources: donesmart-refrigerator-final-sequence.drawio.svg; FoodController.java; FeatureController.java; FoodService.java; WasteService.java; WasteEventRepository.java.');
}

// 10. Domain rules
{
 const s=baseSlide(10,'One quantity value needs a unit and an action','The inventory distinguishes consumption from disposal');
 // Before and after equation
 text(s,60,164,520,30,'CONSUMPTION',{size:13,bold:true,color:C.green});
 box(s,60,204,525,155,C.paper,C.border,18);
 text(s,88,222,110,32,'3',{size:36,bold:true,color:C.green,align:'center'});
 text(s,198,225,100,28,'tomatoes',{size:19,bold:true});
 text(s,88,269,100,25,'− 1 used',{size:16,color:C.muted,align:'center'});
 line(s,320,278,380,278,C.green,2);
 shape(s,'chevron',358,267,26,22,C.green,'none',0);
 text(s,400,222,120,32,'2',{size:36,bold:true,color:C.green,align:'center'});
 text(s,400,269,140,25,'remain in stock',{size:16,color:C.muted,align:'center'});
 pill(s,89,314,145,'piece',C.mint,C.green);
 text(s,60,396,520,30,'WASTE',{size:13,bold:true,color:'#B4683D'});
 box(s,60,436,525,154,C.paper,C.border,18);
 text(s,86,451,145,32,'1.000 L',{size:28,bold:true,color:C.teal,align:'center'});
 text(s,228,455,95,28,'− 0.250 L',{size:16,color:C.muted,align:'center'});
 line(s,324,470,376,470,C.orange,2);
 shape(s,'chevron',354,459,26,22,C.orange,'none',0);
 text(s,394,451,145,32,'0.750 L',{size:28,bold:true,color:C.teal,align:'center'});
 text(s,100,505,410,26,'plus a separate waste history event',{size:16,bold:true,color:'#B4683D',align:'center'});
 pill(s,249,546,116,'litre',C.tealBg,C.teal);
 // Rules panel
 box(s,635,164,575,426,C.dark,C.dark,20);
 text(s,670,190,490,34,'RULES THAT PREVENT INVENTORY DRIFT',{size:14,bold:true,color:'#A5D7B5'});
 const rules=[
  ['01','Positive amount','A use or waste quantity must be greater than zero.'],
  ['02','Never below zero','The amount cannot exceed the current stock.'],
  ['03','Keep precision','Up to three decimal places are accepted.'],
  ['04','Remove only at zero','Full consumption/waste removes the active row.'],
  ['05','Preserve evidence','Waste keeps food name, unit, amount, reason and timestamp.'],
 ];
 rules.forEach((r,i)=>{
   const yy=242+i*64;
   text(s,670,yy,42,28,r[0],{size:13,bold:true,color:'#A5D7B5'});
   text(s,716,yy,195,28,r[1],{size:16,bold:true,color:C.white});
   text(s,912,yy,255,46,r[2],{size:14,color:'#D1E2D8',valign:'top'});
 });
 box(s,635,610,575,42,C.yellowBg,C.yellowBg,12);
 text(s,654,615,540,32,'Cooked-food guidance is contextual; follow package labels.',{size:14,bold:true,color:'#7A5E13'});
 note(s,'Food quantities use BigDecimal and accepted units include piece, pack, loaf, kg, g, l, ml, portion, bottle, carton and bag. Both consumption and waste reject non-positive amounts and amounts above stock; precision is capped at three decimals. Consumption reduces the inventory but does not create a waste event. WasteService records the reason and a snapshot, adjusts/deletes active stock, and persists the history event in a transaction. Guidance distinguishes fresh from cooked/leftovers, while product packaging remains authoritative. Sources: FoodService.java; WasteService.java; Food.java; README.md; docs/10-release-3-enhancement-plan.md.');
}

// 11. Prototype
{
 const s=baseSlide(11,'Prototype: an inventory view built for quick decisions','UI concept based on the current web application features');
 // app window
 box(s,58,156,835,480,C.paper,C.border,18);
 shape(s,'rect',58,156,835,48,C.dark,C.dark,0);
 text(s,78,162,215,36,'Smart Refrigerator',{size:17,bold:true,color:C.white});
 text(s,540,162,210,36,'Inventory   Waste   Menus',{size:13,bold:true,color:'#D1E2D8',align:'center'});
 pill(s,802,167,58,'EN',{size:11,fill:C.mint,color:C.green});
 // metrics strip
 [['12','Food records',C.green],['3','Expiring soon',C.orange],['4','Waste events',C.teal]].forEach((m,i)=>{
   const x=80+i*248;
   box(s,x,220,228,65,C.bg,C.border,12);
   text(s,x+12,228,46,40,m[0],{size:27,bold:true,color:m[2],align:'center'});
   text(s,x+65,232,150,30,m[1],{size:14,bold:true,color:C.muted});
 });
 // filters/search
 box(s,80,300,420,38,C.white,C.border,10); text(s,96,302,390,34,'Search food…',{size:14,color:C.muted});
 pill(s,520,305,82,'All',C.mint,C.green); pill(s,611,305,112,'Expiring',C.orangeBg,'#B4683D'); pill(s,732,305,132,'Needs restock',C.gray,C.muted);
 // table header and rows
 shape(s,'rect',80,356,782,34,C.mint2,'none',0);
 [['FOOD',99,200],['QUANTITY',338,130],['EXPIRY',488,140],['STATUS',636,110],['ACTIONS',748,110]].forEach(a=>text(s,a[1],359,a[2],28,a[0],{size:11,bold:true,color:C.muted}));
 const foods=[
  ['Tomatoes','2 pieces','18 Nov','Use soon',C.orange],
  ['Milk','1 L','21 Nov','Fresh',C.green],
  ['Cooked rice','1 portion','20 Nov','Cooked',C.teal],
 ];
 foods.forEach((f,i)=>{
  const yy=395+i*64;
  line(s,82,yy+56,861,yy+56,C.border,1);
  shape(s,'ellipse',94,yy+12,28,28,[C.orange,C.teal,C.yellow][i],'none',0);
  text(s,132,yy+2,190,30,f[0],{size:16,bold:true});
  text(s,337,yy+4,130,26,f[1],{size:15,color:C.ink});
  text(s,487,yy+4,132,26,f[2],{size:14,color:C.muted});
  pill(s,632,yy+4,90,f[3],i===0?C.orangeBg:i===1?C.mint:C.tealBg,f[4]);
  text(s,749,yy+4,96,27,'Use  ·  Waste',{size:12,bold:true,color:C.green,align:'center'});
 });
 // compact right rail
 box(s,920,156,300,480,C.dark,C.dark,18);
 text(s,948,182,245,28,'PLAN WITH WHAT YOU HAVE',{size:12,bold:true,color:'#A5D7B5'});
 text(s,948,226,242,34,'Menu suggestions',{size:21,bold:true,color:C.white});
 box(s,944,273,252,96,'#203D33','#476C59',14);
 text(s,961,283,220,27,'Tomato & egg stir-fry',{size:16,bold:true,color:C.white});
 text(s,961,316,220,38,'Uses tomatoes and eggs\nLocal match · AI optional',{size:13,color:'#D1E2D8',valign:'top'});
 line(s,946,394,1194,394,'#49675A',1);
 text(s,948,411,245,29,'Recent waste',{size:18,bold:true,color:C.white});
 text(s,948,448,240,60,'Milk  ·  250 mL\nReason: spoiled',{size:15,color:'#F2D2BE',valign:'top'});
 text(s,948,525,230,54,'Stock now 750 mL',{size:15,bold:true,color:'#B7DCC1'});
 note(s,'This is an illustrative interface concept, not a captured screenshot. It reflects implemented features: inventory with explicit quantities and units, expiry state, search/filter controls, use and waste actions, menu suggestions, local fallback with optional AI, and waste-event history. Localized interface includes English/Japanese. Waste quantities are not aggregated into a common unit for totals; the prototype therefore uses event counts and item-level quantities. Sources: README.md; index.html; app.js; i18n.js; DashboardController.java; FeatureController.java.');
}

// 12. Scrum delivery
{
 const s=baseSlide(12,'Scrum organizes delivery; clear roles reduce handoffs','A proposed three-sprint sequence based on the current release backlog');
 const steps=[
  ['PRODUCT BACKLOG','Epics → user stories\nAcceptance criteria'],
  ['SPRINT PLANNING','Choose ready stories\nAgree sprint goal'],
  ['DAILY SCRUM','Surface blockers\nAdjust the day plan'],
  ['REVIEW + RETRO','Demo increments\nImprove the next sprint'],
 ];
 steps.forEach((it,i)=>{
  const x=60+i*295;
  box(s,x,165,265,112,i===0?C.mint:C.paper,C.border,16);
  pill(s,x+16,178,130,it[0],i===0?C.mint:C.tealBg,i===0?C.green:C.teal);
  text(s,x+18,219,230,50,it[1],{size:16,bold:true,color:C.ink,valign:'top'});
  if(i<3) hArrow(s,x+267,x+292,222,'',{color:C.green,labelSize:1});
 });
 text(s,60,309,1140,26,'SPRINT THEMES',{size:12,bold:true,color:C.green});
 const sprints=[
  ['SPRINT 1','Data + safety','Household access · units · shopping persistence · profile preferences'],
  ['SPRINT 2','Dashboard workflows','Expiry reminders · filters · menu controls · waste insights'],
  ['SPRINT 3','Release readiness','English/Japanese review · integration · two-account checks · evidence'],
 ];
 sprints.forEach((a,i)=>{
  const x=60+i*390;
  box(s,x,346,360,125,C.paper,C.border,16);
  text(s,x+18,360,130,22,a[0],{size:12,bold:true,color:[C.green,C.teal,C.orange][i]});
  text(s,x+18,387,320,30,a[1],{size:20,bold:true});
  text(s,x+18,420,320,42,a[2],{size:14,color:C.muted,valign:'top'});
 });
 box(s,60,505,1140,141,C.dark,C.dark,18);
 text(s,84,522,250,28,'GROUP 10 RESPONSIBILITIES',{size:13,bold:true,color:'#A5D7B5'});
 line(s,630,520,630,626,'#46675A',1.5);
 text(s,84,560,480,30,'Sabind Daryal  ·  coding owner',{size:21,bold:true,color:C.white});
 text(s,84,596,490,34,'Java backend, data layer, browser UI, localization and integration fixes.',{size:15,color:'#D1E2D8'});
 text(s,660,560,500,30,'Harsha  ·  ScrumDesk and assessment support',{size:20,bold:true,color:C.white});
 text(s,660,596,500,34,'Backlog tracking, acceptance review, documentation and verification evidence; no application coding assigned.',{size:14,color:'#D1E2D8'});
 note(s,'Scrum is an iterative product-delivery framework. The three sprint themes shown are a planning sequence from docs/10, not verified historical sprint dates or board evidence. Workflow recommended in the ScrumDesk guide: Product Backlog → Ready → In Progress → Code Review → Verification → Done. Sabind owns all application coding; Harsha handles ScrumDesk tracking, backlog, acceptance review, documentation review and collecting verification evidence. The recorded contribution plan says Harsha does not code. Sources: docs/10-release-3-enhancement-plan.md; output/pdf/ScrumDesk-Implementation-Playbook.pdf; output/docs/Smart-Refrigerator-ScrumDesk-Step-by-Step-Guide.docx.');
}

// 13. COCOMO
{
 const s=baseSlide(13,'COCOMO estimates effort; Scrum plans the work','Basic COCOMO 81 · organic mode · using the lecture coefficients');
 box(s,60,160,510,458,C.dark,C.dark,20);
 text(s,94,190,430,28,'SIZE BASIS',{size:13,bold:true,color:'#A5D7B5'});
 text(s,94,236,420,70,'1.749',{size:58,bold:true,color:C.white});
 text(s,94,305,420,32,'KLOC  ·  1,749 counted source lines',{size:19,bold:true,color:'#D1E2D8'});
 text(s,94,337,420,21,'39 files · nonblank, non-comment production source LOC',{size:13,color:'#AFC5B8'});
 line(s,94,363,515,363,'#47675A',1.5);
 text(s,94,389,420,34,'Basic COCOMO organic coefficients',{size:17,bold:true,color:C.white});
 text(s,94,430,420,72,'a = 2.4     b = 1.05\nc = 2.5     d = 0.38',{size:21,color:'#D1E2D8',valign:'top'});
 text(s,94,526,420,64,'Small, familiar web application\nwith relatively flexible requirements',{size:15,color:'#AFC5B8',valign:'top'});
 box(s,605,160,615,458,C.paper,C.border,20);
 text(s,641,192,530,28,'LECTURE MODEL CALCULATION',{size:13,bold:true,color:C.green});
 text(s,641,245,520,32,'Effort  E = a × (KLOC)^b',{size:21,bold:true,color:C.ink});
 text(s,641,291,530,46,'E = 2.4 × (1.749)^1.05',{size:22,color:C.muted});
 box(s,640,350,532,76,C.mint,C.mint,14);
 text(s,660,360,492,53,'≈ 4.32 person-months',{size:27,bold:true,color:C.green});
 text(s,641,448,520,32,'Duration  D = c × E^d',{size:21,bold:true,color:C.ink});
 text(s,641,490,530,38,'D = 2.5 × (4.32)^0.38 ≈ 4.36 months',{size:19,color:C.muted});
 pill(s,641,548,238,'Nominal team size ≈ 1 person',C.tealBg,C.teal);
 text(s,894,544,260,48,'Whole codebase estimate; inherited code included.',{size:14,bold:true,color:'#7A5E13'});
 note(s,'This uses the lecture’s Basic COCOMO 81 coefficients for Organic projects (lecture slides 23–25). A quick source count found 1,749 nonblank/non-comment production lines across 39 Java, HTML, CSS and JavaScript files in src/main. KLOC=1.749. Effort E=2.4×(1.749)^1.05=4.3166≈4.32 person-months. Duration D=2.5×E^0.38=4.3581≈4.36 months. Nominal staffing E/D≈0.99 people. This is a model estimate for the full current deliverable; source includes inherited code from the existing project, so it is not the team’s observed effort or a clean estimate for only the enhancements. Count rules affect KLOC. No wage rate was supplied, so no cost estimate is stated. COCOMO is not Scrum: it estimates effort/schedule, while Scrum organizes iterative planning and delivery. Sources: Lecture 6 COCOMO for CN7021_TeachingF123_2024.pptx slides 4, 23–25; source files under src/main.');
}

// 14. Verification status
{
 const s=baseSlide(14,'Implementation is ahead of verification evidence','Separate what is recorded from what still needs a real result');
 box(s,60,163,340,438,C.mint2,C.border,18);
 pill(s,84,184,122,'RECORDED',C.mint,C.green);
 text(s,84,232,290,52,'Java 21 compile',{size:25,bold:true,color:C.dark});
 text(s,84,293,280,82,'The release activity record reports a successful compile after the Release 3 changes.',{size:17,color:C.muted,valign:'top'});
 line(s,84,397,370,397,C.border,1);
 text(s,84,420,280,26,'FEATURE AREAS IN CODE',{size:12,bold:true,color:C.green});
 text(s,84,460,280,120,'Accounts · inventory\nMeasured quantity · waste\nLocalization · recipes\nSharing · shopping · reminders',{size:16,color:C.ink,valign:'top'});
 box(s,427,163,365,438,C.paper,C.border,18);
 pill(s,450,184,132,'VERIFY NEXT',C.orangeBg,'#B4683D');
 text(s,450,232,315,42,'Functional journeys',{size:23,bold:true});
 text(s,450,282,315,202,'Registration + reset code\nConsume partial quantity\nWaste transaction + rollback\nEnglish / Japanese views\nAI local fallback and provider\nSearch, reminders and shopping',{size:16,color:C.ink,valign:'top'});
 text(s,450,526,310,49,'Record actual results; do not mark unrun checks as passed.',{size:14,bold:true,color:'#B4683D',valign:'top'});
 box(s,820,163,400,438,C.paper,C.border,18);
 pill(s,844,184,132,'VERIFY NEXT',C.tealBg,C.teal);
 text(s,844,232,350,42,'Security + deployment',{size:23,bold:true});
 text(s,844,282,340,207,'Two-account ownership checks\nHousehold share and revoke\nH2 / MySQL / PostgreSQL profiles\nBrowser end-to-end behaviour\nSMTP reset flow with real config\nResponsive and accessibility review',{size:16,color:C.ink,valign:'top'});
 text(s,844,526,340,49,'AI allergy matching is best-effort; verify ingredients.',{size:14,bold:true,color:C.teal,valign:'top'});
 note(s,'The Release 3 activity record reports Java 21 compilation success. It explicitly leaves browser interaction, two-account authorization, database-provider migration and end-to-end checks pending unless separately evidenced. Therefore this slide says “recorded” rather than claiming tests were run. The application currently includes functionality but substantial verification remains. Waste insight quantities are summed as raw numbers without unit conversion; local/AI allergy filtering is best-effort; optional AI sends inventory/preferences to the configured provider. Sources: docs/10-release-3-enhancement-plan.md; README.md; docs/07-testing-and-results.md is empty; current source tree.');
}

// 15. Close / roadmap
{
 const s=pres.slides.add(); s.background.fill=C.dark;
 shape(s,'rect',0,0,14,H,C.green2,'none',0);
 text(s,70,58,500,24,'SMART REFRIGERATOR MANAGER  /  GROUP 10',{size:13,bold:true,color:'#A5D7B5'});
 text(s,70,117,900,66,'The core idea is simple',{size:43,bold:true,color:C.white});
 text(s,72,196,860,44,'Track what is there. Use the right amount. Learn from what is wasted.',{size:24,color:'#D1E2D8'});
 const takeaways=[
  ['01','Accurate stock','Explicit units and partial-use updates keep quantities useful.'],
  ['02','Visible waste','Discarded food becomes an event that can be reviewed.'],
  ['03','A path to improve','Test authorization, localization and real user journeys next.'],
 ];
 takeaways.forEach((t,i)=>{
   const x=72+i*380;
   box(s,x,316,340,180,'#1A382E','#416354',18);
   text(s,x+22,336,52,30,t[0],{size:15,bold:true,color:'#A5D7B5'});
   text(s,x+22,375,295,32,t[1],{size:21,bold:true,color:C.white});
   text(s,x+22,419,295,56,t[2],{size:15,color:'#D1E2D8',valign:'top'});
 });
 line(s,72,554,1190,554,'#47675A',1.5);
 text(s,72,582,560,38,'Next release: Flutter QR food entry',{size:19,bold:true,color:C.white});
 text(s,72,625,520,25,'Sabind Daryal  ·  Harsha  ·  Group 10',{size:14,color:'#AFC5B8'});
 text(s,1060,590,120,40,'Thank you',{size:19,bold:true,color:'#A5D7B5',align:'right'});
 note(s,'Close with the three project outcomes: measured stock, a retained waste history and a clear improvement path. The Flutter QR scanning client remains a future release. The current evidence task is to complete and record functional, security, integration and browser verification. Sources: README.md; docs/10-release-3-enhancement-plan.md.');
}

async function writeBlob(file, blob) {
  await fs.writeFile(file,new Uint8Array(await blob.arrayBuffer()));
}
await fs.mkdir(BUILD,{recursive:true});
await fs.mkdir(path.dirname(OUT),{recursive:true});
// Slide previews for visual review.
const previewDir=path.join(BUILD,'previews'); await fs.mkdir(previewDir,{recursive:true});
for (let i=0;i<pres.slides.items.length;i++) {
  const blob=await pres.export({slide:pres.slides.items[i],format:'png',scale:1});
  await writeBlob(path.join(previewDir,`slide-${String(i+1).padStart(2,'0')}.png`),blob);
}
const pptx=await PresentationFile.exportPptx(pres);
await pptx.save(OUT);
console.log(JSON.stringify({output:OUT,slides:pres.slides.items.length,previews:previewDir},null,2));
