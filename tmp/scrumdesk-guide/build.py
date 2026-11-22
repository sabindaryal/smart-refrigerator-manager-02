from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

ROOT=Path.cwd(); OUT=ROOT/'output/docs/Smart-Refrigerator-ScrumDesk-Step-by-Step-Guide.docx'
doc=Document(); sec=doc.sections[0]
sec.top_margin=Inches(.68); sec.bottom_margin=Inches(.68); sec.left_margin=Inches(.72); sec.right_margin=Inches(.72)
styles=doc.styles
styles['Normal'].font.name='Aptos'; styles['Normal'].font.size=Pt(10); styles['Normal'].font.color.rgb=RGBColor(35,45,40)
styles['Normal'].paragraph_format.space_after=Pt(5)
styles['List Number'].paragraph_format.left_indent=Inches(.32); styles['List Number'].paragraph_format.first_line_indent=Inches(-.26); styles['List Number'].paragraph_format.space_after=Pt(4)
styles['List Bullet'].paragraph_format.space_after=Pt(4)
styles['Title'].font.color.rgb=RGBColor(0,0,0)
# Remove the default Title style underline/bottom rule.
try:
 ppr=styles['Title']._element.get_or_add_pPr(); bdr=ppr.find(qn('w:pBdr'))
 if bdr is not None:ppr.remove(bdr)
except Exception:pass
for name,size in [('Title',28),('Heading 1',20),('Heading 2',14),('Heading 3',11)]:
 s=styles[name];s.font.name='Aptos Display';s.font.size=Pt(size);s.font.bold=True;s.font.color.rgb=RGBColor(20,40,30)
 s.paragraph_format.space_before=Pt(12 if name!='Title' else 2);s.paragraph_format.space_after=Pt(6)
# Header/footer
header=sec.header.paragraphs[0];header.text='SMART REFRIGERATOR MANAGER  |  SCRUMDESK GUIDE';header.style='Caption';header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
for run in header.runs:run.font.color.rgb=RGBColor(0,0,0)
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.add_run('Project operating guide  •  11 November 2026  |  Page ')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)

def shade(cell,color):
 tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd');shd.set(qn('w:fill'),color);tcPr.append(shd)
def set_cell(cell,text,bold=False,color=None,size=9):
 cell.text='';p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(1);r=p.add_run(str(text));r.bold=bold;r.font.name='Aptos';r.font.size=Pt(size)
 if color:r.font.color.rgb=RGBColor(*color)
 cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
def table(headers,rows,widths=None):
 t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.style='Table Grid'
 for c,h in zip(t.rows[0].cells,headers):shade(c,'184D36');set_cell(c,h,True,(255,255,255),9)
 trPr=t.rows[0]._tr.get_or_add_trPr();rep=OxmlElement('w:tblHeader');trPr.append(rep)
 for ri,row in enumerate(rows):
  cells=t.add_row().cells
  for c,v in zip(cells,row):set_cell(c,v,size=8.5)
  if ri%2==1:
   for c in cells:shade(c,'F0F6F2')
 for row in t.rows:
  trPr=row._tr.get_or_add_trPr(); cant=OxmlElement('w:cantSplit');trPr.append(cant)
 if widths:
  for row in t.rows:
   for cell,w in zip(row.cells,widths):cell.width=Inches(w)
 doc.add_paragraph().paragraph_format.space_after=Pt(1)
 return t
def para(text='',style=None):return doc.add_paragraph(text,style=style)
def bullets(items):
 for x in items:doc.add_paragraph(x,style='List Bullet')
def nums(items):
 for i,x in enumerate(items,1):
  p=doc.add_paragraph();p.paragraph_format.left_indent=Inches(.28);p.paragraph_format.first_line_indent=Inches(-.25);p.paragraph_format.space_after=Pt(5);p.add_run(f'{i}.  ').bold=True;p.add_run(x)
def callout(title,text):
 t=doc.add_table(rows=1,cols=1);t.style='Table Grid';c=t.cell(0,0);shade(c,'EAF3EE');c.text='';p=c.paragraphs[0];r=p.add_run(title+'  ');r.bold=True;r.font.color.rgb=RGBColor(24,77,54);p.add_run(text)
 doc.add_paragraph().paragraph_format.space_after=Pt(1)
def page():doc.add_page_break()

# Cover
t=doc.add_paragraph(style='Title');t.add_run('ScrumDesk Setup and Delivery Guide')
sub=doc.add_paragraph();r=sub.add_run('Smart Refrigerator Manager');r.bold=True;r.font.size=Pt(17);r.font.color.rgb=RGBColor(24,77,54)
para('A dated end-to-end ScrumDesk plan from 23 October to 15 November 2026')
para('Prepared 11 November 2026  |  Proposed activity window: 23 October–15 November 2026')
para('')
callout('Purpose','Use this guide to create and maintain one truthful ScrumDesk project. It explains what to configure, which epics and stories to enter, how Sabind and Harsha divide the work, how to plan sprints, and what evidence is required before a card can be marked Done.')
para('Project state at preparation',style='Heading 2')
para('The repository and activity records describe the original refrigerator inventory application, a Release 2 enhancement (English/Japanese localization, waste history, inventory-aware menu suggestions and account/profile/password-reset work), and a Release 3 enhancement (eight inventory, household and dashboard capabilities). Release 3 implementation is present in the working tree and has a recorded Java 21 compile and startup check. Feature-level, two-account authorization, database-provider and end-to-end verification remain pending in the activity record. This guide does not assert that ScrumDesk has already been configured or that historic sprint ceremonies happened.')
callout('Important tracking rule','When creating the board now, use “implemented - evidence needed” for code that is present but not acceptance-verified. Only move a card to Done after evidence is attached and the team has reviewed it. Never backdate sprint completion or meeting records.')
para('Project team',style='Heading 2')
table(['Person','ScrumDesk responsibility','Application coding'],[
('Sabind Daryal','Technical input, story clarification, sprint planning, implementation evidence and demo support.','All application coding: Java models, repositories, services, controllers, browser UI, localization and integration fixes.'),
('Harsha (confirm full name and student ID)','Backlog/board upkeep, acceptance-criteria review, meeting minutes, test/evidence coordination, documentation and risk tracking.','No application coding assigned in this plan.')])
para('Confirm the official group roster, course rules, roles and individual contribution statement with the tutor. Add any other official group members; do not invent a third or fourth person. Record actual work and hours rather than treating the planned split as a signed contribution record.')

# TOC-ish
page();doc.add_heading('How to use this guide',1)
nums(['Create the ScrumDesk workspace and set the board controls in Sections 1-2.','Enter the project history, epics and backlog cards using Sections 3-5.','Plan the remaining work and run events using Sections 6-7.','Use the templates, evidence rules and current-state checklist in Sections 8-10.'])
para('This is a practical configuration manual, not proof of ScrumDesk activity. ScrumDesk menu names can differ by subscription/version; use the equivalent Project, Board, Backlog, Sprint, Member, Label, Attachment and Report controls available in your account.')

doc.add_heading('1. Create the ScrumDesk project',1)
nums([
'Open ScrumDesk using the project team account and create a new project/workspace. Use the name “Smart Refrigerator Manager”. If the current ScrumDesk board already represents another release, keep it and add release labels; otherwise create one shared project for the whole product history.',
'Add a project description: “Continue the existing Java/Spring Boot smart refrigerator inventory system. Track the original baseline, Release 2 account/localization/waste/menu work and Release 3 inventory/household improvements. Flutter QR scanning is future scope.”',
'Add Sabind Daryal and Harsha as members. Add any other official team members only after confirming them with the course tutor. Do not share passwords; use individual accounts where ScrumDesk supports them.',
'Set the project owner/product decision contact according to the real team agreement. Harsha may coordinate the board, but do not label Harsha Scrum Master or Product Owner unless the team agrees. Scrum responsibilities are team accountabilities, not just job titles.',
'Create one product backlog and a Scrum board. Use the same board for Release 2 and Release 3, with release labels, or create release filters/views within the shared project. Avoid separate boards that hide dependencies or completed work.',
'Set the cadence to two-week sprints only if it matches the team’s actual availability. If implementation is already mostly present, start with a short evidence/review sprint using actual start and end dates; do not pretend earlier sprints took place.'
])

doc.add_heading('2. Configure the board so work is traceable',1)
doc.add_heading('2.1 Workflow columns',2)
table(['Column','When a card belongs here','Required transition evidence'],[
('Product Backlog','Unrefined or not yet selected for a sprint.','Story has a clear outcome; priority and release label entered.'),
('Ready','Small enough, understood, accepted and available to start.','Acceptance criteria, owner, dependencies and evidence plan are present.'),
('In Progress','A named person is actively doing work.','Add activity note and update blocker/dependency when it changes.'),
('Code Review','Sabind’s code is ready for review.','Commit/branch link, change summary, impacted requirements, reviewer and comments.'),
('Verification','Implementation is reviewed and awaiting acceptance/security/localization checks.','Test steps, expected result, observed result, date, environment and evidence attachment.'),
('Done','All acceptance criteria passed and review completed.','Evidence attached; reviewer identified; no unresolved blocker or known defect preventing acceptance.'),
('Blocked (optional swimlane/tag)','Cannot proceed because of a named dependency, access issue or defect.','Blocker, owner, date raised, next action and review date.')], [1.25,2.8,3.1])
para('If ScrumDesk only allows one status set, use Backlog → Ready → In Progress → Review → Done and record Verification as a checklist/label. Keep Blocked visible as a flag or tag, not a way to hide stale cards.')
doc.add_heading('2.2 Labels, priorities and card fields',2)
table(['Field','Values and use'],[
('Release','R1-baseline, R2, R3, future-flutter'),('Type','Epic, Story, Task, Bug, Research, Documentation'),('Area labels','backend, frontend, security, localization, data, testing, documentation, scrumdesk'),('Priority','Must, Should, Could, Won’t-this-release, or ScrumDesk’s equivalent. Agree priorities with the team.'),('Estimate','Use one agreed scale, such as Fibonacci story points 1, 2, 3, 5, 8. Points describe relative uncertainty/size, not hours or individual productivity.'),('Owner','One accountable assignee per active card. Sabind owns implementation cards; Harsha owns board/evidence/documentation cards. Reviewer may be separate.'),('Evidence','Commit/PR, screenshot, test output, meeting minutes or accepted report section. Link to the source and date it.'),('Sprint','Set only when the team commits the story during Sprint Planning; never preassign all backlog work.')], [1.25,5.9])
callout('Work in progress','As a two-person named team with one coding owner, avoid starting many coding stories at once. Harsha can progress acceptance clarification, meeting/evidence work, localization review, and documentation in parallel, while keeping Sabind’s coding queue small.')

doc.add_heading('3. Record the project journey without inventing history',1)
para('Create a small “Project history and baseline” epic or set of backlog cards. Use the repository and dated project records to document the work stages. Put actual dates only where a commit, activity record or meeting minute confirms them.')
table(['Stage','ScrumDesk record','Status to use now'],[
('Existing system baseline','Story: inspect the inherited inventory/authentication application; record architecture, tech stack, current limitations and run instructions. Attach source/README references and baseline diagram.','Baseline established from project files; add the actual repository commit/date and confirm current behavior.'),
('Release 2 scope','Epics for localization/profile/account recovery, waste history, and menu suggestions. Track acceptance criteria and security/privacy constraints.','Implementation is described in project files; reconcile each requirement to current code and attach proof before Done.'),
('Release 3 scope','Eight feature epics: shopping, expiry reminders, quantities/units, storage guidance, household sharing, recipe controls, waste insights, inventory discovery.','Activity record says code is present; feature-level acceptance and cross-account verification remain pending.'),
('Release evidence','Stories for verification, README/developer docs, ScrumDesk exports, contribution record and assessment pack.','Keep verification items open until real test runs and dated exports are attached.')])
para('The Release 2 Agile Project Pack, Release 3 Implementation Playbook, Release 3 Development Activity Record, release plan and source repository are project inputs. Add these as ScrumDesk project attachments or external links and include revision/date. They are planning and activity documents, not exports from ScrumDesk.')

doc.add_heading('4. Add epics and stories to the product backlog',1)
para('Create epics first. Prefix every card ID so it remains unique across releases. Add a story under its epic, then split coding, review and verification tasks when a story cannot be completed and evidenced within the sprint. The catalog below is the suggested backlog structure; tune scope with the team before sprint commitment.')

doc.add_heading('4.1 Foundation and Release 2 epics',2)
table(['Epic / goal','Story cards to create','Owner split'],[
('P0 Project baseline and setup. Understand and operate the inherited product.','P0-01 Review repository and current architecture. P0-02 Confirm group roster, roles and course constraints. P0-03 Create ScrumDesk board, labels and workflow. P0-04 Capture baseline run/build evidence and known gaps.','Sabind: technical baseline. Harsha: board/requirements/minutes and roster follow-up.'),
('R2-E1 Localization and profile. Let the user use English or Japanese and persist preference.','R2-1.1 Select language on login/register/recovery/dashboard. R2-1.2 Save and restore preferred language. R2-1.3 Translate dynamic labels, validation, empty states and toasts. R2-1.4 Update display name/profile.','Sabind: implementation. Harsha: string inventory, language-switch acceptance review, screenshots.'),
('R2-E2 Waste history. Preserve disposal history and update stock correctly.','R2-2.1 Record partial/full waste with quantity, reason and timestamp. R2-2.2 Reduce stock or remove item at zero in one transaction. R2-2.3 Display user-owned history newest first. R2-2.4 Reject cross-account access.','Sabind: code. Harsha: scenarios, expected/actual evidence coordination.'),
('R2-E3 Menu suggestions. Suggest meals from positive stock.','R2-3.1 Provide local ingredient matching and ranking. R2-3.2 Apply saved preference constraints where supported. R2-3.3 Optional configured provider with local fallback and privacy note.','Sabind: service/UI/provider seam. Harsha: acceptance, privacy/risk and result review.'),
('R2-E4 Account essentials. Provide registration/profile and safe password recovery.','R2-4.1 Register with unique username/email and validated password. R2-4.2 Edit display name/language. R2-4.3 Request email OTP reset using generic response, expiry and single-use validation. R2-4.4 Document SMTP setup and development-only logging behavior.','Sabind: all code. Harsha: acceptance/security checklist and SMTP evidence collection.')])

doc.add_heading('4.2 Release 3 enhancement epics',2)
table(['Epic / story IDs','Story outcome and acceptance checklist','Coding / review responsibility'],[
('R3-E1 Shopping list\nR3-1.1 to R3-1.3','Add a named item with positive measured quantity/unit; state persists after refresh; accessible household member can mark purchased/delete; restock transfer copies item name, quantity and unit; duplicates can be removed.','Sabind codes. Harsha reviews requirements, checks evidence and tracks defects.'),
('R3-E2 Expiry reminders\nR3-2.1, R3-2.2','Save reminder window 0–30 days; dashboard shows household-visible stock due through cutoff; verify today/cutoff/cutoff+1 and changed preferences. It is in-app, not email/push.','Sabind codes. Harsha reviews boundary cases and records results.'),
('R3-E3 Quantities and units\nR3-3.1, R3-3.2','Allow supported units and up to 3 decimal places; consume only 0 < amount ≤ stock; preserve remainder; test exact-zero and unit display across inventory/waste/list.','Sabind codes. Harsha prepares representative piece, pack, kg, L and portion examples.'),
('R3-E4 Storage guidance\nR3-4.1','Differentiate fresh/packaged and cooked/leftovers; include cooked-rice advice and source link; display safety caveat and respect package labels.','Sabind implements. Harsha reviews language/readability and captures screenshots/source evidence.'),
('R3-E5 Household access\nR3-5.1, R3-5.2','Owner grants/revokes access by registered email; direct member access covers inventory, waste, shopping and recipe inputs as designed; unrelated user is denied; revocation immediately removes access. No pending invite flow.','Sabind codes server-side checks. Harsha coordinates two-account acceptance test and records evidence.'),
('R3-E6 Recipe controls\nR3-6.1','Persist diet, allergy avoid-list, servings, maximum minutes; local and configured suggestion path honor supported constraints; warn that allergy safety is not guaranteed.','Sabind codes. Harsha reviews settings, privacy text and warning evidence.'),
('R3-E7 Waste insights\nR3-7.1','Show total/count and category/reason grouping from accessible waste history; ensure update after a waste event and exclude unrelated users.','Sabind implements. Harsha reconciles displayed totals with sample data.'),
('R3-E8 Inventory discovery\nR3-8.1, R3-8.2','Combine name/category search with category/status/restock/empty/expiry filters; sort expiry/name/quantity; controls must not change stock.','Sabind codes. Harsha reviews control coverage in English/Japanese.')])

doc.add_heading('4.3 Cross-cutting delivery epics',2)
table(['Epic','Stories / tasks','Do not close until'],[
('SEC Security and privacy','SEC-01 Test unauthenticated access. SEC-02 Test owner/member/unrelated account read/write and revoke. SEC-03 Review CSRF/session settings. SEC-04 Check no OTP/API secrets in logs/source. SEC-05 Review optional AI disclosure/configuration.','Observed results and environment recorded; any risk has an owner and disposition.'),
('QA Verification and regression','QA-01 Add/execute focused unit/integration tests where available. QA-02 Execute partial quantity/waste cases. QA-03 Run language and profile paths. QA-04 Run two-account scenarios. QA-05 Check H2 and configured DB migration behavior.','Test output/record is attached; pending is not rewritten as passed.'),
('REL Release and documentation','REL-01 Update run/configuration guide. REL-02 Update system development guide and diagrams. REL-03 Record activity log and metrics. REL-04 Export ScrumDesk backlog/sprint/evidence views. REL-05 Review contribution statement/report.','All linked evidence is current, reviewed, and available to assessor/team.')])

doc.add_heading('5. Write good ScrumDesk story cards',1)
para('Keep story titles short and outcomes user-facing. Put implementation notes in the description so the story remains about value rather than a file edit. Use task checklists for coding, review, verification, translation and documentation.')
para('Story card template',style='Heading 2')
table(['Card field','Enter this'],[
('ID and title','R3-3.1 — Consume a measured amount from inventory.'),
('User story','As a user, I want to consume part of a measured food quantity so the remaining stock stays accurate.'),
('Acceptance criteria','Given 3 pieces, when I consume 1, then 2 remain. Amount must be positive and no greater than stock. Exact zero removes the active row. An invalid request changes nothing.'),
('Priority and estimate','Must; team-agreed story points. Do not equate story points to hours.'),
('Owner/reviewer','Sabind: coding; Harsha: acceptance review/evidence coordinator. Reviewer assignment must reflect real review.'),
('Dependencies','Identify endpoint/entity/profile/API dependencies and linked story IDs.'),
('Evidence checklist','Commit/PR, test data/action, expected result, actual result, date, environment, screenshot/log/test report.'),
('Definition of Done','Acceptance met, appropriate review complete, verification evidence attached, translated affected UI and docs updated, no unresolved blocker.')])
para('Use the ScrumDesk comment/activity feed to record progress as short dated facts: what changed, what remains, blocker, next action, person responsible. Keep technical implementation detail in Git commits and link the commit to the card.')

doc.add_heading('6. Plan the remaining work into sprints',1)
para('Existing documents proposed a two-week cadence and a three-sprint Release 3 plan. Those are planning suggestions, not verified sprint history. Set dates from the team’s actual meeting and assessment calendar. Given the code is already described as implemented, the practical next sprint should emphasize backlog reconciliation, review and evidence rather than pretending all implementation is future work.')
table(['Sprint','Sprint goal','Suggested selection','Exit condition'],[
('Sprint A — Reconcile and verify release state','Agree what is implemented, what is missing, and what can be accepted.','P0-01–04; inspect R2/R3 cards; split incomplete work; attach existing commit/run/compile evidence; schedule two-account and browser checks.','Every story is Backlog, Ready, In Progress, Verification or Done based on evidence. Confirm team roster/capacity.'),
('Sprint B — Core behavior and authorization','Verify high-risk data changes and access boundaries.','QA-02 quantities/waste; SEC-01/02; household sharing; shopping access; expiry boundaries. Fix defects as linked bug cards.','Record real test results and close only passed cases; known defects remain visible.'),
('Sprint C — UI, language and release review','Review localized end-to-end experience and release documentation.','R2-1.1–1.3; R3-E4, E6–E8; QA-03/04; REL-01–05.','English/Japanese screenshots, reviewed docs, current activity log, contribution record, remaining risks and board export prepared.')], [1.4,1.7,2.8,2.7])
para('If work volume or course calendar requires more time, split the goals into smaller actual sprints. Sprint Planning should select a realistic amount after checking availability; past planned dates from the older PDFs should not be copied as completed dates.')
doc.add_heading('6.1 Sprint Planning steps',2)
nums(['Review the highest-priority Ready stories and their acceptance criteria.','Agree one Sprint Goal expressed as an outcome (for example, “prove stock and access behavior before release”).','Check actual capacity, holidays, coursework deadlines, dependencies and coding bottleneck.','Select only work that can be completed, reviewed and verified; assign one accountable owner and evidence reviewer.','Record the sprint start/end date, goal, selected IDs, estimate and known risks in ScrumDesk.','Move the selected cards to the sprint and Ready; leave unselected items in the Product Backlog.'])

doc.add_heading('7. Run Scrum events and record minutes',1)
table(['Event','How the team runs it','ScrumDesk / evidence entry'],[
('Sprint Planning','Select a goal and backlog items together; clarify acceptance and capacity.','Sprint Goal, dates, selected IDs, attendees, decisions and risks.'),
('Daily coordination','Short check-in: progress toward goal, next action, impediment. A written async update is acceptable if that is the team’s working agreement.','Date and short note on each active card; blocker owner and next check.'),
('Sprint Review','Demonstrate working product behavior against accepted criteria. Invite stakeholder/tutor feedback where appropriate.','Demo date, stories shown, actual results, feedback, defects and follow-up cards.'),
('Retrospective','Discuss what helped, what hindered and one improvement to try in next sprint.','Action, owner, due date and review at next retro.')])
para('Meeting-minute template',style='Heading 2')
table(['Field','Record'],[
('Meeting','Planning / daily / review / retrospective; actual date, time and medium/venue.'),
('Attendees','Names present, apologies/absence. Use official names and IDs where required.'),
('Goal and cards','Sprint goal; IDs discussed; what was demonstrated or decided.'),
('Actions','Action, single owner, due date, linked ScrumDesk card.'),
('Blockers and risks','Description, impact, owner, mitigation, next review date.'),
('Next meeting','Actual agreed date/time/venue.'),
('Approval','Ask attendees to confirm minutes; do not sign or approve for another person.')])

doc.add_heading('8. Ownership model for Sabind and Harsha',1)
table(['Work area','Sabind Daryal','Harsha','How to record fairly'],[
('Application implementation','Performs all application coding: Java entities/repos/services/controllers, browser UI, localization integration and fixes.','No application coding assigned by this plan.','Link commits to cards; record actual time from contemporaneous logs.'),
('Requirements and acceptance','Explains implementation constraints and technical decisions.','Maintains story descriptions, acceptance criteria, test checklist and review feedback.','Comments should say what was reviewed and what evidence supports acceptance.'),
('ScrumDesk operation','Provides estimates/dependencies and updates implementation progress.','Creates/maintains epics, sprint view, meeting minutes, blockers and evidence links.','Keep edit history and actual dated meeting notes.'),
('Verification and evidence','Runs code-level checks and fixes defects; records actual outcome.','Coordinates scenarios, screenshots/logs and evidence checklist; reviews outcomes.','Do not claim Harsha wrote code/tests unless that actually happened; distinguish executing a test from coding it.'),
('Documentation and assessment','Supplies technical facts, diagrams, code paths and implementation evidence.','Coordinates structure, source list, meeting/evidence collection and review.','Contribution table must be confirmed by all official members and actual hours.')])
callout('Coursework contribution check','A two-person named allocation may not match the assignment’s required group size or equal contribution rules. Confirm the roster and assessment instructions with the tutor. The board must show real contribution; do not make the work split look equal if it was not.')

doc.add_heading('9. Definition of Ready and Definition of Done',1)
doc.add_heading('Definition of Ready',2)
bullets(['User/value statement and unique ID exist.','Acceptance criteria are clear, observable and cover important invalid/boundary cases.','Dependencies, privacy/security implications and relevant translation scope are identified.','Card is small enough for a sprint, has one accountable owner, reviewer/evidence owner and team-agreed estimate.','Test/evidence plan can be executed with available accounts, database and environment.'])
doc.add_heading('Definition of Done',2)
bullets(['All acceptance criteria are implemented and demonstrated.','Server-side authentication and owner/direct-share access rules are checked for any private data path.','Relevant happy-path, invalid-input and boundary checks have actual results recorded.','Affected English/Japanese visible strings, placeholders, validation, toasts and empty states are reviewed.','Code review, commit link, configuration/secrets review and related documentation update are recorded.','No known release-blocking defect remains hidden; unresolved issues are linked and prioritized.','A reviewer other than the coder confirms evidence where possible; if staffing prevents independent review, record that limitation.'])

doc.add_heading('10. Current board setup checklist',1)
table(['Step','Action','Complete when'],[
('1','Confirm project workspace and official group roster.','Members and roles reflect the actual team and course requirements.'),
('2','Create shared project, product backlog, board and release labels.','R1/R2/R3/future scope is distinguishable.'),
('3','Add workflow statuses, card fields and story template.','Ready/Done rules are visible to team.'),
('4','Create foundation, R2, R3, QA/security and release epics.','All feature scope maps to a unique card ID.'),
('5','Reconcile every existing feature card against repository and activity record.','Use “implemented - evidence needed” until criteria have proof.'),
('6','Create the next actual sprint and agree goal/capacity.','Dates/attendees and selected backlog recorded from real planning.'),
('7','Run verification and record observations.','Actual date, environment, result, evidence, defect link included.'),
('8','Hold review and retrospective; update actions.','Feedback and improvement owners are tracked.'),
('9','Export backlog/sprint/evidence views for assessment.','Screenshot/export shows project name, sprint dates, IDs, owners, statuses and timestamps.'),
('10','Reconcile activity, hours and contribution statements.','All members review and confirm; missing info remains marked pending.')])

doc.add_heading('11. Dated ScrumDesk plan from 23 October to 15 November 2026',1)
callout('Date and evidence rule','This is a proposed/reconstructed schedule for the requested date window. Today is 11 November 2026. For 23 October–10 November, enter a past dated activity only when a real commit, file timestamp, meeting note, screenshot or other record supports it. Otherwise enter the task now as backlog/setup work and note the actual date. The activity record supports compile/startup evidence dated 10 November; it does not prove that Scrum ceremonies happened on earlier dates.')
para('The sequence uses discovery and backlog setup from 23 October through 1 November, then one 14-day Sprint 1 from 2–15 November. This sprint goal is to reconcile the implemented releases, verify key behavior and prepare the release evidence. Dates are a working plan; the team must reconcile them against the real assessment calendar and attendance.')
table(['Date','ScrumDesk actions for that day','Owner and completion evidence'],[
('Fri 23 Oct','Project kickoff: create a project initiation note/card P0-01. Record problem, target users, product goal, existing-project continuation, named team and questions for tutor. Add a “roster/course confirmation” action.','Harsha creates minutes/backlog note; Sabind supplies technical context. Evidence: dated kickoff note if it actually occurred; otherwise record as planned and replace with actual kickoff date.'),
('Sat 24 Oct','Baseline inspection: create P0-02 “Review inherited system”. List modules, Java/Spring stack, auth/inventory behavior, database profiles, known gaps and run steps. Add baseline architecture diagram link.','Sabind documents source-backed code facts; Harsha adds links and checklist. Evidence: repository commit/README/source paths and confirmed baseline note.'),
('Sun 25 Oct','Scope boundary: create P0-03 “Confirm release scope”. Separate baseline, Release 2, Release 3 and future Flutter QR scanning. Record out-of-scope items. No meeting is assumed; use asynchronous work only if agreed.','Harsha records scope decision; Sabind checks technical feasibility. Evidence: agreed scope comment/minutes; no retrospective claim without record.'),
('Mon 26 Oct','Create ScrumDesk project “Smart Refrigerator Manager”; add description, project members, product backlog, Scrum board and repository/document links. Confirm official roster before adding anyone else.','Harsha configures board; Sabind verifies project and repo details. Evidence: project URL and setup screenshot/export.'),
('Tue 27 Oct','Configure workflow: Product Backlog, Ready, In Progress, Code Review, Verification, Done; add Blocked flag/tag. Configure release/type/area labels and priority/estimate fields. Paste Ready/Done policies into project notes.','Harsha configures and screenshots; Sabind checks work state definitions. Evidence: board configuration capture.'),
('Wed 28 Oct','Create P0 foundation epic and its cards: P0-01 repository baseline; P0-02 roster/course rules; P0-03 ScrumDesk setup; P0-04 baseline run/build and limitations. Set descriptions, assignee, priority, due/target date if real, and evidence checklist.','Harsha creates board cards. Sabind owns technical baseline and run/build evidence. Do not mark tasks Done until links are attached.'),
('Thu 29 Oct','Create Release 2 epics R2-E1 localization/profile, R2-E2 waste history, R2-E3 menu suggestions, R2-E4 account/OTP. Add stories R2-1.1…R2-4.4 from Section 4.1.','Harsha authors cards using verified scope; Sabind confirms behavior/code paths. Attach Release 2 Agile Project Pack.'),
('Fri 30 Oct','Create Release 3 epics R3-E1…R3-E8 for shopping, expiry, quantities, storage, household access, recipe controls, waste insights, filters/sorting. Add the R3 story IDs and acceptance criteria from Section 4.2.','Harsha creates stories; Sabind checks implementation boundaries. Attach Release 3 playbook and activity record.'),
('Sat 31 Oct','Backlog refinement: split coding/review/verification/docs tasks beneath stories. Add dependencies, risk links, localization scope and security notes. Identify exact acceptance evidence for each Must story.','Harsha updates cards; Sabind clarifies API/entity/service dependencies. Evidence: refined backlog export/change history.'),
('Sun 1 Nov','Async refinement only if agreed: review duplicates, missing translations, risks, test data and readiness. Keep unrefined cards in Product Backlog; do not create a meeting record without one.','Both review assigned parts. Evidence: actual board comments only.'),
('Mon 2 Nov','Sprint Planning: create Sprint 1 with actual start/end dates 2–15 Nov if the team agrees. Goal: “Reconcile implemented Release 2/3 scope, verify high-risk user flows, and prepare an honest evidence-backed release review.” Select realistic cards and set owners.','Both agree goal/capacity; Harsha records planning minutes and selected IDs; Sabind confirms technical scope. Attach sprint screenshot.'),
('Tue 3 Nov','Verify measured quantity behavior: prepare positive, fractional, exact-stock, over-stock, zero/negative and unit cases. Create QA bug cards for failures. Link R3-3.1/3.2; do not mark verified until actual test.','Sabind runs/fixes code checks; Harsha records inputs, expected and observed outcome, date/environment.'),
('Wed 4 Nov','Verify waste history: partial waste, full waste, history snapshot, totals and transaction rollback/access scenarios. Link R2-2.1…2.4 and R3-7.1.','Sabind owns code and service evidence; Harsha coordinates evidence and cross-checks counts. Any unrun scenario remains Pending.'),
('Thu 5 Nov','Verify account/profile/localization flows: signup validation, login/logout, profile language persistence, English/Japanese labels and password reset flow. Create issues for untranslated placeholders/errors or OTP delivery gaps.','Sabind implements fixes; Harsha reviews language coverage and captures both-language screens. Record SMTP test only if performed.'),
('Fri 6 Nov','Verify menu suggestions and privacy constraints: local no-key results, inventory matching, saved preferences, provider fallback if safely configured. Confirm privacy notice and allergy limitation text.','Sabind handles provider/local behavior; Harsha reviews preference acceptance/privacy copy. Do not send real inventory to an external provider without approved setup.'),
('Sat 7 Nov','Verify household sharing with two test accounts: before grant, after grant, member mutation, unrelated account, and after revoke. Create a linked defect for each unauthorized read/write.','Sabind fixes server-side access checks; Harsha coordinates accounts and records sanitized request/result evidence. If unavailable, keep all cases Pending.'),
('Sun 8 Nov','No required meeting. If agreed, async review of shopping, restock transfer and expiry boundary cases; update cards with evidence or blockers. Avoid weekend work claims unless it happened.','Harsha updates evidence/status based on actual observations; Sabind handles fixes if assigned.'),
('Mon 9 Nov','Verify shopping list, filters/sorting, expiry reminders and storage guidance. Confirm quantities/units display consistently; verify reminders are dashboard-only. Check cooked-food guidance source link and caveat.','Sabind implements corrections; Harsha executes/reviews acceptance checklist and screenshots.'),
('Tue 10 Nov','Attach recorded implementation evidence from the Development Activity Record: Java 21 compile, JavaScript syntax checks, diff hygiene, startup on 8081 and login HTTP 200. Link each check to relevant cards; mark this as build/startup evidence only.','Harsha attaches dated activity record; Sabind confirms command/environment details. Do not use this evidence to close feature-level tests.'),
('Wed 11 Nov','Current reconciliation checkpoint: update every R2/R3 card using evidence. Code described as present but lacking acceptance proof goes to Verification or “implemented - evidence needed”, not Done. Add remaining issues and prioritize through Nov 15.','Harsha maintains board; Sabind confirms code state. Evidence: dated current-state export and list of pending tests.'),
('Thu 12 Nov','Close highest-priority test gaps where possible: unauthorized access, consume/waste boundaries, locale switching, OTP edge cases and database profile checks. Attach real outputs. Create separate defect cards with severity/owner.','Sabind runs/fixes; Harsha logs observed results and checks traceability. Time-limited/unavailable cases stay Pending with owner/date.'),
('Fri 13 Nov','Sprint Review/demo: demonstrate only flows that work now; walk acceptance criteria for each selected card; collect tutor/stakeholder feedback and create follow-up stories. Do not call untested behavior complete.','Both attend if actually held. Harsha records attendees, stories shown, feedback/actions; Sabind demonstrates code. If not held, schedule and do not backdate.'),
('Sat 14 Nov','Retrospective and release documentation: record what helped/hindered and one improvement with owner/date. Reconcile contribution/hours, update activity record, release notes, known risks and open verification.','Harsha prepares minutes/docs; Sabind supplies code/technical facts. Each participant reviews contribution record.'),
('Sun 15 Nov','Sprint closeout: review Done criteria card by card, keep incomplete work open, export backlog/sprint/report views and archive dated evidence. Create next-sprint backlog for remaining tests/defects.','Harsha exports board and minutes; Sabind confirms technical items. Final evidence must show actual statuses, owners, dates and pending work.')], [0.88,4.0,2.3])

doc.add_heading('11.1 Exact steps for creating an epic',2)
nums(['Open the Smart Refrigerator Manager project and choose Backlog or Epics; select Add Epic/Create Epic.','Set a unique ID and title, for example “R3-E5 Household access”.','Write the goal in one sentence describing the user/business outcome. Add scope and exclusions (for R3-E5: direct sharing with an existing registered account; no invitation acceptance flow).','Add a measurable epic-level outcome and link requirements/source records. Set release label, priority, target sprint/release only if agreed, and epic coordinator.','Create child stories from the story catalog. Link dependencies and identify security/localization/testing tasks.','Save, review the epic with Sabind and Harsha, then export/screenshot the epic and child-story view. Keep an epic open while any required child story remains incomplete.'])

doc.add_heading('11.2 Exact steps for creating a story',2)
nums(['Choose the parent epic and select Add Story. Use the stable ID, such as R3-5.1, followed by a short outcome title.','Write: “As a [user], I want [capability], so that [benefit].” Keep design/implementation specifics in a separate technical note.','Write acceptance criteria as numbered Given/When/Then checks. Include success, invalid input, boundaries, access control, persistence, and relevant English/Japanese UI behavior.','Set priority, team-agreed story-point estimate, release label and dependencies. Do not convert points to hours.','Assign the coding owner (Sabind for application code) and name a reviewer/evidence coordinator (Harsha where appropriate). Assign one accountable owner to each child task.','Add a checklist: implement; review code; verify acceptance; review security/localization; update docs; attach commit/test/screenshot evidence.','Move to Ready only after the Definition of Ready is met. Put in a sprint only during Sprint Planning.'])

doc.add_heading('11.3 Exact steps for creating and assigning tasks',2)
nums(['Open the story and add child tasks with clear verbs and deliverables: “Implement…”, “Review…”, “Verify…”, “Capture…”, “Update…”. Avoid vague tasks such as “work on feature”.','Assign implementation tasks to Sabind. Assign ScrumDesk upkeep, acceptance review, minute taking, documentation coordination and evidence collection to Harsha. Do not assign coding to Harsha in this plan.','For each task add: owner, estimate/actual hours separately, due date based on the real sprint, dependency, acceptance/output, label and evidence link. Keep estimates separate from actual logged hours.','Move a task through the board when its work changes state. Add a short dated comment for progress, blockers and next action. Link commits/branches to coding tasks and test run/screenshots to verification tasks.','When work is blocked, set Blocked, record the cause, blocker owner, date, next action and review date. When unblocked, return it to its prior active state and leave a resolution note.','At review, the assignee demonstrates the output. Reviewer records accepted/rejected criteria and evidence. Only then close the task; story Done requires all child work and story acceptance criteria complete.'])

doc.add_heading('11.4 Daily board hygiene and sprint close',2)
bullets(['At each working check-in, inspect active cards, blockers, due dates and sprint goal; update only what changed.','Keep the product backlog prioritized. New work enters Backlog first; mid-sprint changes are discussed and recorded rather than silently inserted.','During review, compare the sprint goal and each story’s acceptance criteria with the running product. Record feedback as backlog cards.','During retrospective, choose one specific process improvement and assign an owner and date.','At sprint close, export the board with sprint name, goal, dates, card IDs, owners, statuses and timestamps. Save meeting minutes and evidence in the project folder.','Carry incomplete stories to the next sprint only after re-estimating/reconfirming priority; do not change an incomplete card to Done to improve completion statistics.'])

doc.add_heading('Appendix A. Suggested ScrumDesk card IDs',1)
table(['Epic','IDs','Theme'],[
('P0','P0-01…P0-04','Project setup and inherited baseline'),
('R2-E1','R2-1.1…R2-1.4','Localization/profile'),
('R2-E2','R2-2.1…R2-2.4','Waste history'),
('R2-E3','R2-3.1…R2-3.3','Menu suggestion'),
('R2-E4','R2-4.1…R2-4.4','Registration/account/OTP'),
('R3-E1','R3-1.1…R3-1.3','Shopping list'),
('R3-E2','R3-2.1…R3-2.2','Expiry reminders'),
('R3-E3','R3-3.1…R3-3.2','Quantities and units'),
('R3-E4','R3-4.1','Storage guidance'),
('R3-E5','R3-5.1…R3-5.2','Household sharing'),
('R3-E6','R3-6.1','Recipe controls'),
('R3-E7','R3-7.1','Waste insights'),
('R3-E8','R3-8.1…R3-8.2','Inventory discovery'),
('SEC / QA / REL','SEC-01…05; QA-01…05; REL-01…05','Security, validation and release evidence')])

doc.add_heading('Appendix B. Source records to attach or link',1)
bullets(['Repository and README: current source, local run instructions and documented environment profiles.','Release 2 Agile Project Pack: initial localization, waste, menu, account and OTP scope, with initial ScrumDesk-ready backlog.','Release 3 Implementation Playbook: eight enhancement epics, story acceptance criteria, sprint proposal and contribution allocation.','Release 3 Development Activity Record: stated completed activities, prior compilation/startup evidence and still-pending checks.','System Development Guide and assessment working draft: code map, architecture, diagrams, requirements and evidence checklist. Create live ScrumDesk exports and dated minutes as evidence; planning PDFs alone do not prove board activity.'])


# Set document metadata
props=doc.core_properties;props.title='ScrumDesk Final Step-by-Step Plan - Smart Refrigerator Manager' ;props.subject='Dated ScrumDesk plan, epic/story/task creation, assignments and Agile activities for 23 October to 15 November 2026';props.author='Smart Refrigerator Manager Project Team'
doc.save(OUT)
print(OUT)
