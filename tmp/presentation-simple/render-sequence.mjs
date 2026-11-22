import sharp from 'sharp';
import { chromium } from 'playwright';
const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--no-sandbox']});
const p=await b.newPage({viewport:{width:1852,height:3013}, deviceScaleFactor:1});
await p.goto('file:///Users/sabindaryal/Downloads/donesmart-refrigerator-final-sequence.drawio.svg',{waitUntil:'load'});
await p.waitForTimeout(500); await p.screenshot({path:'tmp/presentation-simple/sequence-full.png'}); await b.close();
const m=await sharp('tmp/presentation-simple/sequence-full.png').metadata(); console.log(m.width,m.height);
const h=Math.floor(m.height/3); for(let i=0;i<3;i++) await sharp('tmp/presentation-simple/sequence-full.png').extract({left:0,top:i*h,width:m.width,height:i===2?m.height-i*h:h}).png().toFile(`tmp/presentation-simple/sequence-part-${i+1}.png`);
