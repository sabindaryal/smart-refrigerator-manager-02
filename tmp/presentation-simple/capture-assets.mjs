import fs from 'node:fs/promises';
import { chromium } from 'playwright';
import sharp from 'sharp';
const b=await chromium.launch({headless:true, executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', args:['--no-sandbox']});
const p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
await p.goto('file:///Users/sabindaryal/Downloads/donesmart-refrigerator-final-sequence.drawio.svg',{waitUntil:'load'});
await p.screenshot({path:'tmp/presentation-simple/sequence-full.png'});
await p.goto('http://localhost:8080/login',{waitUntil:'networkidle'});
await p.locator('#username').fill('demo'); await p.locator('#password').fill('Demo12345!');
await p.locator('form button[type=submit]').click(); await p.waitForTimeout(1000);
try { await p.locator('#languageSelect').selectOption('en'); await p.waitForTimeout(700); } catch(e) { console.log('language selection:',e.message); }
await p.screenshot({path:'tmp/presentation-simple/prototype-dashboard-viewport.png'});
console.log('Dashboard URL:',p.url());
await b.close();
const meta=await sharp('tmp/presentation-simple/sequence-full.png').metadata();
console.log('Sequence image size:',meta.width,meta.height);
const slice=Math.floor(meta.height/3);
for(let i=0;i<3;i++) await sharp('tmp/presentation-simple/sequence-full.png').extract({left:0,top:i*slice,width:meta.width,height:i===2?meta.height-i*slice:slice}).png().toFile(`tmp/presentation-simple/sequence-part-${i+1}.png`);
