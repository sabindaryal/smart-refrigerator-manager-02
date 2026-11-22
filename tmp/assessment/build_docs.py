from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_BREAK
from docx.enum.section import WD_ORIENT

ROOT=Path.cwd(); FIG=ROOT/'tmp/assessment/figures'; OUT=ROOT/'output/docs'; TEMPLATE=Path('/Users/sabindaryal/Desktop/UEL/advance software eng/assessment/project_req/CN7021-ASWE-Project-Template-2024-25 (1).docx')
OUT.mkdir(parents=True,exist_ok=True); FIG.mkdir(parents=True,exist_ok=True)
FONT='/System/Library/Fonts/Supplemental/Arial.ttf'; BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'; GREEN='#287958'; INK='#19251f'; MUTED='#65736a'; PALE='#edf5ef'; BLUE='#eaf1f8'; CREAM='#fff8e9'

def fnt(size,bold=False): return ImageFont.truetype(BOLD if bold else FONT,size)
def draw_arrow(d,a,b,color=GREEN,width=4):
    d.line((a,b),fill=color,width=width)
    import math
    angle=math.atan2(b[1]-a[1],b[0]-a[0]); L=17
    pts=[b,(b[0]-L*math.cos(angle-.45),b[1]-L*math.sin(angle-.45)),(b[0]-L*math.cos(angle+.45),b[1]-L*math.sin(angle+.45))]
    d.polygon(pts,fill=color)
def box(d,xy,title,body='',fill=PALE,stroke=GREEN,fs=27):
    d.rounded_rectangle(xy,radius=22,fill=fill,outline=stroke,width=3)
    x1,y1,x2,y2=xy; lines=title.split('\n')+([body] if body else [])
    total=sum(36 if j==0 else 29 for j,_ in enumerate(lines))+12*(len(lines)-1); y=(y1+y2-total)//2
    for j,line in enumerate(lines):
        ff=fnt(30 if j==0 else fs,j==0); bb=d.textbbox((0,0),line,font=ff); d.text(((x1+x2-(bb[2]-bb[0]))/2,y),line,font=ff,fill=INK if j==0 else MUTED); y += 38 if j==0 else 31

def make_flow(name,title,nodes,edges,canvas=(1800,900)):
    im=Image.new('RGB',canvas,'white'); d=ImageDraw.Draw(im); d.text((55,35),title,font=fnt(42,True),fill=GREEN)
    for edge in edges:
        a,b,label=edge; x1,y1,x2,y2=nodes[a]['xy']; u1,v1,u2,v2=nodes[b]['xy']; start=((x1+x2)//2,(y1+y2)//2); end=((u1+u2)//2,(v1+v2)//2)
        if abs(end[0]-start[0])>abs(end[1]-start[1]): start=(x2 if end[0]>start[0] else x1,start[1]); end=(u1 if end[0]>start[0] else u2,end[1])
        else: start=(start[0],y2 if end[1]>start[1] else y1); end=(end[0],v1 if end[1]>start[1] else v2)
        draw_arrow(d,start,end)
        if label:
            mx=(start[0]+end[0])//2; my=(start[1]+end[1])//2-24; d.text((mx-50,my),label,font=fnt(22),fill=MUTED)
    for key,val in nodes.items(): box(d,val['xy'],val['title'],val.get('body',''),val.get('fill',PALE),val.get('stroke',GREEN),val.get('fs',25))
    im.save(FIG/name)

# Architecture diagram
nodes={
 'browser':{'xy':(70,220,390,430),'title':'Browser','body':'HTML / CSS / JS'},
 'security':{'xy':(510,220,820,430),'title':'Security','body':'Session filter chain'},
 'controllers':{'xy':(930,160,1280,490),'title':'Controllers','body':'HTTP + principal'},
 'services':{'xy':(1400,125,1740,540),'title':'Services','body':'Rules / access / TX'},
 'repositories':{'xy':(1410,620,1730,800),'title':'Repositories','body':'Spring Data JPA'},
 'database':{'xy':(930,620,1280,800),'title':'Database','body':'H2 / MySQL / PostgreSQL'},
}
edges=[('browser','security','JSON'),('security','controllers','authenticated'),('controllers','services','DTO'),('services','repositories','queries'),('repositories','database','JPA')]
make_flow('architecture.png','Layered application architecture',nodes,edges,(1820,900))

# Context diagram
nodes={
 'user':{'xy':(70,320,390,520),'title':'Household user','body':'Owner or direct member','fill':BLUE,'stroke':'#678cb0'},
 'app':{'xy':(700,280,1120,560),'title':'Smart Refrigerator','body':'Web application / REST API'},
 'db':{'xy':(1430,130,1750,330),'title':'Relational DB','body':'Account and food records'},
 'mail':{'xy':(1430,390,1750,580),'title':'SMTP service','body':'Optional reset code delivery'},
 'ai':{'xy':(1430,660,1750,830),'title':'AI provider','body':'Optional, configured only'},
}
edges=[('user','app','browser requests'),('app','db','authenticated data'),('app','mail','reset email'),('app','ai','inventory prompt')]
make_flow('context.png','System context and external interfaces',nodes,edges,(1820,920))

# Use case diagram custom
im=Image.new('RGB',(1800,1180),'white'); d=ImageDraw.Draw(im); d.text((50,35),'Primary actors and user goals',font=fnt(42,True),fill=GREEN)
# system boundary
d.rounded_rectangle((400,130,1690,1100),radius=25,outline=GREEN,width=4,fill='#fbfdfb'); d.text((440,150),'Smart Refrigerator Manager',font=fnt(28,True),fill=GREEN)
# actor
d.ellipse((120,330,190,400),outline=INK,width=5); d.line((155,400,155,560),fill=INK,width=5); d.line((85,455,225,455),fill=INK,width=5); d.line((155,560,95,650),fill=INK,width=5);d.line((155,560,220,650),fill=INK,width=5); d.text((75,680),'User',font=fnt(27,True),fill=INK)
usecases=[('Manage account',520,260),('Manage inventory',980,260),('Use measured amount',520,450),('Record waste and view insights',980,450),('Manage shopping list',520,650),('View expiry reminders',980,650),('Get menu suggestions',520,850),('Share or revoke fridge access',980,850),('Change language and preferences',520,1030)]
for label,x,y in usecases:
 d.ellipse((x,y,x+500,y+96),fill=PALE,outline=GREEN,width=3); bb=d.textbbox((0,0),label,font=fnt(24)); d.text((x+250-(bb[2]-bb[0])/2,y+33),label,font=fnt(24),fill=INK); d.line((225,490,x,y+48),fill='#6f8978',width=2)
im.save(FIG/'use-cases.png')

# ER diagram
im=Image.new('RGB',(1800,1180),'white'); d=ImageDraw.Draw(im); d.text((50,35),'Core relational model',font=fnt(42,True),fill=GREEN)
def entity(x,y,w,h,title,fields):
 d.rounded_rectangle((x,y,x+w,y+h),radius=14,fill='white',outline=GREEN,width=3); d.rectangle((x,y,x+w,y+54),fill=PALE,outline=GREEN,width=3); d.text((x+15,y+10),title,font=fnt(26,True),fill=INK)
 for i,field in enumerate(fields): d.text((x+15,y+66+i*34),field,font=fnt(21),fill=INK)
entity(80,190,440,330,'User',['PK id','username, email, password hash','language and recipe preferences'])
entity(680,135,440,360,'Food',['PK id, FK user_id','name, category, expiryDate','quantity DECIMAL(10,3), unit','storageType, needsRestock'])
entity(1280,130,440,330,'WasteEvent',['PK id, FK user_id','food name/category snapshot','quantity, unit, reason','recordedAt'])
entity(680,650,440,310,'ShoppingItem',['PK id, FK user_id','name, quantity, unit','purchased'])
entity(1280,650,440,300,'HouseholdShare',['PK id','FK owner_id, FK member_id','unique(owner_id, member_id)'])
for a,b in [((520,320),(680,320)),((520,350),(1280,320)),((520,420),(680,760)),((520,460),(1280,760))]: draw_arrow(d,a,b)
for pos,label in [((550,286),'1 : many'),((1050,286),'1 : many'),((550,735),'1 : many'),((1080,740),'owner/member')]: d.text(pos,label,font=fnt(18),fill=MUTED)
im.save(FIG/'data-model.png')

# Sequence diagram
im=Image.new('RGB',(1800,1050),'white'); d=ImageDraw.Draw(im); d.text((55,30),'Sequence: consuming part of a food item',font=fnt(40,True),fill=GREEN)
actors=[('Browser',80),('Security filter',440),('FoodController',800),('FoodService',1160),('FoodRepository',1500)]
for label,x in actors:
 d.rounded_rectangle((x,130,x+210,215),radius=15,fill=PALE,outline=GREEN,width=3); bb=d.textbbox((0,0),label,font=fnt(22,True)); d.text((x+105-(bb[2]-bb[0])/2,158),label,font=fnt(22,True),fill=INK); d.line((x+105,215,x+105,960),fill='#b4c4b8',width=2)
msgs=[(270,185,545,'POST /foods/id/consume'),(545,185,905,'authenticated principal'),(905,185,1265,'consumeFood(id, amount)'),(1265,185,1605,'load food + owner'),(1265,1605,1265,'validate amount, subtract, save'),(905,1605,905,'200 or 400/403'),(545,905,545,'response'),(270,905,270,'reload inventory + toast')]
# connectors use X positions represented as actor centers
centers=[x+105 for _,x in actors]
msgs=[(290,0,1,'POST /consume'),(395,1,2,'principal'),(500,2,3,'consume(id, amount)'),(610,3,4,'findById'),(725,4,3,'Food'),(820,3,4,'save remainder'),(915,3,2,'result'),(995,2,0,'reload + toast')]
for y,a,b,label in msgs:
 if a==b:
  d.line((centers[a],y,centers[a]+60,y),fill=GREEN,width=3); d.line((centers[a]+60,y,centers[a]+60,y+45),fill=GREEN,width=3); d.line((centers[a]+60,y+45,centers[a],y+45),fill=GREEN,width=3)
 else:
  draw_arrow(d,(centers[a],y),(centers[b],y),width=3); d.text(((centers[a]+centers[b])//2-95,y-30),label,font=fnt(18),fill=INK)
im.save(FIG/'consume-sequence.png')

# Helper functions for DOCX formatting

def shade(cell,fill):
 tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill.replace('#','')); tcPr.append(shd)
def repeat_header(row):
 trPr=row._tr.get_or_add_trPr(); rep=OxmlElement('w:tblHeader'); rep.set(qn('w:val'),'true'); trPr.append(rep)
def format_table(t):
 t.alignment=WD_TABLE_ALIGNMENT.CENTER
 try: t.style='Table Grid'
 except KeyError: pass
 tblPr=t._tbl.tblPr; borders=OxmlElement('w:tblBorders')
 for edge in ('top','left','bottom','right','insideH','insideV'):
  el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'DCE5DD');borders.append(el)
 tblPr.append(borders)
 for i,row in enumerate(t.rows):
  row._tr.get_or_add_trPr()
  if i==0: repeat_header(row)
  for c in row.cells:
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(3)
    for r in p.runs:r.font.name='Arial';r.font.size=Pt(8.5)
   if i==0:
    shade(c,PALE)
    for p in c.paragraphs:
     for r in p.runs:r.bold=True;r.font.color.rgb=RGBColor(40,121,88)

def add_page_field(par):
 r=par.add_run(); fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); r._r.addnext(fld)

def add_docx_style(doc):
 sec=doc.sections[0]; sec.top_margin=Inches(.7);sec.bottom_margin=Inches(.7);sec.left_margin=Inches(.8);sec.right_margin=Inches(.8)
 normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(10);normal.font.color.rgb=RGBColor(25,37,31);normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.12
 for sty,size,color in [('Title',28,INK),('Heading 1',18,GREEN),('Heading 2',13,INK),('Heading 3',11,GREEN)]:
  s=doc.styles[sty];s.font.name='Arial';s.font.size=Pt(size);s.font.bold=True;s.font.color.rgb=RGBColor.from_string(color.replace('#',''))
  s.paragraph_format.keep_with_next=True;s.paragraph_format.space_before=Pt(12 if sty!='Title' else 0);s.paragraph_format.space_after=Pt(6)
 if 'Code Block' not in [x.name for x in doc.styles]:
  s=doc.styles.add_style('Code Block',WD_STYLE_TYPE.PARAGRAPH);s.font.name='Courier New';s.font.size=Pt(8);s.paragraph_format.left_indent=Inches(.18);s.paragraph_format.right_indent=Inches(.18);s.paragraph_format.space_after=Pt(2)
 footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT;footer.add_run('Smart Refrigerator Manager  |  ');add_page_field(footer)

def add_bullet(doc,text):doc.add_paragraph(text,style='List Bullet')
def add_num(doc,text):doc.add_paragraph(text,style='List Number')
def add_table(doc,headers,rows,widths=None):
 t=doc.add_table(rows=1,cols=len(headers));
 for i,h in enumerate(headers):t.rows[0].cells[i].text=str(h)
 for row in rows:
  cells=t.add_row().cells
  for i,val in enumerate(row):cells[i].text=str(val)
 if widths:
  for row in t.rows:
   for i,w in enumerate(widths):row.cells[i].width=Inches(w)
 format_table(t);doc.add_paragraph().paragraph_format.space_after=Pt(1)
 return t

def add_figure(doc,name,caption,width=6.25):
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
 inline=p.add_run().add_picture(str(FIG/name),width=Inches(width));inline._inline.docPr.set('descr',caption)
 cap=doc.add_paragraph(caption,style='Caption');cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
 for r in cap.runs:r.font.name='Arial';r.font.size=Pt(8);r.font.italic=True;r.font.color.rgb=RGBColor(100,115,106)

def add_code(doc, lines, caption):
 p=doc.add_paragraph(caption);p.paragraph_format.keep_with_next=True
 t=doc.add_table(rows=1,cols=1);cell=t.cell(0,0);shade(cell,'F3F6F3');cell.text=''
 for i,line in enumerate(lines):
  p=cell.paragraphs[0] if i==0 else cell.add_paragraph()
  p.style='Code Block';p.add_run(line)
 doc.add_paragraph()

# Create development guide DOCX
manual=Document();add_docx_style(manual)
p=manual.add_paragraph('Smart Refrigerator Manager System Development Guide',style='Title')
manual.add_paragraph('Code structure feature behavior and operations',style='Subtitle')
manual.add_paragraph('Release 3 enhancement set | Documentation date: 10 November 2026')
manual.add_paragraph('This guide maps each capability to the code that implements it and explains how requests move through the browser, API, services, repositories, and database. It also documents operational settings and known security and verification limits.')
manual.add_heading('1 Product capabilities',level=1)
add_table(manual,['Feature','Behavior','Main code'],[
('Accounts and reset','Register and sign in; BCrypt password storage; one-use six-digit password reset code, ten-minute expiry; SMTP when configured, local logging fallback.','UserController, UserService, SecurityConfig, OtpEmailService implementations'),
('Inventory and units','Track expiry, category, decimal amount (up to 3 fractional places), unit, storage state and restock flag.','Food, FoodController, FoodService, FoodRepository'),
('Partial consumption','Consume a measured amount; remaining amount persists, exact zero removes the active row.','POST /api/foods/{id}/consume; FoodService.consumeFood'),
('Waste tracking and insights','Atomically append waste event and reduce active stock; summarize total events and group by category/reason.','WasteService, WasteEvent, DashboardController'),
('Storage guidance','Fresh/packaged versus cooked/leftovers tips; distinct advice for cooked rice; links to food-safety guidance.','index.html, app.js storageGuidance/storageCardMarkup, i18n.js'),
('Shopping list','Household-visible item name, measured quantity/unit, purchased state, delete, add restock-marked items.','ShoppingItem, ShoppingController, ShoppingListService'),
('Expiry reminders','Dashboard list based on each user’s configured 0–30 day window. In-app only.','DashboardController, User.expiryReminderDays'),
('Household sharing','Owner grants or revokes direct access for an existing account email. Immediate access, not pending invitation.','HouseholdShare, HouseholdService, HouseholdController'),
('Menu suggestions','Local recipe matcher; optional chat-completions provider; saved diet, allergy list, servings, time limit.','MenuSuggestionService, FeatureController'),
('Inventory discovery','Name/category search, category/status/restock filters and expiry/name/quantity sort.','app.js filterFoods, index.html controls'),
('Localization','English/Japanese browser dictionary and persisted profile language; server message bundles also include Nepali resources.','static/js/i18n.js, User.preferredLanguage, messages*.properties'),
('QR/mobile client','Not included in this release; Flutter scanning remains future scope.','No Flutter module in this web release')])
manual.add_heading('2 Architecture and request path',level=1)
manual.add_paragraph('The dashboard is server-rendered by Thymeleaf and then enhanced by browser JavaScript. Each user action calls JSON routes through the api() helper. Spring Security authenticates the session before controllers run. Controllers resolve the current principal and delegate rules to focused services. Services validate input and access; repositories query JPA entities. This separates transport, business policy, and persistence concerns.')
add_figure(manual,'architecture.png','Figure 1. Request flow through the application layers.')
add_figure(manual,'context.png','Figure 2. Context and optional external integrations.')
manual.add_heading('2.1 Code responsibility map',level=2)
add_table(manual,['Layer','Primary responsibilities','Files'],[
('Views','Forms, stable element IDs, dialog slots and layout.','templates/index.html, login.html, signup.html, forgot-password.html'),
('Browser','Events, API calls, escaping, translation, list rendering and feedback.','static/js/app.js, static/js/i18n.js, static/css/style.css'),
('Controllers','HTTP mapping, principal extraction, validation/error-to-status mapping.','FoodController, FeatureController, DashboardController, ShoppingController, HouseholdController, UserController'),
('Services','Business rules, transaction boundaries, ownership and household access.','FoodService, WasteService, HouseholdService, ShoppingListService, MenuSuggestionService, UserService'),
('Persistence','JPA model and scoped queries.','model/*, repository/*')])
manual.add_heading('3 Domain model',level=1)
manual.add_paragraph('User stores credentials, profile, recipe/reminder preferences and reset-code state. Food belongs to one user and stores BigDecimal quantity at precision 10/scale 3. WasteEvent preserves a snapshot of the discarded food name/category/unit, reason and time. ShoppingItem is a measured, purchased/unpurchased list record. HouseholdShare contains unique owner/member pairs. The application has no separate Household entity; access follows direct share edges.')
add_figure(manual,'data-model.png','Figure 3. Core entities and ownership relationships.')
manual.add_paragraph('A share is bidirectional for the directly linked pair: each account’s accessible ID list includes its own account and the other account. An owner can inspect the member accounts the owner directly shared with. This is not a transitive multi-member household graph. The service layer, not a client-provided user ID, decides access.')
manual.add_heading('4 API reference',level=1)
add_table(manual,['Method and path','Purpose','Validation/access'],[
('GET /api/foods','List accessible inventory.','Signed-in user; household-scoped query.'),('POST /api/foods','Create food.','Positive amount; supported unit and storage state.'),('PATCH /api/foods/{id}','Update amount/unit/date/state/restock.','Shared access and validation.'),('DELETE /api/foods/{id}','Delete stock row.','Shared access.'),('POST /api/foods/{id}/consume','Use stock amount.','0 < amount <= stock; max 3 decimals.'),('GET /api/waste','Waste history.','Accessible user IDs.'),('POST /api/foods/{id}/waste','Create waste record and reduce stock.','Single transaction and amount bounds.'),('GET /api/waste/insights','Aggregate events by category/reason.','Household-visible history.'),('GET /api/menu-suggestions','Local or configured AI meals.','Positive inventory and current-user preferences.'),('GET /api/expiry-alerts','Dashboard expiry window.','User preference plus accessible stock.'),('GET/POST /api/shopping-list','List/add items.','Positive quantity <= 3 decimal places.'),('PATCH/DELETE /api/shopping-list/{id}','Purchase state or delete.','Household access.'),('GET/POST/DELETE /api/household/members','Manage direct account sharing.','Registered email; owner must revoke.'),('GET/PATCH /api/profile','Profile and language.','Language en/ja; display name 1–60.'),('PATCH /api/profile/preferences','Reminder and recipe settings.','Reminder 0–30; servings 1–20; minutes 5–240.')])
manual.add_heading('5 Important feature flows',level=1)
manual.add_heading('5.1 Use part of a food item',level=2)
for x in ['The card action opens a custom dialog and asks for amount and unit.','The browser validates positive finite amount and current stock bound.','FoodController receives POST /api/foods/{id}/consume and resolves the authenticated principal.','FoodService checks household access, validates precision and subtracts from stock.','If the remainder is zero the record is deleted; otherwise it is saved. The UI reloads the list and shows a localized toast.']:add_num(manual,x)
add_figure(manual,'consume-sequence.png','Figure 4. Measured consumption request sequence.')
add_code(manual,['BigDecimal remaining = food.getQuantity().subtract(amount);','if (remaining.compareTo(BigDecimal.ZERO) == 0) {','    foodRepository.delete(food);','} else {','    food.setQuantity(remaining);','    foodRepository.save(food);','}'],'Code excerpt 1. Partial-consumption state transition from FoodService.')
manual.add_heading('5.2 Record food waste',level=2)
manual.add_paragraph('WasteService.recordWaste is transactional. It loads the food, checks household access, validates the requested amount, copies identifying food details into WasteEvent, subtracts the amount, saves the remaining Food or deletes it if fully wasted, and saves the event. The browser refreshes inventory, waste history and insight totals after a successful response.')
manual.add_heading('5.3 Share a fridge',level=2)
manual.add_paragraph('HouseholdController accepts an account email. HouseholdService looks up an existing account and creates a unique owner/member relationship. Inventory, waste, menus and shopping data are queried through HouseholdService.accessibleUserIds; update/delete services also call canAccess. Revocation removes the relation. A future pending invitation would require email delivery, acceptance state, expiry and audit logging.')
manual.add_heading('5.4 Menu suggestion',level=2)
manual.add_paragraph('MenuSuggestionService loads positive household stock. Without AI_API_KEY, it scores six local recipes using exact/substring matches and Japanese aliases, then applies time and basic dietary/allergy filters. With an API key, it submits inventory names, quantity, category, expiry, language and recipe preferences to the configured chat-completions endpoint. Provider errors fall back to local matching. External prompts require a privacy notice and provider review; food allergy safety is not guaranteed.')
manual.add_heading('6 Security and privacy',level=1)
manual.add_paragraph('SecurityConfig makes login, signup, reset pages and static assets public and requires authentication elsewhere. BCryptPasswordEncoder hashes passwords and reset codes. Reset hashes expire after ten minutes and are cleared after use. Local OTP logs are development-only. Food, waste, shopping and share access checks sit in services; Food and ShoppingItem omit User from JSON.')
manual.add_paragraph('Important production review: SecurityConfig currently ignores CSRF checks for every /api/** path even though app.js attaches a CSRF header. Because authentication uses a browser session, review this configuration before production. Also require HTTPS, external secrets, OTP/login rate limits, audit events for share changes, privacy review of external AI prompts and database migration tooling rather than schema auto-update.')
manual.add_heading('7 Localization and user interface',level=1)
manual.add_paragraph('i18n.js defines English and Japanese dictionaries. applyLanguage updates elements marked data-i18n, data-i18n-placeholder and data-i18n-aria. Dynamic text uses text(key); user/server strings must pass through escapeHtml. Category values remain Japanese in storage and categoryName translates their display. Future languages should use stable language-neutral category codes instead of localized persistence values.')
manual.add_heading('8 Run and configure',level=1)
manual.add_paragraph('Java 21 is required. Default local profile uses in-memory H2, reset on application exit. Run sh mvnw spring-boot:run and open http://localhost:8080. The demo account is demo / Demo12345! and local data seeds 20 foods when the demo user is absent. Optional MySQL requires DB_URL, DB_USERNAME and DB_PASSWORD with the mysql profile. Production properties expect DB_HOST, DB_NAME, DB_USER and DB_PASSWORD for PostgreSQL. SMTP uses spring.mail.*. Optional AI uses AI_API_KEY, AI_API_URL and AI_MODEL. Never commit secret values.')
manual.add_heading('9 Verification and known limits',level=1)
manual.add_paragraph('The repository contains one contextLoads JUnit test. No automated tests were run for this documentation task. Recorded checks for the prior implementation include Java 21 compilation, JavaScript syntax checks, git diff --check, application startup on port 8081 because 8080 was occupied, and HTTP 200 from /login. Cross-account behavior, feature-level API paths, MySQL/PostgreSQL migrations and localization interactions still need recorded manual or automated verification before release. The working copy has no root LICENSE file; verify upstream licensing before redistribution. No GitHub Actions workflow was found.')
manual.add_heading('10 Code index',level=1)
add_table(manual,['File','Responsibility'],[
('config/SecurityConfig.java','Login, path authorization, logout, CSRF behavior.'),('controller/UserController.java','Login/signup/reset page routes and auth state.'),('controller/FoodController.java','Inventory CRUD and measured consume.'),('controller/FeatureController.java','Waste, menu and profile routes.'),('controller/DashboardController.java','Expiry reminders and waste aggregates.'),('controller/ShoppingController.java','Shopping API.'),('controller/HouseholdController.java','Direct share/revoke API.'),('service/FoodService.java','Inventory validation, edits, consume and deletion.'),('service/WasteService.java','Transactional waste and stock change.'),('service/HouseholdService.java','Direct share graph and shared access policy.'),('service/ShoppingListService.java','List validation and access.'),('service/MenuSuggestionService.java','Local matching, preference filtering and provider fallback.'),('service/UserService.java','Registration, profile, password reset lifecycle.'),('model/*.java and repository/*.java','Persistence model and database queries.'),('templates/index.html and static/js/app.js','Dashboard markup and client interactions.'),('static/js/i18n.js and static/css/style.css','UI localization and responsive styling.')])
manual.add_heading('11 Glossary',level=1)
add_table(manual,['Term','Definition'],[('Entity','JPA class mapped to a persistent database row.'),('Repository','Spring Data interface that loads or persists entities.'),('Service','Component that owns business rules and transaction boundaries.'),('Household access','Direct owner/member relation used to determine accessible account IDs.'),('BigDecimal scale 3','Quantity may contain at most three fractional decimal places.'),('CSRF','Cross-site request forgery: an authenticated browser can be induced to send an unwanted state-changing request.'),('OTP','One-time reset code.'),('SRS','Software requirements specification.')])
manual.save(OUT/'Smart-Refrigerator-System-Development-Guide.docx')

# Build report by filling the supplied UEL template while retaining its section/style shell.
doc=Document(str(TEMPLATE));paras=doc.paragraphs
cover={'Write software solution title …':'Smart Refrigerator Manager Release 3','Group: ?. ?':'Group: add official tutorial group','Group: ?. ?':'Group: add official tutorial group','Students Name & ID: 123…':'Students: Sabind Daryal (ID to complete); Harsha (full name and ID to complete)','Tutor: … Add your tutor’s name ….':'Tutor: add assigned tutor name','Month Year':'10 November 2026'}
for p in paras:
 if p.text.strip() in cover:
  p.text=cover[p.text.strip()]
 if p.text.strip()=='Group: ?.?' : p.text='Group: add official tutorial group'
 if p.text.strip()=='Write software solution title …': p.text='Smart Refrigerator Manager Release 3'
 if p.text.strip()=='Students Name & ID: 123…':p.text='Students: Sabind Daryal (ID to complete); Harsha (full name and ID to complete)'
 if p.text.strip()=='Tutor: … Add your tutor’s name ….':p.text='Tutor: add assigned tutor name'
 if p.text.strip()=='Month Year':p.text='10 November 2026'

# utilities find paragraphs by exact heading; replace prompt while retaining paragraph style
def find(text):
 for p in doc.paragraphs:
  if p.text.strip()==text or p.text.strip().lstrip('<').strip().startswith(text):return p
 raise ValueError('Missing template slot: '+text[:100])
def fill(heading,prompt,body):
 h=find(heading)
 # Find the next prompt paragraph after heading, before next heading
 ix=next(i for i,p in enumerate(doc.paragraphs) if p._p is h._p)
 target=None
 for p in doc.paragraphs[ix+1:]:
  if p.style.name.startswith('Heading'): break
  if p.text.strip().startswith('<'):target=p;break
 if target is None:
  # Some prompt before child heading; search immediately after heading only
  raise ValueError(f'No editable prompt for {heading}')
 target.text=body
 return target

def insert_par_after(anchor,text='',style=None):
 p=doc.add_paragraph(text,style=style)
 anchor._p.addnext(p._p)
 return p

def insert_figure_after(anchor,name,caption,width=6.15):
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 anchor._p.addnext(p._p)
 r=p.add_run();pic=r.add_picture(str(FIG/name),width=Inches(width));pic._inline.docPr.set('descr',caption)
 cap=doc.add_paragraph(caption,style='Caption'); cap.alignment=WD_ALIGN_PARAGRAPH.CENTER;p._p.addnext(cap._p)
 return cap

def insert_table_after(anchor,headers,rows):
 t=doc.add_table(rows=1,cols=len(headers))
 for i,v in enumerate(headers):t.rows[0].cells[i].text=str(v)
 for row in rows:
  cells=t.add_row().cells
  for i,v in enumerate(row):cells[i].text=str(v)
 format_table(t);anchor._p.addnext(t._tbl);return t

fills={
'Purpose':'This report specifies the Release 3 enhancement to Smart Refrigerator Manager, a Java/Spring Boot web application forked at https://github.com/sabindaryal/smart-refrigerator-manager-02. The documented scope includes account/profile enhancements, measurable inventory quantities, storage guidance, waste tracking, household sharing, shopping, expiry reminders, menu suggestions, localization, and analytics. The Flutter QR-scanning client is future scope. This is a working report: team IDs, measured effort, actual ScrumDesk evidence, feature-level test outcomes, critical analysis, and signed group agreement must be completed by the students.',
'Document Conventions':'Requirements use stable IDs (FR-01 onwards; NFR-01 onwards) and imperative, testable wording. “Implemented” refers to code found in the current working tree; “verified” is reserved for recorded checks. Japanese category values remain stored labels. Quantities use decimal units with up to three fractional digits. Figures are labelled and cited in the text.',
'Intended Audience and Reading Suggestions':'The report is for the module tutor, project team, maintainers, and testers. Read Sections 1-2 for product context, Sections 3-6 for interfaces and requirements, Section 7 for verification, Section 8 for planning and estimation, and the appendices for contributions, agreement, glossary, models, and source location. The assessment report must be critically revised by the student authors before submission.',
'Product Scope':'Release 3 extends the existing account-scoped inventory web system. It provides decimal quantities and partial use, waste history and analytics, fresh/cooked storage tips, shopping list, dashboard expiry reminders, household sharing with registered accounts, preference-aware recipe suggestions, English/Japanese UI, and filter/sort controls. An optional OpenAI-compatible endpoint exists behind configuration. No physical fridge sensors, barcode/QR client, push notifications, or email expiry reminders are in this release.',
'Requirements Reference Documents':'Reference materials: CN7021 ASWE Coursework Brief 2026-27 (UEL, 2026); supplied CN7021 report template; repository README and source code; ScrumDesk Release 3 implementation playbook; development activity record; official Scrum Guide; ISO/IEC/IEEE 29148 requirements guidance; framework and security references listed in Section 9. Repository URL: https://github.com/sabindaryal/smart-refrigerator-manager-02. Licensing status must be checked: no root LICENSE file exists in this working copy.',
'Software Product Purpose, Functions, and Use Cases':'The system gives authenticated users a shared view of food stock and a way to act on it. Main use cases: register/sign in/reset password; manage profile and language; add/edit/delete inventory; consume a partial measured amount; record waste; review waste totals; manage shopping list and restock transfer; see expiry reminders; request menu suggestions; configure recipe preferences; share/revoke access to a registered account; filter and sort inventory. The web app is session-based; the Flutter QR app is excluded.',
'User and Stakeholders':'Primary users are a fridge owner and a directly shared account member. Both can manage records visible through direct share access. Owners grant/revoke a registered account by email. Other stakeholders are maintainers, the module tutor, SMTP operators, database administrators, and an optional external AI provider. Use of AI provider is opt-in via deployment configuration and requires privacy notice review. Team member details and IDs are incomplete on the cover and must be filled.',
'Operating Environment':'Backend targets Java 21 and Spring Boot 3.4.1, packaged with Maven wrapper. Browser client uses HTML5, CSS and Vanilla JavaScript, served by Thymeleaf/Tomcat. Local profile uses in-memory H2 and demo seeds; optional MySQL and production PostgreSQL profiles use environment variables. A modern desktop/mobile browser and network connection are required. SMTP and an AI-compatible provider are optional external services.',
'Software Architecture and Methodology':'The architecture is layered: browser views/JavaScript -> Spring Security filter chain -> MVC/API controllers -> services -> Spring Data repositories -> relational database. Services enforce rules and direct share checks. Waste mutation is transactional. Scrum is the chosen process framework; the linked playbook proposes epics/stories, acceptance criteria, and sprint sequence. Do not claim ceremonies, sprint completion or ScrumDesk states without exported board evidence and dated minutes. See Figures 1-4.',
'System Design and Implementation Constraints':'Constraints include Java 21, Spring Boot 3.4.1, JPA persistence, existing account/login compatibility, Japanese legacy category values, three-decimal amounts, and English/Japanese UI copy. Local H2 resets on stop. Production database properties currently use Hibernate schema auto-update; migration-based release needs follow-up. CSRF is disabled for /api/** while API auth is session-based; review before production. AI inventory/preferences may leave the system when configured. The system has no root license file; check upstream terms.',
'User Documentation':'The dashboard provides inline labels, storage tips, dialogs, and toasts. Developer documentation is supplied in `docs/11-system-development-guide.md` and `output/docs/Smart-Refrigerator-System-Development-Guide.docx`. ScrumDesk plan and activity PDFs are in `output/pdf`. Run instructions and demo credentials are in README. A user-facing guide for account sharing, AI privacy, and allergy limitations should be added before public deployment.',
'Assumptions and Dependencies':'The application assumes an authenticated user account, reliable relational storage, correct expiry dates, and user-selected units. SMTP is required for real reset delivery; local log fallback is development-only. AI suggestions require external credentials and network access. Java 21 is needed. The public GitHub fork is the source location, but licensing permissions are not established by public visibility. Existing schema is modified by Hibernate update and should be tested on each configured database.',
'User Interfaces':'The dashboard contains inventory cards, add-food form, search, category and state filters, sort controls, expiry reminder panel, shopping list, recipe preferences, waste history and insight panel. Profile panel stores display name/language, reminder window, diet/allergies, portions/time and sharing. Browser strings use i18n.js. Forms communicate through JSON and custom dialog/toast components. Figure 5 shows the use cases; add current application screenshots after logging in and switching both languages.',
'Hardware Interfaces':'No dedicated hardware interface exists in this release. It is a browser application and does not connect to a refrigerator controller, camera, scale, QR reader, or barcode scanner. Camera/QR integration belongs to a future Flutter scope.',
'Software Interfaces':'Spring MVC exposes JSON routes under /api. Spring Security supplies session identity. JPA/Hibernate maps User, Food, WasteEvent, ShoppingItem, and HouseholdShare to H2/MySQL/PostgreSQL. SMTP uses Spring Mail when spring.mail.host exists. Optional AI makes a chat-completions HTTP request to AI_API_URL; inventory name/quantity/category/expiry and preferences are sent. Browser code consumes APIs via fetch and the CSRF metadata helper. API reference is in the system development guide.',
'Communications Interfaces':'Browser and server communicate over HTTP; production must use HTTPS. Password reset SMTP communicates with the configured mail server. Optional AI sends a prompt to the configured HTTPS endpoint. No push/email expiry delivery, device protocol, message queue or background notification scheduler is implemented. Password reset codes are written to logs only when the development fallback is active.',
'Performance Requirements':'NFR-01 (proposed): on a representative seeded local database, dashboard inventory and summary APIs should complete within 2 seconds at the 95th percentile for 20 users and 1,000 food rows each. NFR-02: filtering and sorting of already-loaded inventory should respond within 300 ms at 1,000 visible rows. These are proposed targets, not measured results. Add repeatable environment, dataset, sample count and observed latency before claiming performance.',
'Safety Requirements':'The application does not provide validated food-safety decisions. Storage guidance is informational and should defer to package labels and authoritative guidance. Recipe/allergy filtering is best-effort and not safe to treat as medical advice. NFR-03: UI must display this limitation for dietary/allergy preferences and must not describe suggested food as guaranteed safe. Confirm the storage guidance against current official sources.',
'Security Requirements':'NFR-04: all non-public routes require authentication. NFR-05: each read/write must enforce personal or direct household access on the server. NFR-06: passwords and reset codes are one-way BCrypt hashes; reset codes expire in 10 minutes and are single-use. NFR-07: secrets must come from environment/secret manager, and production SMTP fallback logging must be disabled. NFR-08: review and test CSRF, session cookie, rate limiting, database, and AI privacy settings before release. Current API-wide CSRF exemption is a known risk.',
'Software Quality Attributes':'NFR-09 maintainability: controllers delegate business decisions to focused services; household policy is centralized in HouseholdService. NFR-10 compatibility: Java 21, H2, MySQL, PostgreSQL. NFR-11 usability: labels, controls, and dynamic feedback support English and Japanese; mobile layout remains responsive. NFR-12 quantity correctness: three decimal places; use and waste amounts cannot exceed stock. NFR-13 availability: target local startup and database connectivity must be recorded; no production uptime evidence exists.',
'Other External Requirements':'Internationalization: English/Japanese UI dictionaries and server message bundles. Privacy: AI payloads include stock/preferences only when explicitly configured; add notice/consent and data retention review. Legal: inspect upstream license and dependencies before redistribution. Accessibility: labels, keyboard dialogs and status regions exist; conduct WCAG evaluation. Database updates currently use Hibernate DDL auto-update and should move to controlled migrations for production.',
'Business Rules':'BR-01 only the authenticated account or a directly shared account may see/change a record. BR-02 owner can grant/revoke access for an already registered email; a grant is immediate. BR-03 amount is positive for create/consume/waste; amounts have at most 3 decimals. BR-04 consuming or wasting exact stock removes the active Food row. BR-05 waste creates a historical snapshot in the same transaction. BR-06 reset code expires after 10 minutes and is cleared on success. BR-07 expiry reminder window ranges 0-30 days. BR-08 a restock transfer copies current quantity/unit; duplicates can occur. BR-09 AI is optional and external provider output is not guaranteed.'}
for h,b in fills.items():fill(h,'',b)

# Functional feature prompt slots, anchored on template feature headings.
feature1=find('Requirement F1 Function'); feature1.text='Requirement F1 Function'
feature2=find('Requirement F2 (and so on) Function'); feature2.text='Requirement F2 (and so on) Function'
# Replace prompt paragraphs under feature headings with concise IDs and functional statements.
feature_specs={
'F1.1: <Retrieve Name and Price>':'FR-01 The system shall register an account with a unique username/email and password length of at least 8 characters.',
'F1.2: <Handle Payment>':'FR-02 The system shall authenticate users with a session and allow profile display name and English/Japanese preference changes.',
'…..':'FR-03 The system shall issue a single-use six-digit reset code valid for ten minutes and clear it after successful password reset.\nFR-04 The system shall store the reset code as a password hash and send via configured SMTP; local logging is for development only.',
}
for old,new in feature_specs.items():
 try:find(old).text=new
 except ValueError:pass
# Insert feature requirement blocks after corresponding headings by replacing child prompts; add F3-F8 sections before user stories.
feature2.text='Requirement F2 (and so on) Function'
f2=find('FR-02 The system shall authenticate users with a session and allow profile display name and English/Japanese preference changes.')
insert_par_after(f2,'FR-05 Add food with name, expiry date, category, positive decimal quantity, unit and food state. Reject unsupported unit/state and amounts with more than three decimal places.')
anchor=insert_par_after(find('FR-05 Add food with name, expiry date, category, positive decimal quantity, unit and food state. Reject unsupported unit/state and amounts with more than three decimal places.'),'FR-06 Edit inventory details and restock flag; delete only after server-side access verification.')
for s in [
'FR-07 Consume a positive amount not greater than available stock; preserve a positive remainder and remove active stock at exact zero.',
'FR-08 Record partial/full waste and update stock plus waste history atomically. Store amount, unit, reason, category/name snapshot and time.',
'FR-09 Maintain a household-visible shopping list with measured amount/unit, purchased state, delete, and restock-item transfer.',
'FR-10 Show dashboard expiry items through the user-configured 0-30 day reminder window.',
'FR-11 Suggest recipes from positive household stock, prioritising matching items and applying saved preference constraints where supported.',
'FR-12 Owner can grant/revoke direct access to an existing account by email; unrelated accounts must not access data.',
'FR-13 Show waste event count/category/reason aggregates and combine search with category/status/restock filters and sorting by expiry/name/quantity.',
'FR-14 Present visible UI labels, prompts, empty states and errors in English and Japanese.'
]:anchor=insert_par_after(anchor,s)

# Describe requirements sequence and use stories prompts.
fill('User Stories and Scenarios','', 'US-01 As a user, I add 3 tomatoes and consume 1 so the remaining stock is 2. US-02 As a user, I record 0.25 L of milk as waste and want remaining stock plus a dated waste event. US-03 As an owner, I share my fridge with an existing account and later revoke access. US-04 As a user, I set a 3-day reminder and see due items. US-05 As a household member, I add and check off a 2-pack shopping item. US-06 As a user, I request quick vegetarian menu ideas while excluding stated allergens. US-07 As a user, I filter vegetables and sort them by expiry. US-08 As a Japanese/English user, I switch language and navigate all dashboard controls.\n\nScenario: Waste recording. User opens an item, enters amount and reason, confirms; API checks session and household access; service validates bound, persists snapshot event and stock remainder within one transaction; UI reloads inventory/history/insights. Alternative: amount <= 0 or greater than stock returns 400 and no mutation; unauthorized account returns 403. Scenario: share access. Owner submits registered account email; service creates a unique owner/member relation; accessible user IDs drive queries; owner revokes and relation is removed. Record actual cross-account test results before submission.')

# Add diagrams near architecture/requirements.
anchor=find('This report specifies the Release 3 enhancement to Smart Refrigerator Manager, a Java/Spring Boot web application forked at https://github.com/sabindaryal/smart-refrigerator-manager-02. The documented scope includes account/profile enhancements, measurable inventory quantities, storage guidance, waste tracking, household sharing, shopping, expiry reminders, menu suggestions, localization, and analytics. The Flutter QR-scanning client is future scope. This is a working report: team IDs, measured effort, actual ScrumDesk evidence, feature-level test outcomes, critical analysis, and signed group agreement must be completed by the students.')
# Context figure after purpose/ref docs or architecture section.
architecture_anchor=find('The architecture is layered: browser views/JavaScript -> Spring Security filter chain -> MVC/API controllers -> services -> Spring Data repositories -> relational database. Services enforce rules and direct share checks. Waste mutation is transactional. Scrum is the chosen process framework; the linked playbook proposes epics/stories, acceptance criteria, and sprint sequence. Do not claim ceremonies, sprint completion or ScrumDesk states without exported board evidence and dated minutes. See Figures 1-4.')
insert_figure_after(find('The architecture is layered: browser views/JavaScript -> Spring Security filter chain -> MVC/API controllers -> services -> Spring Data repositories -> relational database. Services enforce rules and direct share checks. Waste mutation is transactional. Scrum is the chosen process framework; the linked playbook proposes epics/stories, acceptance criteria, and sprint sequence. Do not claim ceremonies, sprint completion or ScrumDesk states without exported board evidence and dated minutes. See Figures 1-4.'),'architecture.png','Figure 2. Layered system architecture.',5.9)
insert_figure_after(find('The architecture is layered: browser views/JavaScript -> Spring Security filter chain -> MVC/API controllers -> services -> Spring Data repositories -> relational database. Services enforce rules and direct share checks. Waste mutation is transactional. Scrum is the chosen process framework; the linked playbook proposes epics/stories, acceptance criteria, and sprint sequence. Do not claim ceremonies, sprint completion or ScrumDesk states without exported board evidence and dated minutes. See Figures 1-4.'),'context.png','Figure 1. Context diagram showing users, application, database and optional external services.',5.9)
insert_figure_after(find('Primary users are a fridge owner and a directly shared account member. Both can manage records visible through direct share access. Owners grant/revoke a registered account by email. Other stakeholders are maintainers, the module tutor, SMTP operators, database administrators, and an optional external AI provider. Use of AI provider is opt-in via deployment configuration and requires privacy notice review. Team member details and IDs are incomplete on the cover and must be filled.'),'use-cases.png','Figure 3. Core use cases for owners and directly shared members.',5.8)
# Add data model after system design prompt.
insert_figure_after(find('The dashboard provides inline labels, storage tips, dialogs, and toasts. Developer documentation is supplied in `docs/11-system-development-guide.md` and `output/docs/Smart-Refrigerator-System-Development-Guide.docx`. ScrumDesk plan and activity PDFs are in `output/pdf`. Run instructions and demo credentials are in README. A user-facing guide for account sharing, AI privacy, and allergy limitations should be added before public deployment.'),'data-model.png','Figure 4. Entity relationship model. One-to-many relationships are user-owned; sharing is stored as direct account-pair records.',5.8)
# Sequence diagram is placed with the architecture figures above.

# Add a filled project management and evaluation subsection to PM placeholder.
pm=find('Include either: a screen-dump of your Trello board that clearly shows the features (stories) and their status, or a Gantt chart of your project plan. Add a “Who did what” matrix with project tasks in rows and team members in columns, filling the cells to which each team member contributed, with an estimate of the number of hours.')
pm.text='Project management approach: Scrum with a product backlog grouped as eight epics. The Release 3 plan proposes foundation, dashboard, and verification/localization sprints. Attach real ScrumDesk export/screenshots, dated meeting minutes, and Git evidence; these are not generated by this report. Planned owners: Sabind Daryal owns all application coding; Harsha supports ScrumDesk tracking, acceptance/documentation review and evidence collection. Actual hours must be entered from records; none are inferred here.'
pm_table=insert_table_after(pm,['Task','Sabind Daryal','Harsha','Hours evidence'],[
('Backend models/services/controllers','All application coding','No coding assigned','Enter actual hours'),('Frontend/internationalization','All application coding','Review/evidence support','Enter actual hours'),('ScrumDesk backlog and tracking','Technical input','Tracking/acceptance review','Enter actual hours'),('Assessment analysis and writing','Technical evidence contribution','Review and author contribution as agreed','Enter actual hours'),('Testing and evidence','Execute and record code validation','Collect evidence and review','Enter actual hours')])
# Estimation and metrics after matrix
anchor_para=doc.add_paragraph('Size and cost estimate (illustrative, not actual labor). A source snapshot measured 2,259 physical lines across Java, JavaScript, HTML, CSS and properties (Java 1,220; JavaScript 616; HTML 47; CSS 76; properties 300). This includes blanks/configuration and is not executable SLOC nor the incremental Release 3 size. A Basic COCOMO organic-mode scenario using 2.259 KLOC gives PM = 2.4 × KLOC^1.05 = 5.65 person-months; schedule = 2.5 × PM^0.38 = 4.83 months; average staffing ≈1.17. This is a coarse model sensitivity check, not recorded team effort or a quote. Recalculate using an agreed source-only scope, COCOMO mode/driver assumptions and actual calendar. At 160 hours/person-month, illustrative 904 hours × an agreed hourly rate yields labour cost. At £20/£30/£40 per hour, the sensitivity is approximately £18,071 / £27,106 / £36,141; confirm relevant country, rate basis, and actual team effort.')
pm_table._tbl.addnext(anchor_para._p)
metric=doc.add_paragraph('Measured snapshot metrics (10 November 2026): 33 Java source files, 2 JS files, 4 HTML templates, 1 CSS file, 6 properties files; one JUnit method exists (`contextLoads`) and it was not run in this activity. No `.github` CI workflow was found. Compile with Java 21 passed; `node --check` for both JavaScript files passed; `git diff --check` passed; app started on port 8081 and `/login` returned HTTP 200. No response-time, coverage, defect-density, or cross-account authorization results are available. Add before/after baseline and rerun evidence rather than inventing performance gains.')
anchor_para._p.addnext(metric._p)
# Risks + source-control/CI
risk=doc.add_paragraph('Risk register: (1) household authorization defect - mitigate with two-account read/write/revocation tests; (2) CSRF exemption on session APIs - review and add protection; (3) AI disclosure/allergen errors - privacy notice, opt-in configuration, and warning; (4) schema drift across H2/MySQL/PostgreSQL - migration and compatibility checks; (5) missing license - inspect upstream license; (6) absent CI workflow - add automated build/test pipeline and protect secrets; (7) unequal recorded contribution - maintain dated minutes, assign work, and submit an honest signed statement.')
metric._p.addnext(risk._p)
ci=doc.add_paragraph('Version control and DevOps: Git repository is public and forked; local commit history shows multiple commits, but working-tree changes are not committed at documentation time. Attach a commit/branch log or GitHub activity screenshot. No CI YAML was located. Proposed pipeline: checkout, set up JDK 21, `./mvnw -B verify`, retain test/build reports, and gate merge on success. This is a recommendation, not an existing workflow.')
risk._p.addnext(ci._p)

# Testing section precise evidence.
test_prompt=find('Enumerate:  1. your unit tests, by file name and test method name. 2. your acceptance (end-to-end) tests. If these are also automated, list them by file name and method name; if they were done manually, write the test script for each test, clearly identifying: a. the test input; b. the expected result; c. the actual result.')
test_prompt.text='Existing test: `src/test/java/com/example/springphoto/PracticeApplicationTests.java::contextLoads` (Spring context smoke test). It was not run for this activity. Prior implementation checks: Java 21 compile passed; `node --check app.js` and `node --check i18n.js` passed; `git diff --check` passed; startup on 8081 succeeded and login route returned 200. Feature-level tests below are planned; actual result is pending.'
table=insert_table_after(test_prompt,['ID / requirement','Test input/action','Expected outcome','Actual result'],[
('T-01 / FR-07','Stock 3 pieces; consume 1.','Stock remains 2.','Pending'),('T-02 / FR-07','Consume more than stock and zero/negative amount.','400; stock unchanged.','Pending'),('T-03 / FR-08','Waste part of stock.','History event and reduced stock commit together.','Pending'),('T-04 / FR-12','Account B accesses A’s stock before/after grant/revoke.','403 or no record before; access during share; blocked after revoke.','Pending'),('T-05 / FR-09','Add decimal shopping amount/unit; toggle purchased.','Persisted household list state.','Pending'),('T-06 / FR-10','Expiry today, cutoff day, cutoff+1.','Only records through cutoff appear.','Pending'),('T-07 / FR-11','Allergy/diet/time preferences with matching inventory.','Suggestions respect understood constraints; warning shown.','Pending'),('T-08 / FR-14','Switch en/ja through login and dashboard.','All controls, prompts, errors and dynamic text translated.','Pending'),('T-09 / NFR-04/05','Unauthenticated API and unrelated account requests.','Blocked; no cross-account data leakage.','Pending'),('T-10 / NFR-01/02','1,000 row seed, timed repeat 30 times.','Report environment and p95 against target.','Pending')])

# Remove inherited template instructions and complete the two feature-description scaffolds.
replacements={
'< Please submit your project report, ideally as a docx or PDF file, using this template. Before submitting, be sure to spell check your work, and if English is not your first language, run your document through Grammarly (www.grammarly.com)':'WORKING DRAFT — This document is aligned to the supplied UEL template. Complete the student-authored analysis and evidence checklist before submission.',
'<This template illustrates organizing the functional requirements for the product by system features, the major services provided by the product. You may prefer to organize this section by use case, mode of operation, user class, object class, functional hierarchy, or combinations of these, whatever makes the most logical presentation.>':'Requirements are grouped by major product feature. Each FR has a stable identifier and is intended to be verifiable; confirm wording and acceptance evidence against the implementation.',
'<State the feature name in a few words (e.g. “Handle Sales: F1”)>':'Feature F1: Account registration, authentication, profile and localization.',
'<Provide a short description of the feature and indicate whether it is of High, Medium, or Low priority. You could also include specific priority component ratings, such as benefit, penalty, cost, and risk (each rated on a relative scale from 1 to 9).>':'Priority: High. Provides identity, session access, password recovery, user profile and English/Japanese preference required to use the system.',
'<List the sequences of user actions and system responses that stimulate the behavior defined for this feature. These will correspond to the dialog elements associated with use cases.>':'Sequence: user submits registration or credentials; server validates and creates/authenticates the account; dashboard opens. For reset, user requests a code by email, submits the code and new password; server checks hash, expiry and single-use status, then updates the password.',
'<Itemize the detailed functional requirements associated with this feature. These are the software capabilities that must be present in order to have the user to carry out the services provided by the feature, or to execute the use case. Include how the product should respond to expected errors or invalid situations.>':'Functional requirements for F1 are listed below with unique FR identifiers. Invalid credentials and expired/used reset codes must not authenticate or change the password.',
'<Each requirement should be uniquely identified with a sequence number or a meaningful tag of some kind.>':'Each requirement below uses a unique FR identifier.',
'<reference the corresponding system requirement in a few words (e.g. “Handle Sales: F1”)>':'Traceability: T-01–T-10 link to the relevant FR/NFR identifiers in the test matrix below.',
'<Optionally, describe which NF Requirements you have tested and how.>':'Non-functional verification is pending. Planned checks cover authentication/authorization, quantity correctness, localization completeness and response-time targets; record actual outcomes only after execution.',
'<Introduce your strategy for testing and include a Test Traceability matrix mapping each test below to one or more requirements from Section 4 and 5. Optionally introduce the testing coverage results for your code.>':'Testing strategy: combine focused service/API checks, browser acceptance flows and security boundary checks. The traceability matrix maps planned cases to Section 4/5 requirements. “Pending” means this report contains no observed result.'
}
for p in doc.paragraphs:
 if p.text.strip() in replacements: p.text=replacements[p.text.strip()]
# Exact template paragraphs sometimes differ in whitespace/line wrapping; replace remaining prompt text by stable prefix.
for p in doc.paragraphs:
 t=p.text.strip()
 if t.startswith('< Please submit your project report'): p.text='WORKING DRAFT — Complete the student-authored analysis and evidence checklist before submission.'
 elif t.startswith('<This template illustrates organizing the functional requirements'): p.text='Requirements are grouped by major product feature. Each FR has a stable identifier and should be verified against implementation evidence.'
 elif t.startswith('<Provide a short description of the feature'): p.text='Priority: High. Provides identity, session access, password recovery, user profile and English/Japanese preference.'
 elif t.startswith('<Itemize the detailed functional requirements'): p.text='Functional requirements for this feature are listed below with unique FR identifiers; invalid inputs must not mutate data.'
 elif t.startswith('<List the sequences of user actions'): p.text='Sequence: user registers or signs in; server validates and opens the dashboard. For reset, user requests an email code, submits it and a new password; server checks hash, expiry and single-use status.'
 elif t.startswith('<Optionally, describe which NF Requirements'): p.text='Non-functional verification is pending. Planned checks cover access control, quantity correctness, localization and response-time targets.'
 elif t.startswith('<Introduce your strategy for testing'): p.text='Testing strategy: use service/API checks, browser acceptance flows and security boundary checks. The traceability matrix maps planned tests to FR/NFRs; pending results are not observations.'
 elif t.startswith('<Optionally introduce the testing coverage'): p.text='Coverage has not been measured; do not report a percentage without a generated coverage report.'


# References list, sourced from authoritative docs and project files.
refp=find('Make sure to use Harvard referencing style and citation system. All references used in the dissertations should be cited. It is expected to provide at least (minimum) 12 references, and usually, the ideal number of references is between 25 and 35 (about 30 references). Also, the highest number is 40 (maximum) references unless the project is based on previous work and over 40 references are covered appropriately.')
refp.text='The references below are a verified starter list (more than the 12-reference minimum stated in the brief). Add appropriate scholarly sources after reading them, cite claims in your own analysis using UEL Harvard style, and check access dates/editions before final submission.'
refs=[
'Boehm, B.W. (1981) Software Engineering Economics. Englewood Cliffs, NJ: Prentice-Hall.',
'NASA (n.d.) NASA Software Engineering Handbook: Cost Estimation. Available at: https://swehb.nasa.gov/pages/viewpage.action?pageId=16457486 (Accessed: 10 November 2026).',
'Schwaber, K. and Sutherland, J. (2020) The Scrum Guide. Available at: https://scrumguides.org/docs/scrumguide/v2020/2020-Scrum-Guide-US.pdf (Accessed: 10 November 2026).',
'ISO/IEC/IEEE (2018) ISO/IEC/IEEE 29148:2018 Systems and software engineering - Life cycle processes - Requirements engineering. Available at: https://www.iso.org/standard/72089.html (Accessed: 10 November 2026).',
'ISO/IEC (2023) ISO/IEC 25010:2023 Systems and software engineering - Product quality model. Available at: https://www.iso.org/standard/78176.html (Accessed: 10 November 2026).',
'Oracle (2023) Java Platform, Standard Edition 21 Documentation. Available at: https://docs.oracle.com/en/java/javase/21/ (Accessed: 10 November 2026).',
'Spring (2024) Spring Boot 3.4 Reference Documentation. Available at: https://docs.spring.io/spring-boot/3.4/reference/ (Accessed: 10 November 2026).',
'Spring (2024) Spring Security Reference: Servlet Architecture. Available at: https://docs.spring.io/spring-security/reference/servlet/architecture.html (Accessed: 10 November 2026).',
'Eclipse Foundation (2022) Jakarta Persistence 3.1 Specification. Available at: https://jakarta.ee/specifications/persistence/3.1/jakarta-persistence-spec-3.1.html (Accessed: 10 November 2026).',
'OWASP Foundation (n.d.) Password Storage Cheat Sheet. Available at: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html (Accessed: 10 November 2026).',
'OWASP Foundation (n.d.) Application Security Verification Standard. Available at: https://owasp.org/www-project-application-security-verification-standard/ (Accessed: 10 November 2026).',
'NIST (2025) Digital Identity Guidelines: Authentication and Lifecycle Management, SP 800-63B-4. Available at: https://pages.nist.gov/800-63-4/sp800-63b.html (Accessed: 10 November 2026).',
'Food Standards Agency (n.d.) Cooking your food. Available at: https://www.food.gov.uk/safety-hygiene/cooking-your-food (Accessed: 10 November 2026).',
'OpenAI (n.d.) Chat Completions API Reference. Available at: https://developers.openai.com/api/reference/chat-completions/overview (Accessed: 10 November 2026).',
'University of East London (2026) CN7021 Advanced Software Engineering Coursework Brief 2026-27. Supplied course document.',
'University of East London (2024-25) CN7021 ASWE Project Report Template. Supplied course document.',
'Daryal, S. (n.d.) Smart Refrigerator Manager repository fork. Available at: https://github.com/sabindaryal/smart-refrigerator-manager-02 (Accessed: 10 November 2026).'
]
anchor=refp
for x in refs:anchor=insert_par_after(anchor,x,'Normal')

# Contribution table; no invented equal effort or signature.
contrib=find('Contributions of each group member should be in a Contributions Table here.')
contrib.text='Contribution record based on the instructions provided by the project owner. The official group roster, student IDs, exact report authorship, evidence, and hours must be confirmed by all group members. This table records a coding allocation to Sabind and does not claim equal contribution.'
insert_table_after(contrib,['Member','Application tasks','Report/project tasks','Hours'],[
('Sabind Daryal (ID pending)','All application coding: backend, UI, localization, integration.','Technical evidence and implementation details.','Enter actual logged hours'),('Harsha (full name/ID pending)','No application coding assigned per project instruction.','ScrumDesk tracking, acceptance/doc review, verification-evidence collection (confirm actual work).','Enter actual logged hours'),('Other official members (if any)','Add actual allocation.','Add actual allocation.','Enter actual logged hours')])
find('Please complete the agreement form and keep a copy for each member of your group.').text='Agreement not completed in this draft. Insert the official CN7021 participation agreement with the actual group size, tutorial number, tutor, names, student IDs, emails, signatures, and date. Do not sign for another member. The brief says the agreement must be signed by each member.'
find('Define all the terms necessary to properly interpret the SRS, including acronyms and abbreviations.').text='API: application programming interface. BCrypt: adaptive one-way password hashing function. CSRF: cross-site request forgery. DTO: data transfer object. Entity: persistent JPA domain class. JPA: Jakarta Persistence API. KLOC: thousand lines of code. OTP: one-time password/code. REST: resource-oriented HTTP interface. SRS: software requirements specification. SMTP: Simple Mail Transfer Protocol. UI: user interface.'
find('Optionally, include any pertinent additional analysis models').text='Models included above: context diagram (Figure 1), architecture diagram (Figure 2), use-case diagram (Figure 3), ER model (Figure 4), and partial-consumption sequence (Figure 5). The state transition for food quantity is: active quantity q -> consume/waste amount x where 0 < x <= q -> q-x; zero removes active row, while waste additionally persists a snapshot event.'
find('Collect a numbered list of the ToDo List references that remain in the SRS').text='Open items before submission: 1. Complete student IDs, full names, tutorial group and tutor. 2. Add actual ScrumDesk board export, dates, sprint status and meeting minutes. 3. Record actual task hours and reconcile contribution table with all official members. 4. Run and document functional/security/integration tests; do not fill expected results as actual. 5. Recompute LOC and COCOMO with an agreed incremental source scope and disclose assumptions. 6. Obtain hourly cost assumptions. 7. Verify source/upstream license. 8. Add CI evidence or document a real pipeline. 9. Add original critical evaluation and meet the 2,700-3,300 report word range. 10. Add tutorial-task document required separately by brief. 11. Add actual screenshots of English/Japanese dashboard and ScrumDesk.'
find('Do NOT print the source code. Instead, write either the URL').text='Source repository: https://github.com/sabindaryal/smart-refrigerator-manager-02 (public fork at time checked). The current local working changes must be committed and pushed before the assessor can retrieve this release. Check the repository license and make sure the module leader/tutors can access it.'
# Include a sequentially flowing model plate so every assessment diagram is visibly available in the report.
doc.add_page_break()
h=doc.add_paragraph('Supplementary design models',style='Heading 1')
figures=[('context.png','Figure A1. System context and external interfaces.'),('architecture.png','Figure A2. Layered application architecture.'),('use-cases.png','Figure A3. Core owner/member use cases.'),('data-model.png','Figure A4. Entity relationships and ownership.'),('consume-sequence.png','Figure A5. Partial consumption request sequence.')]
for name,caption in figures:
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 run=p.add_run();pic=run.add_picture(str(FIG/name),width=Inches(5.7));pic._inline.docPr.set('descr',caption)
 cp=doc.add_paragraph(caption,style='Caption');cp.alignment=WD_ALIGN_PARAGRAPH.CENTER
# Set report working-draft label on cover if template has only title.
# Ensure field refresh on open.
settings=doc.settings.element; upd=OxmlElement('w:updateFields');upd.set(qn('w:val'),'true');settings.append(upd)
# Set alt text/captions already attached. Save output.
report=OUT/'CN7021-Smart-Refrigerator-Assessment-Report-Working-Draft.docx';doc.save(report)
print('created',OUT/'Smart-Refrigerator-System-Development-Guide.docx',report)
