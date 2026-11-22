from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION

out='output/docs/Smart-Refrigerator-Presentation-Study-Guide.docx'
d=Document(); sec=d.sections[0]
sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
styles=d.styles
styles['Normal'].font.name='Arial'; styles['Normal'].font.size=Pt(10.5); styles['Normal'].font.color.rgb=RGBColor(35,47,41)
styles['Normal'].paragraph_format.space_after=Pt(5)
for nm,sz in [('Title',26),('Heading 1',18),('Heading 2',13)]:
 st=styles[nm]; st.font.name='Arial'; st.font.size=Pt(sz); st.font.bold=True; st.font.color.rgb=RGBColor(20,45,34)
 st.paragraph_format.space_before=Pt(11); st.paragraph_format.space_after=Pt(5)

def shade(cell,color):
 tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),color); tcPr.append(shd)
def table(headers,rows,widths=None):
 t=d.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.style='Table Grid'
 for i,h in enumerate(headers):
  c=t.rows[0].cells[i];c.text=h;shade(c,'DCEBE2')
  for r in c.paragraphs[0].runs:r.bold=True
 for row in rows:
  cells=t.add_row().cells
  for i,val in enumerate(row):cells[i].text=val;cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 if widths:
  for row in t.rows:
   for i,w in enumerate(widths):row.cells[i].width=Inches(w)
 d.add_paragraph()
 return t
def p(text='',boldlead=None):
 x=d.add_paragraph()
 if boldlead and text.startswith(boldlead): x.add_run(boldlead).bold=True;x.add_run(text[len(boldlead):])
 else:x.add_run(text)
 return x
def bullets(items):
 for item in items:d.add_paragraph(item,style='List Bullet')
def qna(q,a):
 x=d.add_paragraph();x.paragraph_format.keep_with_next=True;x.add_run('Q. '+q).bold=True
 y=d.add_paragraph();y.paragraph_format.left_indent=Inches(.2);y.add_run('Answer: ').bold=True;y.add_run(a)

# Cover
x=d.add_paragraph(style='Title');x.add_run('Smart Refrigerator Manager')
x=d.add_paragraph();x.add_run('Presentation study guide').bold=True
p('A plain-language guide to understanding the slides, explaining the diagrams, and answering likely assessment questions. Use the short answers as a starting point, then explain them in your own words.')
p('Project team: Group 10 | Sabind Daryal and Harsha')
d.add_heading('A one-minute project explanation',level=1)
p('“The Smart Refrigerator Manager started as a web application for user accounts and personal food inventory. A user could record food, quantities and expiry dates, then search or filter the inventory. The project extends that system with English and Japanese localization, measured food consumption, waste recording and history, and menu suggestions based on food already in stock. The Java Spring Boot backend applies the business rules, while the browser interface displays the results. Sabind handles application coding. Harsha supports ScrumDesk, acceptance review and assessment documentation.”')
d.add_heading('How to use this guide',level=2)
p('Read the slide-by-slide notes before presenting. Practise the question-and-answer section aloud. If you are unsure of a detail, describe what the code or diagram actually shows and name any assumption.')

# 1 project

d.add_page_break();d.add_heading('1. Understand the project',level=1)
d.add_heading('What problem does it solve?',level=2)
p('People can forget what is in the refrigerator and when it expires. The system gives each user an inventory with quantities, units and dates. It helps the user use stock before it expires and keep a record when food is discarded.')
d.add_heading('What existed before this update?',level=2)
bullets(['Account registration and sign-in.','User-owned food records with category, quantity and expiry date.','Inventory search and filtering, plus expiry status.','A Java and Spring Boot web application with a browser interface and database persistence.'])
d.add_heading('What does the update add?',level=2)
bullets(['English and Japanese interface text and a language preference.','Decimal amounts and units, so stock can be used partially.','A waste event that reduces stock and records amount, unit, reason and time.','Waste history and summary insights.','Meal suggestions based on current inventory. Local matching works without an external AI provider.','Profile preferences and one-time email code password reset.'])
p('Example to remember: start with 3 tomatoes. After consuming 1, 2 remain. Start with 1 L of milk. After consuming 250 mL, 750 mL remain. Food amounts must stay in the same unit; do not subtract 250 mL from 1 L unless the application converts units.')

# Slide script

d.add_heading('2. What to say for each slide',level=1)
slide_notes=[
('1 · Introduction','Introduce the project and the two team members. Say this is an extension of an existing refrigerator inventory application.'),
('2 · Case study','Explain the earlier version first: account and inventory management. Then name the gaps: Japanese-only text, no dedicated waste history, and no menu ideas based on available food. Finish with what this update adds.'),
('3 · Functional requirements','Read each requirement as something a user can do. A requirement should be observable: select language, consume an amount, record waste, view history, or get meal ideas.'),
('4 · Use case diagram','Point out Guest and Authenticated User. A guest can register, sign in and reset a password. The signed-in user can manage inventory, profile, waste and menu suggestions. Explain «include» and «extend» using the diagram notes below.'),
('5 · Class diagram','Say that the boxes represent stored data types and the lines show relationships. The main classes in the image are User, Food, WasteEvent, ShoppingItem and HouseholdShare.'),
('6 · Class diagram explanation','Explain each class in one sentence. User owns food and waste records. Food has its quantity and unit. WasteEvent preserves what was discarded. ShoppingItem tracks a planned purchase. HouseholdShare connects owner and member accounts.'),
('7 · Sequence diagram','Tell the audience that time flows from the top toward the bottom. Follow one user action across the browser, controller, service, repository and database, then follow the response back.'),
('8 · Sequence explanation','Walk through inventory load, stock changes, waste recording and viewing history or suggestions. A service checks business rules before a repository reads or saves records.'),
('9 · Scrum schedule','Explain the date range, sprint goals and responsibilities. Sabind writes all application code. Harsha supports backlog and ScrumDesk records, acceptance review and documentation.'),
('10 · COCOMO','Show the input size and coefficient assumptions, then calculate effort and nominal duration. Clarify that this estimates the whole counted codebase, not verified remaining work.'),
('11 · Prototype','Open the running application. Demonstrate changing language, viewing quantities and dates, consuming part of an item, recording waste and requesting menu ideas.'),
('12 · Implementation','Describe the simple request path: controller receives, service checks rules, repository stores or reads. Give one example such as partial stock use or waste recording.'),
('13 · Git version control','Show screenshots of the repository branch list and commit history. Do not claim that the newest feature work is committed unless you have committed it and can see it in GitHub.')]
for h,b in slide_notes:
 d.add_heading(h,level=2);p(b)

# Diagrams
d.add_page_break();d.add_heading('3. Understand the diagrams',level=1)
d.add_heading('Use case diagram',level=2)
p('A use case describes a goal the user wants from the system. The actor is outside the system boundary; the ovals are the goals available inside it.')
bullets(['Guest: creates an account, signs in or starts password reset.','Authenticated user: manages profile and language, accesses inventory, consumes measured stock, searches, views reminders, records waste, views history and requests menu ideas.','«include» means the included behaviour is required as part of the base use case. Here, verifying the reset code is required to finish a password reset.','«extend» means optional behaviour adds to a base use case under a condition. The AI-assisted suggestion extends the ordinary menu suggestion.','The diagram leaves the email system and optional AI provider off-stage. Do not add them as actors when explaining this version.'])
d.add_heading('Class diagram',level=2)
p('A class is a type of object the system stores or works with. Attributes are data inside the class. Associations show how records relate.')
bullets(['User: account identity, password credential and profile preferences.','Food: name, expiry, category, quantity, unit, storage type and restock status. The quantity uses decimal storage so partial amounts are possible.','WasteEvent: food name, amount, unit, reason and recorded time. It is associated with the user who owns the event.','ShoppingItem: a planned purchase with a name, amount and unit.','HouseholdShare: relationship between an owner and a member account.'])
p('A useful explanation of the multiplicity 0..*: “One user can be related to zero or many records.” A 1 at the other end means each record belongs to one user in that relationship. Use the labels on your supplied image if the lecturer asks about a specific connector.')
d.add_heading('Sequence diagram',level=2)
p('A sequence diagram shows messages in time order. Read from top to bottom. Vertical dashed lines are lifelines for participants. Horizontal arrows are calls or replies. A combined fragment such as alt marks alternative paths, such as valid and invalid input.')
bullets(['Inventory load: dashboard asks for data; controller and service request it from the repository/database; result returns to the screen.','Add food: the system validates the request and saves a new record.','Consume food: the amount is checked against available stock; the remaining amount is saved and returned.','Record waste: the system decreases stock and writes the waste event as one transaction.','Waste history and menu suggestions: the browser requests the result from a feature endpoint and displays the response.'])
p('If asked why there are several layers, answer: “Each part has a clear responsibility. Controllers handle HTTP requests, services hold application rules, repositories handle persistence, and entities represent stored data. This makes changes easier to locate and reduces coupling.”')

# COCOMO / scrum
d.add_heading('4. COCOMO and Scrum in simple terms',level=1)
d.add_heading('COCOMO calculation',level=2)
p('COCOMO estimates software effort and development time from code size and project mode. The lecture gives Basic COCOMO 1981. The presentation assumes Organic mode for a small, familiar business application.')
table(['Input or result','Value','Meaning'],[
('KLOC','1.749','1,749 counted source lines ÷ 1,000.'),
('Organic effort equation','E = 2.4 × KLOC^1.05','E is effort in person-months.'),
('Effort','4.32 person-months','2.4 × 1.749^1.05 ≈ 4.3166.'),
('Organic schedule equation','D = 2.5 × E^0.38','D is nominal duration in months.'),
('Duration','4.36 months','2.5 × 4.3166^0.38 ≈ 4.3581.')], [1.7,2.1,3.4])
p('Important limitation: the code count is for the current application as a whole. The project is an extension, so the number does not tell us how much work remained for only the new features. A proper estimate of the enhancement work would count its new or changed code. Present 4.36 months as a rough model estimate, not an actual measured duration.')
p('COCOMO and Scrum answer different questions. COCOMO estimates effort and nominal duration. Scrum organizes work into short iterations. The requested calendar plan is 19 October to 10 December, about 1.7 months. It is shorter than the nominal estimate for the full codebase.')
d.add_heading('Scrum dates and roles',level=2)
table(['Dates','Plan'],[
('19 Oct–1 Nov','Sprint 1: backlog refinement, account/profile flows and localization foundation.'),
('2–15 Nov','Sprint 2: units, measured stock use and expiry reminders.'),
('16–29 Nov','Sprint 3: waste history and inventory-based menu suggestions.'),
('30 Nov–10 Dec','Release sprint: integration, acceptance review, fixes, demo and assessment evidence.')],[1.6,5.6])
p('The final release sprint lasts 11 calendar days because the requested end date is 10 December. Do not describe it as a full two-week sprint.')
p('Sabind: application coding. Harsha: ScrumDesk/backlog, acceptance review, documentation and evidence. A sprint should end with a review of working software and a short retrospective about what to improve.')

# Git screenshots and q&a

d.add_heading('5. Git screenshots and evidence',level=1)
p('Take two screenshots from your real GitHub repository:')
bullets(['Branches screenshot: open the repository and its branch list. Keep the repository name and branch names visible.','Commits screenshot: open the commit history. Keep commit message, author and date visible.'])
p('To add them to slide 13: in PowerPoint select the placeholder, choose Insert → Pictures → Picture from File, select the screenshot, resize it to fit, and remove the placeholder text. If using two images, place one for Branches and one for Commits. Do not crop out names or dates needed to show the evidence.')
p('The checked working tree contained uncommitted feature changes. A GitHub screenshot cannot show local uncommitted edits. First commit the feature changes on a clearly named branch, then push the branch. Only then capture evidence that attributes those commits to the correct contributor.')

d.add_heading('6. Likely lecturer questions',level=1)
qas=[
('What did the original system do?','It supported user accounts and food inventory with expiry dates and quantities. Users could search or filter their food records.'),
('What problem does your update solve?','It makes the interface available in English and Japanese, tracks discarded food, and suggests meals using inventory the user already has.'),
('How does partial consumption work?','The user enters the amount used. The service checks that it is positive and does not exceed current stock, then stores the remainder.'),
('How do you stop milk being stored as one piece?','The food record includes a numeric quantity and a separate unit such as mL or L. The UI displays the chosen unit with the number.'),
('What is the difference between consuming food and recording waste?','Consumption means food was used. Waste means food was discarded. Waste creates a history event and reduces the active inventory amount.'),
('Why is waste recording transactional?','Stock reduction and history creation belong together. If one step fails, the transaction prevents only half of the operation from being saved.'),
('What happens if the AI provider is not configured?','The local ingredient matcher can still provide suggestions. The external provider is optional.'),
('What does «include» mean here?','The included use case is required. Code verification is a required part of completing password reset.'),
('What does «extend» mean here?','It represents optional extra behaviour. AI-assisted suggestions extend standard menu suggestions when that option is available.'),
('Why use a service layer?','Business rules stay in one place instead of being mixed into web controllers or the page. That improves cohesion and makes the code easier to change.'),
('What does COCOMO estimate?','It estimates effort and nominal software development duration from size and a selected project mode.'),
('Does COCOMO say this project takes exactly 4.36 months?','No. It is a rough estimate based on 1.749 KLOC and the Organic mode assumption. It estimates the full counted codebase, not verified remaining enhancement work.'),
('How does Scrum fit the two-month period?','The team plans work in short sprints, reviews a working increment and adjusts the backlog. The requested calendar dates are the project plan; COCOMO is a separate estimate.'),
('Who did the coding?','Sabind is assigned all application coding. Harsha supports ScrumDesk, backlog, acceptance review and documentation.'),
('How do you prove individual contributions?','Use Git commits on named branches with correct authors, plus ScrumDesk and contribution records for planning and documentation. The current feature changes need commits before Git history can prove authorship.'),
('Why are there old names in Git history?','The repository includes fork/upstream history from earlier development. Those authors should not be presented as contributors to the new features unless the commit shows that work.')]
for q,a in qas:qna(q,a)

d.add_heading('7. Final revision checklist',level=1)
bullets(['Explain the old system before the new features.','Use the diagram itself as evidence; do not claim it shows a component or actor that is absent.','Remember E means person-month effort and D means nominal calendar duration.','Say Organic mode is an assumption.','Be honest that COCOMO uses the current codebase size, not only the enhancement code.','Only show GitHub commits after the new changes are committed and pushed.','Practise the one-minute explanation and the five-step live demo.'])
d.add_heading('Sources to revise',level=2)
p('Presentation: Smart Refrigerator Manager Assessment Explained. Project: README.md; docs/02-existing-system-analysis.md; docs/03-requirements.md; docs/04-system-design.md; docs/05-scrum-and-project-management.md; source packages under src/main/java/com/example/springphoto. Estimation: supplied CN7021 Lecture 6 COCOMO slides. Diagrams: the original student-supplied use case, class and sequence images.')

# Footer
for section in d.sections:
 f=section.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER
 run=f.add_run('Smart Refrigerator Manager · Presentation study guide');run.font.name='Arial';run.font.size=Pt(8);run.font.color.rgb=RGBColor(100,110,104)
d.save(out);print(out)
