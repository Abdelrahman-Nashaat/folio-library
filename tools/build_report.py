"""Rebuild the editable engineering report with python-docx. Export as PDF in Word."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

out = Path(__file__).resolve().parents[1] / "docs" / "report"
out.mkdir(parents=True, exist_ok=True)
doc = Document()
doc.core_properties.author = "Folio"
doc.core_properties.title = "Folio library management system"
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
for style, size in [('Normal',12), ('Title',19), ('Heading 1',16), ('Heading 2',13), ('Header',10), ('Footer',10)]:
    st = doc.styles[style]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor.from_string('151D22')
    st.font.bold = style.startswith(('Heading', 'Title'))
    for el in st.element.xpath('./w:rPr/w:rFonts'):
        for att in list(el.attrib):
            if 'theme' in att.lower():
                del el.attrib[att]
    for el in st.element.xpath('./w:pPr/w:pBdr'):
        el.getparent().remove(el)
    pf = st.paragraph_format
    pf.space_before = Pt(10 if style == "Heading 2" else 0)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.1

def label(p, s):
    r = p.add_run(s)
    r.font.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor.from_string('166557')

label(sec.header.paragraphs[0], 'FOLIO          /          CCE 418                                       TANTA UNIVERSITY')
ft = sec.footer.paragraphs[0]
ft.alignment = 1
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'),'PAGE')
ft._p.append(field)
p = doc.add_paragraph
def page(section, title):
    line = p()
    line.paragraph_format.page_break_before = True
    label(line, section.upper())
    doc.add_heading(title, 1)

def h(title):
    doc.add_heading(title, 2)

def table(widths, lines, num=()):
    t = doc.add_table(rows=0,cols=len(widths))
    t.autofit = False
    for col,w in zip(t.columns,widths):
        col.width= Inches(6.5*w/sum(widths))
    borders = OxmlElement('w:tblBorders')
    for side in ('left','right','top','bottom','insideH','insideV'):
        edge=OxmlElement('w:'+side)
        for k,v in dict(val='single',sz='4',color='D9D9D9').items():
            edge.set(qn('w:'+k),v)
        borders.append(edge)
    t._tbl.tblPr.append(borders)
    for i,line in enumerate(lines):
        row = t.add_row()
        tr = row._tr.get_or_add_trPr()
        tr.append(OxmlElement('w:cantSplit'))
        if not i:
            tr.append(OxmlElement('w:tblHeader'))
        assert len(line)==len(widths), line
        for j,(cell,content) in enumerate(zip(row.cells,line)):
            fill=OxmlElement('w:shd')
            fill.set(qn('w:fill'),'214055' if not i else ('F0F5F6' if i%2==0 else 'FFFFFF'))
            cell._tc.get_or_add_tcPr().append(fill)
            par=cell.paragraphs[0]
            par.alignment=2 if j in num else 0
            par.paragraph_format.space_before=par.paragraph_format.space_after=Pt(3.8)
            par.paragraph_format.line_spacing=1.04
            par.paragraph_format.keep_with_next=not i
            run=par.add_run(content)
            run.font.size=Pt(11.5)
            run.bold=not i
            if not i:
                run.font.color.rgb=RGBColor.from_string('FFFFFF')

def grid(ws,data,nums=()):
    table(ws,[r.split('|') for r in data.splitlines()],nums)

label(p(), 'FACULTY OF ENGINEERING      /      AI ENGINEERING PROGRAM      /      2026')
doc.add_heading('Folio library management system',0)
p('Software Engineering, CCE 418     /     Fourth level, first term     /     Dr Hamed Hemeda')
h('Engineering report and feasibility study')
p('A visitor finds a book in the catalogue. Can they read it here? Can they take it home? Folio answers those questions separately. Anyone may request a reading copy at the desk. Only a registered member can borrow one, and the librarian must check the exact copy before handing it over.')
p('The course brief defines this distinction in Week 4, slide 19 and Sheet 4, question 7. The proposed solution covers one library desk on a single laptop. A browser displays the catalogue, a local application enforces lending rules and a database retains the records after the browser closes.')
h('Where to find the evidence')
grid([4,1.25,1.45],"""Engineering task|Report page|UML page
Manual activities, needs and user stories|2–3|1–2
Feasibility, alternatives and costs|4–5|3
Requirements, allocation and acceptance tests|6–7|4–6
Software architecture and domain model|8–9|7–9
Actor and object interactions for eight use cases|10–17|10–25
Review, references and implementation notes|18–19|All""")
h('Decision')
p('Proceed with a classroom pilot using fictional records. Before deploying in a real library, measure desk traffic and validate staff time savings, data protection arrangements and recovery procedures. The five-year estimate on page 5 shows when the financial case changes.')
p('UML page numbers refer to the companion Folio diagram portfolio in docs/uml. Its editable source supports changes to the models during review.')

page('01    Requirements engineering','How the manual desk works')
p('The brief describes a manual library. The reconstruction below is a scenario for requirements elicitation. The catalogue cards, paper registers and staff handovers are assumptions to check during observation. No interview or field study is claimed.')
grid([1.4,2.9,2.2],"""Activity|Current procedure to validate|Possible failure
Acquisition|Staff select and buy a title, then enter each received copy in a register.|Two copies share a title and staff confuse them.
Shelving and search|A visitor checks the catalogue. Staff check the shelf and the loans ledger.|A listing suggests a book is present while its last copy is out.
Reading room|Staff hand a copy to a visitor and put it back after use.|Another visitor requests the same copy.
Registration|Staff record the visitor’s details and issue a membership number.|An existing member registers twice.
Home loan|Staff check membership, record the copy and due date, then hand it over.|Two staff members interpret the loan policy differently.
Return|Staff locate the loan, note the return date, calculate any fee and reshelve the copy.|A missing entry leaves the member liable for a returned item.""")
h('Scope boundary')
p('Folio starts when a librarian adds a received book to the catalogue. Buying books, processing payments, moving books on shelves and managing payroll remain outside the application. A fee represents an assessment only.')
h('Role exercise for the requirements review')
p('A visitor requests the last copy for reading. A member asks to borrow it a minute later. The librarian explains who has the copy. The analyst records the decision and the developer checks FR02 and FR04 against it. Repeat after the visitor returns the copy. Ask staff how they would handle an existing reservation.')
p('Compare the manual and proposed activity diagrams on UML pages 1–2. Leave acquisition outside the automated flow.')

page('01    Requirements engineering','Wish list and user stories')
p('The following stories translate the brief and the desk exercise into user goals. The first four represent the core brief. The remaining stories fill operational gaps or propose extensions for review.')
grid([1,2,4.4],"""Story|Wish|User story
US01|Find a copy|As a visitor, I want to search by title or author so I can check availability before going to the desk.
US02|Read on site|As a visitor, I want to read a book in the library so I can use it without joining.
US03|Join the library|As a visitor, I want a membership record so I can borrow books to take home.
US04|Know the deadline|As a member, I want to know when my loan is due so I can return it on time.
US05|Close the loan|As a librarian, I want to record a return once so I can explain the final charge.
US06|Keep my place|As a member, I want to reserve an unavailable title so I get a fair turn when a copy returns.
US07|Identify each item|As a librarian, I want distinct copy identifiers so I can lend a second copy while the first is out.
US08|Review activity|As a librarian, I want a report so I can reconcile desk activity with recorded transactions.""")
h('Decisions to validate with users')
p('Staff mediate registration and circulation. A member supplies their identity at the desk and does not need a separate account. Visitors can search the catalogue without access to private member records.')
p('The proposal gives members 14 calendar days per loan, allows three concurrent loans and assesses EGP 2 per late day. A queue belongs to a title, so a waiting member can receive a suitable copy when it becomes free. These are design choices for the exercise.')
h('Deferred wishes')
p('A member portal, reminders by email and interbranch transfers would require additional identity checks or network services. They fall outside the single-desk pilot.')

page('02    Feasibility study','Can one desk run Folio?')
p('Folio introduces a purpose-built system into a manual operation. The objective is to give staff one reliable record of each copy and its current use. Acceptance requires a successful loan, return and recovery demonstration with the network disconnected.')
h('Alternatives considered')
grid([1.5,2.6,2.4],"""Option|Benefit|Constraint
Keep paper|No migration or training cost.|Staff must reconcile separate ledgers for each availability check.
Use a spreadsheet|Quick to prepare and easy to print.|Staff must maintain links, protect formulas and enforce the queue.
Adopt an existing package|May support multiple branches and integrations.|Requires a fit assessment, configuration and migration.
Build locally|Matches the course workflows and supports offline demonstration.|The team owns maintenance, backups and future changes.""")
h('Feasibility by dimension')
grid([1.45,5.05],"""Dimension|Assessment and condition for proceeding
Technical|A browser, Python and SQLite fit the one-laptop scope. Test offline startup and restart with representative data. Reassess storage for multiple desks.
Operational|Train staff on one complete cycle and keep paper fallback forms. Reconcile any fallback entries before reopening lending.
Legal and privacy|Use fictional names and records. Before live use, obtain institutional review of retention, access, licences and backup handling.
Schedule|Allow 24 hours for scope and modelling, 40 for implementation and 16 for verification. At 20 hours per week, one developer needs four weeks for this illustrative pilot.
Economic|The base estimate recovers initial costs within two years. Measure actual transaction volume before approving expenditure.""")
h('Risk owners')
p('The librarian checks stock and validates policy. The administrator tests recovery on a separate copy. The developer resolves inconsistent transactions before release.')

page('02    Feasibility study','Five-year cost and benefit estimate')
p('All figures are illustrative Egyptian pounds at constant prices. The estimate uses an existing laptop and excludes discounting. It values staff time as capacity that the library could reuse. It does not predict cash savings or staff reductions.')
grid([3.05,2.1,1.35],"""Cost item|Basis|EGP
Development and testing|80 h × 100|8,000
Training|8 h × 75|600
Data entry and switchover|12 h × 75|900
Additional hardware and licences|Existing equipment|0
Initial total|Once|9,500
Maintenance and upgrades|12 h × 100 per year|1,200
Repairs and backup media|Annual allowance|600
Downtime|4 h × 75 per year|300
Recurring total|Each year|2,100""",(2,))
h('Base case')
p('At 20 transactions per day over 240 days, saving 1.5 minutes each frees 120 hours a year. At EGP 75 per hour, that time is worth EGP 9,000 per year. Annual net value is EGP 6,900. Simple payback takes 9,500 ÷ 6,900 ≈ 1.38 years.')
grid([2,1.6,1.45,1.6],"""Desk traffic|5-year benefit|5-year cost|Net value
10 per day|22,500|20,000|2,500
20 per day|45,000|20,000|25,000
30 per day|67,500|20,000|47,500""",(1,2,3))
h('Sensitivity and recommendation')
p('The base benefit–cost ratio is 45,000 ÷ 20,000 = 2.25. At 1.5 minutes saved, the desk needs at least nine whole transactions per day to cover costs over five years. At 20 daily transactions but only 0.5 minutes saved, the five-year benefit drops to EGP 15,000. Time a sample of manual and digital loans before committing funds.')

page('03    Specification','Grouped requirements and acceptance criteria')
p('Each functional requirement describes one outcome. The librarian operates the staff desk for visitors and members. An administrator also has the authority to inspect the audit history and recover the database.')
grid([1.4,1,4.5],"""Group|ID|Required behaviour
Catalogue|FR01|The system shall let a visitor find a title by title or author and see whether copies are available.
Catalogue|FR07|Staff shall be able to add titles and additional copies. The system shall assign each copy a distinct identifier.
Members|FR03|The system shall let staff register a visitor and issue a member identifier usable at checkout.
Reading|FR02|Staff shall be able to start and finish an on-site reading for one copy without requiring membership.
Loans|FR04|The system shall issue an eligible member a free copy for 14 days, subject to the three-loan limit and queue order.
Loans|FR05|Staff shall be able to close an active loan once and determine the fee at EGP 2 per late calendar day.
Queue|FR06|Staff shall be able to queue members against an unavailable title. The earliest pending request has priority.
Reporting|FR08|Staff shall be able to review circulation figures and export a CSV report for reconciliation.""")
h('Quality requirements')
grid([1.1,1.65,4.55],"""ID|Quality|Acceptance criterion
NFR01|Offline operation|Complete a checkout and return with the laptop disconnected. Verify the record after restart.
NFR02|Access control|A visitor cannot issue a loan. A librarian cannot restore a backup or open the administrator audit log.
NFR03|Integrity|Two attempts to use a single free copy leave at most one open loan or on-site reading.
NFR04|Usability|Complete a search in Arabic and English. Confirm that the Arabic view reads right to left.
NFR05|Recovery|Restore a known snapshot and verify its member and loan records against the original sample.""")

page('03    Specification','Requirements traceability and iterations')
p('Each row links a user story to its primary requirement and a repeatable acceptance test. Secondary dependencies appear in the last column. The iteration plan follows a planning phase and three working increments, as in the two-phase process discussed in Week 3, slide 13.')
grid([.68,1.43,2.1,.89,1.95],"""Iter.|Story / FR|Use case|Test|Depends on
1|US01 / FR01|UC01 Search|T01|Catalogue data
1|US03 / FR03|UC03 Register|T03|Staff access
1|US07 / FR07|UC07 Inventory|T07|Staff access
2|US02 / FR02|UC02 Reading|T02|FR01, FR07
2|US04 / FR04|UC04 Borrow|T04|FR03, FR07, FR02
2|US05 / FR05|UC05 Return|T05|FR04
3|US06 / FR06|UC06 Reserve|T06|FR03, FR04, FR05
3|US08 / FR08|UC08 Reports|T08|FR04, FR05""")
h('Iteration exit criteria')
p('1. Add two copies of the same title, locate the title by author and register a borrower. The visitor should be able to search without access to registration.')
p('2. Record an on-site reading, reject a conflicting loan and release the copy. Issue and return that copy. Check all three dates and the fee calculation.')
p('3. Apply the reservation rule to checkout and return. Repeat T04 and T05 with a queue. Reconcile the report, then verify administrative recovery and optional features.')
h('Cross-cutting acceptance checks')
grid([1.6,4.9],"""Quality test|Scenarios to repeat
Q01 / NFR01|Run T04 and T05 offline, restart and inspect the returned loan.
Q02 / NFR02|Try a staff action as a visitor, then try to restore as a librarian. Both operations must fail.
Q03 / NFR03|Submit a loan and reading for the same free copy in two tabs. Verify mutual exclusion.
Q04 / NFR04|Repeat T01 after changing language. Compare identifiers.
Q05 / NFR05|Back up, add a test member, restore, then verify that only the later addition has disappeared.""")

page('04    Architecture','A local application with four responsibilities')
p('Folio is an interactive, persistent information system. It uses a layered client–server design on one computer. The browser sends requests to Flask, and SQLite stores the library records on the same laptop. Losing internet access does not interrupt a desk transaction.')
grid([1.45,2.85,2.2],"""Layer|Responsibility|Example
Presentation|Render HTML, show forms and print information. Jinja prepares the views.|The checkout form displays the selected copy.
Request handling|Read session identity, enforce role restrictions and translate input into a request.|The route rejects an unauthorised submission.
Library service|Apply lending rules and decide whether the requested transition is valid.|A fourth open loan is refused.
Persistence|Store records, retrieve current state and commit related changes together.|A committed loan survives restart.""")
h('Why these boundaries matter')
p('A printed membership card and a form can provide the same member identifier. Both lead to the same lending decision. A QR symbol carries an identifier. It does not grant membership or permission to borrow.')
p('Putting the loan limit in the browser alone would let another interface submit a fourth loan. Keeping the rule with the lending operation gives each entry point the same result. This is an example of high cohesion and low coupling.')
h('System hierarchy and data flow')
p('Catalogue and membership supply the identifiers used by circulation. Reading, loans and reservations share inventory state. Reports read the resulting records. Administration protects the stored data and provides an audit history. See UML pages 3 and 7.')
h('Design trade-off')
p('The single computer keeps setup and demonstration simple. Its failure can interrupt the whole desk. A separate backup and a tested restore procedure reduce that risk. A second branch would require another deployment and concurrency review.')

page('04    Domain model','Why a book and a copy are separate')
p('Consider one title with two physical copies. A member can have the first at home while a visitor reads the second at the library. A single availability flag on the title cannot describe those two facts. The catalogue therefore separates bibliographic details from the items that circulate.')
grid([1.45,2.5,2.55],"""Concept|Distinguishing information|Relationship
Book|Title, author and classification|One title groups its physical copies.
Copy|A separate item identifier|Each item belongs to exactly one title.
Member|Member identifier and name|A member can have many loans and reservations over time.
Loan|Issue date, due date and optional return date|One member borrows one copy. An open loan has no return date.
Reading|Start and finish times|A session records copy use without identifying a visitor.
Reservation|Queue order and request identity|One member waits for a title, independent of a particular copy.
Staff|Identity and role|Staff operate the desk. Administrators have extra permissions.
Audit|Event and time|Events record actions for later review.""")
h('Rules that constrain the class diagram')
p('An item may have many historic loans and readings, but only one of them may remain open at any moment. The desk must also respect the first pending request before allowing on-site use. Queue position is a property of a request against the title.')
p('A loan is a separate concept because the same member can borrow the same copy again on a different date. The dates describe the transaction. The author name describes a book and needs no independent lifecycle in this prototype.')
h('Mapping to storage')
p('The conceptual diagram on UML page 8 describes business meaning. The schema on page 9 shows how identifiers connect stored records. The service must also enforce time-dependent constraints such as a member’s current loan count.')

def case(n, title, pre, begin, end, foreground, background, test):
    start=8+2*n
    page(f'05    Interactions      /      FR{n:02}      /      Iteration {[1,2,1,2,2,3,1,3][n-1]}', f'UC{n:02}   {title}')
    p(pre)
    p(f'This use case begins when {begin}. It ends when {end}.')
    h('Actor–system interaction model (ASIM)')
    grid([3.2,3.3], 'Actor action|System response\n'+foreground)
    h('Object interaction model (OIM)')
    p(f'The analysis and design sequence diagrams on UML pages {start}–{start+1} follow this exchange. Message names describe responsibilities in the design.')
    grid([1.55,2.6,2.35], 'Sender|Receiver and request|Data or result\n'+background)
    h(f'T{n:02}   Acceptance test')
    p(test)

case(1, 'Search the catalogue',
    'A visitor wants to know whether a title is available. The catalogue contains a title with at least one physical copy. Public search requires no staff session.',
    'the visitor opens the catalogue', 'the visitor can see the matching titles and availability',
    """1. Open the public catalogue.|Display the search control and available catalogue entries.
2. Enter part of a title or an author name and search.|Show matching titles, their authors and availability.
3. Change the search terms.|Update the matches for the revised query.""",
    """Browser|Ask the catalogue route to search.|Search text.
Route|Ask the library service to find titles.|Normalised query.
Library service|Read titles, copies and current use from SQLite.|Candidate records and inventory state.
Library service|Return matching records to the route.|Ordered results and availability.
Route|Render the results in the browser.|A public catalogue without member details.""",
    'Add a distinctive title and author in UC07. Search by author and confirm the title appears. Lend the only copy and repeat the search. The same title must remain visible with no free copy. An unknown term with no related concepts should return no results.')

case(2, 'Record in-library reading',
    'A visitor wants to consult a book on site. A librarian is signed in and has a free copy with no waiting list. The visitor does not need a membership number.',
    'the librarian selects a copy for on-site use', 'the librarian finishes the reading and the copy is free again',
    """1. Open the reading workflow.|Show the copy identifier field.
2. Enter the copy identifier and start reading.|Confirm on-site use and show an active reading.
3. When the copy comes back, finish the reading.|Close the reading and update availability.""",
    """Browser|Send a reading request to the desk route.|Copy identifier.
Route|Ask the library service to start a reading.|Authorised request.
Library service|Check current use and record the start in SQLite.|One open reading for the copy.
Browser|Send the finish request through the route.|Active reading reference.
Library service|Close the active reading in SQLite and return the result.|End time and released copy.""",
    'Start a guest reading for a free copy. Try to issue it as a home loan in another tab. The loan must fail. Finish the reading and confirm the same copy is free. There must be no loan or fee for the guest.')

case(3, 'Register a member',
    'A visitor wants to take books home. The librarian has signed in and obtained the visitor’s registration details. Use fictional details during the demonstration.',
    'the librarian opens member registration', 'the librarian has an identifier for the new member',
    """1. Open the members area.|Show the registration form.
2. Enter the requested details and save.|Confirm registration and identify the new member.
3. Open the membership card.|Display a printable card with the member’s identifier.""",
    """Browser|Send the registration form to the member route.|Name and unique email address.
Route|Ask the library service to register the visitor.|Permitted staff request.
Library service|Create the member record in SQLite.|New member identifier.
Route|Render the member information for the browser.|A record that can be used for borrowing.
Card view|Encode the member identifier for printing.|QR symbol and readable details.""",
    'Register a new test visitor. Check the name on the card against the saved record. Use the identifier to issue an eligible loan. A second visitor with a different email but similar name must have a distinct identifier.')

case(4, 'Borrow a copy',
    'The librarian has signed in. The member is active, has fewer than three loans open and has no copy of this title. The item is free. Any queue must start with this member.',
    'the librarian starts checkout', 'the librarian sees the new loan and its deadline',
    """1. Open the borrowing workflow.|Request the member and copy identifiers.
2. Supply the identifiers and issue the copy.|Confirm the loan and show the updated circulation state.
3. Review the new loan.|Show the borrowed copy and the due date.""",
    """Browser|Submit identifiers to the checkout route.|Member and copy references.
Route|Ask the library service to issue the copy.|Staff identity and request.
Library service|Read the member, open loans, copy use and queue from SQLite.|Eligibility and priority.
Library service|Create the loan and consume any matching queue entry.|Due date 14 days after issue.
Route|Show the committed result to the browser.|Active loan and updated availability.""",
    'Issue a free copy on 1 December. The deadline must be 15 December. Try issuing that copy again and check that only one loan exists. For a member with three active loans, issuing a fourth free copy must leave the loan count at three.')

case(5, 'Return a copy',
    'A member brings a borrowed item to the desk. A librarian is signed in and the item has one active loan. Payment collection is outside the project.',
    'the librarian locates the outstanding loan', 'the loan closes and the assessed amount is visible',
    """1. Find the active loan for the returned copy.|Display the loan details and deadline.
2. Confirm the return.|Show the completed return and any applicable fee.
3. Review the updated inventory.|Show the copy released from the loan.""",
    """Browser|Send the return reference to the route.|Loan or item reference.
Route|Ask the library service to return the copy.|Staff request and current date.
Library service|Look up the active loan in SQLite.|Issue date, deadline and member.
Library service|Compute the fee and close the loan.|Maximum of zero and days late, multiplied by EGP 2.
Route|Show the outcome in the browser.|Return confirmation and amount.""",
    'Use separate loans due on 15 December. A return on 15 December costs EGP 0. A return on 18 December costs EGP 6. Repeat the second return. It must not create another charge. If a queue exists, test the next loan against UC06.')

case(6, 'Reserve an unavailable title',
    'All copies of the requested title are in use. A librarian is signed in and the requesting reader is a registered member. A member cannot queue twice or reserve a title they currently hold.',
    'the librarian starts a reservation', 'the request appears in the waiting queue',
    """1. Open the reservation workflow.|Show the title and member controls.
2. Identify the member and the unavailable title, then submit.|Confirm a pending reservation.
3. Inspect the queue.|Display waiting requests in priority order.""",
    """Browser|Send identifiers to the reservation route.|Member and title references.
Route|Ask the library service to queue a request.|Authorised request.
Library service|Check availability and existing requests in SQLite.|Inventory and pending queue.
Library service|Append the eligible request to the queue.|A new ordered reservation.
Route|Return the pending list to the browser.|The new request follows older ones.""",
    'Lend the only copy, then queue member A before B. Return the copy. Try to lend it to B first. The attempt must fail. Lend to A. Verify that the satisfied request leaves the waiting queue and B retains priority for the next checkout.')

case(7, 'Manage titles and copies',
    'A librarian has signed in and received a new title with an initial copy. Later, another physical copy arrives. Both items share bibliographic information.',
    'the librarian starts a catalogue entry', 'both copies can be distinguished in the inventory',
    """1. Open the catalogue management form.|Show fields for a title and its identifying details.
2. Save the title with its initial copy.|Display the new catalogue entry and inventory.
3. Add a second copy to the same title.|Show two individually identifiable items.""",
    """Browser|Send the title details to the inventory route.|Title, author and catalogue fields.
Route|Ask the library service to add the title.|Authorised entry.
Library service|Store the title and initial item in SQLite.|Book identity and first copy identity.
Library service|On the second request, add an item under the same book.|A distinct copy identifier.
Route|Display the resulting inventory.|One title with two copies.""",
    'Create a title with one copy, then add a second item to that title. Check that the item identifiers differ. Lend the first copy. The second must remain available and a catalogue search must still identify a single title.')

case(8, 'Review and export reports',
    'The librarian has signed in and wants to reconcile desk activity. The dataset includes an active loan and a completed return.',
    'the librarian requests a report', 'the librarian receives a CSV file for review',
    """1. Open the reporting view.|Show circulation figures computed from the records.
2. Review the loan information.|Display the recorded activity for comparison.
3. Request a CSV export.|Provide a file that can be opened in a spreadsheet.""",
    """Browser|Request figures from the reporting route.|Staff session.
Route|Ask the library service to summarise activity.|Reporting scope.
Library service|Read the loan records from SQLite.|Current and historic data.
Route|Render the summary in the browser.|Circulation figures.
Export route|Format records as a CSV download.|Column headings and data rows.""",
    'Record the open-loan count. Issue one copy and refresh the figures. The count must increase by one. Confirm that the export contains the transaction. Return the copy and check that the open count returns to its starting value.')

page('06    Review','Verification and change control')
p('T01–T08 and Q01–Q05 specify expected behaviour. They are repeatable manual tests. Use the project test suite for automated evidence and retain the run output with the version under review.')
h('Additional checks for the demonstration')
grid([1.55,4.95],"""Feature|How to verify the result
Discovery|Try “coding” and “programming”. They share a concept tag. Recommendations compare the member’s loan profile with unseen titles by cosine similarity using TF-IDF weights.
Membership card|Preview the card, decode its QR symbol and compare the identifier with the member record.
Language and theme|Switch language and theme while viewing the same record. Check that the ID and due date remain unchanged.
Audit|Make a controlled change as staff. Inspect the resulting event as administrator and confirm the activity is identifiable.
Backup|Use a disposable pilot database for Q05. Check the selected backup before replacing any working data.""")
h('A change request to rehearse')
p('Suppose the library changes the loan period from 14 to 21 days for new loans. Update FR04, the checkout rule and T04. Repeat the 1 December case with a new deadline of 22 December. Keep existing deadlines intact. Recheck UC05 to ensure the fee uses the saved due date. Review the checkout sequence and any text that names the period.')
p('Use a Git branch for the change. Inspect the diff, run regression checks and commit the rule, test and documentation together. Keep database files and backups out of source control.')
h('Course references')
p('Hamed Hemeda, Software Engineering (CCE 418), Faculty of Engineering, Tanta University, first term 2026. Requirements and feasibility follow Week 4, slides 14 and 19, Sheet 4 Q7, Week 5, slides 4–9 and 13, and Sheet 5 Q3.')
p('Use cases and design follow Week 6, slide 8, Week 7, slides 10 and 24, Sheet 7 Q5, and Week 9, slides 17–18. Interaction models follow Week 10, slides 2–10, Sheet 10 Q3, Week 11, slides 4–12, Sheet 11 Q6, and Week 12, slide 19.')

page('Appendix    Implementation','Local interfaces and decision rules')
p('Open these paths in the running app. Staff access covers librarians and administrators.')
grid([2.1,1.05,3.35],"""GET path|Access|Expected response
/api/catalog|Public|A JSON list of titles with total and available copy counts.
/api/catalog?q=code|Public|Ranked titles matching the query. The optional category and available=1 filters narrow the candidates before ranking.
/api/loans|Staff|Loan rows in JSON, including the item, borrower, due date and fee. A guest receives HTTP 403.
/export.csv|Staff|A UTF-8 loan export. Open loans include the fee as of today.
/qr/M1 or /qr/C1|Staff|An SVG symbol encoding the member or copy reference. The desk validates the actual record during use.
/backup|Admin|A signed snapshot of the seven data tables for recovery.""")
h('How recommendations work')
p('Search uses title, author, category and tags. It adds shared concepts for selected synonyms and weights terms by frequency and inverse document frequency (TF-IDF). Cosine similarity compares vectors. Literal matches gain a bonus.')
p('The profile combines previously borrowed titles and excludes them from the results. Without a borrowing history, a reader can still search the catalogue.')
h('Why stale screens cannot authorise a loan')
p('The checkout form sends the member and copy references to POST /action/borrow. The route starts a write transaction before the library service checks eligibility. The loan, queue change and audit entry commit together. A rejected checkout leaves those records unchanged.')
h('Recovery boundary')
p('Restoring replaces current records and needs the original signing key. Protect both files. The signature checks integrity but does not encrypt the snapshot.')

doc.save(out / 'Folio.docx')
