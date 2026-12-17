"""Rebuild Folio.drawio and its vector PDF companion with Python and PyMuPDF."""
import math
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement as sub, ElementTree
import pymupdf as pdf

out = Path(__file__).resolve().parents[1] / "docs" / "uml"
out.mkdir(exist_ok=True, parents=True)
atlas = Element("mxfile", host="app.diagrams.net")
doc = pdf.open()
ink, teal, gray = "#142E41", "#006D64", "#597182"
mint, sky, pale, white, rust = "#DDF4ED", "#EDF4FA", "#B7CAD4", "#FFFFFF", "#AA4A25"
W, H = 1320, 860
toc = []

def color(s):
    return tuple(int(s[i:i+2],16)/255 for i in (1,3,5)) if s else None

def cell(value, style, x,y,w,h, edge=False):
    kind = {"edge":"1"} if edge else {"vertex":"1"}
    c = sub(root, "mxCell", id=str(len(root)), value=value, style=style, parent="1", **kind)
    return sub(c, "mxGeometry", {"as":"geometry", **({"relative":"1"} if edge else
        dict(x=str(x),y=str(y),width=str(w),height=str(h)))})

def node(x,y,w,h,s="",size=18,fill=white,stroke=teal,fg=ink,bold=False,shape="rect",align="center"):
    font = "hebo" if bold else "helv"
    lines = s.splitlines()
    while max([pdf.get_text_length(line,fontname=font,fontsize=size) for line in lines] or [0]) > w-8:
        size -= .25
    assert size>=12, (size,s)
    assert h >= size * (len(lines)*1.2-.2),s
    st = {"rect":"rounded=0","round":"rounded=1;arcSize=24","circle":"ellipse","diamond":"rhombus"}[shape]
    cell(s, f"{st};fontSize={size};fontFamily=Helvetica;fontStyle={int(bold)};strokeWidth=1.5;strokeColor={stroke or 'none'};fillColor={fill or 'none'};fontColor={fg};align={align};spacing=0;spacingLeft={int(align=='left')*4};",x,y,w,h)
    args = dict(color=color(stroke),fill=color(fill),width=1.5)
    r=pdf.Rect(x,y,x+w,y+h)
    if fill or stroke:
        if shape=="circle": pg.draw_oval(r,**args)
        elif shape=="diamond": pg.draw_polyline([(x,y+h/2),(x+w/2,y),(x+w,y+h/2),(x+w/2,y+h),(x,y+h/2)],**args)
        else: pg.draw_rect(r,radius=.12 if shape=="round" else None,**args)
    for i,line in enumerate(lines):
        a=pdf.get_text_length(line,fontname=font,fontsize=size)
        px=x+4 if align=="left" else x+(w-a)/2
        py=y+h/2+size*(.34+(i-(len(lines)-1)/2)*1.2)
        pg.insert_text((px,py),line,fontsize=size,fontname=font,color=color(fg))

def txt(x,y,w,h,s,size=18,fg=ink,b=True,left=False):
    node(x,y,w,h,s,size,None,None,fg,b,align="left" if left else "center")

def line(*points, arrow=True, dotted=False, co=teal, width=1.8):
    x,y=points[-1]
    a,b=points[-2]
    end="open" if dotted else "block"
    g=cell("",f"endArrow={end if arrow else 'none'};endSize=9;strokeColor={co};strokeWidth={width};dashed={int(dotted)};",0,0,0,0,True)
    for key,(p,q) in zip(["sourcePoint","targetPoint"],[points[0],points[-1]]):
        sub(g,"mxPoint",{"as":key,"x":str(p),"y":str(q)})
    if len(points)>2:
        arr=sub(g,"Array",{"as":"points"})
        for p,q in points[1:-1]: sub(arr,"mxPoint",x=str(p),y=str(q))
    pg.draw_polyline(points,color=color(co),width=width,dashes="[6 5] 0" if dotted else None)
    if arrow:
        t=math.atan2(b-y,a-x)
        pts=[(x+11*math.cos(t+i),y+11*math.sin(t+i)) for i in (-.42,.42)]
        pg.draw_polyline([pts[0],(x,y),pts[1]],color=color(co),fill=None if dotted else color(co),width=1.5)

def page(cat,title,note):
    global pg,root
    pg=doc.new_page(width=W,height=H)
    num=len(doc)
    toc.append([1,title,num])
    d=sub(atlas,"diagram",id=f"folio-{num}",name=f"{num:02} {title}")
    root=sub(sub(d,"mxGraphModel",grid="1",page="1",pageWidth=str(W),pageHeight=str(H)),"root")
    sub(root,"mxCell",id="0")
    sub(root,"mxCell",id="1",parent="0")
    txt(50,24,1060,25,"FOLIO    /    CCE 418      +      "+cat.upper(),15,teal,left=True)
    txt(50,52,1200,50,title,35,left=True)
    txt(1180,22,92,31,f"{num:02}   /   25",16,gray)
    for y in [120,778]: line((54,y),(1266,y),arrow=False,co=pale,width=1)
    txt(50,790,1220,48,note,18,gray,False,True)

def action(x,y,s,decision=False):
    w,h=(186,100) if decision else (206,68)
    node(x-w/2,y-h/2,w,h,s,17, mint if decision else sky, teal if decision else pale,ink,True,"diamond" if decision else "round")

def flow(live):
    page("Activity diagram   /   UC01 to UC05", "Proposed workflow at the Folio desk" if live else "Current workflow at the manual desk",
         "Only a member can borrow. Staff record each use against a single physical copy." if live else "Working assumption for the manual process. Confirm the register and shelf checks with a librarian before deployment.")
    node(61,194,22,22,fill=ink,stroke=ink,shape="circle")
    line((83,205),(147,205))
    action(250,205,"Search the catalog" if live else "Consult the index")
    line((353,205),(507,205))
    action(600,205,"Copy\navailable?",True)
    line((693,205),(985,205))
    txt(719,170,75,25,"[no]",16,rust)
    action(1088,205,"Offer a reservation\nto a member" if live else "Ask the reader to\ncheck back later")
    line((1191,205),(1230,205),(1230,674),(1122,674))
    line((600,255),(600,328))
    txt(608,272,60,24,"[yes]",16,teal)
    action(600,378,"Take\nhome?",True)
    line((693,378),(985,378))
    txt(719,342,75,25,"[no]",16,rust)
    action(1088,378,"Start reading session" if live else "Read in the library")
    line((1088,412),(1088,492))
    action(1088,526,"End reading session" if live else "Hand copy to staff")
    line((1088,560),(1088,640))
    line((507,378),(343,378))
    txt(404,342,60,24,"[yes]",16,teal)
    action(250,378,"Registered?",True)
    line((250,428),(250,492))
    txt(268,451,70,25,"[no]",16,rust)
    action(250,526,"Create member record" if live else "Fill out a member card")

    line((157,378),(87,378),(87,598),(232,598))
    txt(85,335,65,25,"[yes]",16,teal)
    node(232,580,36,36,fill=mint,shape='diamond')
    line((250,560),(250,580))
    line((250,616),(250,640))
    action(250,674,"Check loan rules\nand issue copy" if live else "Enter loan in ledger")
    line((353,674),(497,674))
    action(600,674,"Check in and\ncalculate fine" if live else "Cross out loan on return")
    line((703,674),(1054,674))
    node(1054,640,68,68,fill=mint,shape='diamond')
    line((1088,708),(1088,734))
    node(1074,734,28,28,fill=white,stroke=ink,shape="circle")
    node(1080,740,16,16,fill=ink,stroke=ink,shape="circle")

flow(False)
flow(True)

page("System hierarchy   /   functional decomposition","Services at the library desk",
     "The iteration numbers indicate delivery order. Each use case has its own analysis and design sequence.")
node(450,163,420,72,"Folio library management",23,ink,ink,white,True)
line((660,235),(660,272),arrow=False)
line((205,272),(1115,272),arrow=False)
for x,title,items in [
    (205,"Discovery",["01   Search catalog","07   Manage titles and copies","Related titles"]),
    (508,"Membership",["03   Register member","Print membership card","Review member history"]),
    (812,"Circulation",["02   Record reading","04   Borrow copy","05   Return copy","06   Reserve title"]),
    (1115,"Operations",["08   Run reports","Inspect audit log","Back up and restore"])]:
    line((x,272),(x,313))
    node(x-137,313,274,61,title,21,mint,teal,ink,True)
    line((x-122,374),(x-122,433+85*(len(items)-1)),arrow=False)
    for i,label in enumerate(items):
        y=433+i*85
        line((x-122,y),(x-95,y))
        node(x-95,y-30,235,60,label,16,sky,pale)
txt(50,715,1210,36,"Iteration 1   /   UC01, UC03, UC07                       Iteration 2   /   UC02, UC04, UC05                       Iteration 3   /   UC06, UC08 and extensions",17,teal)

def actor(x,y,name):
    node(x-14,y-38,28,28,fill=mint,stroke=ink,shape="circle")
    for path in [[(x,y-10),(x,y+25)],[(x-26,y+2),(x+26,y+2)],[(x-21,y+46),(x,y+25),(x+21,y+46)]]:
        line(*path,arrow=False,co=ink,width=2.3)
    txt(x-90,y+52,180,29,name,18)

def cases(n,title,rows,who,note):
    page(f"Use cases   /   Iteration {n}",title,note)
    node(265,158,800,584,"",stroke=gray)
    txt(278,170,660,36,"Folio    /    "+title,19,teal,left=True)
    for y,name in who: actor(140,y,name)
    for y,name,group,oy in rows:
        line((172,oy),(467,y),co=gray,arrow=False)
        node(467,y-53,390,106,name,19,mint,teal,ink,True,"circle")
        txt(872,y-31,180,62,group,16,gray)
cases(1,"Discovery and membership",[(288,"UC01    Search catalog","Catalog",288),(462,"UC03    Register member","Membership",548),(636,"UC07    Manage titles and copies","Catalog",548)],
    [(288,"Visitor"),(548,"Librarian")],"Anyone can search, including staff. A librarian creates the member record and maintains the physical inventory.")
cases(2,"Reading and circulation",[(288,"UC02    Record in-library reading","Reading room",462),(462,"UC04    Borrow copy","Loans",462),(636,"UC05    Return copy","Loans",462)],
    [(462,"Librarian")],"The librarian operates the desk for the reader. A guest can read on site without a membership or login.")
cases(3,"Reservations and operations",[(265,"UC06    Reserve title","Queue",350),(420,"UC08    Run reports","Reporting",350),(564,"Inspect audit log","Administration",632),(682,"Back up and restore","Administration",632)],
    [(350,"Librarian"),(632,"Administrator")],"Administrators also perform all librarian tasks. The two unnumbered use cases extend the core project.")
# Generalization from administrator to librarian.
line((140,590),(140,454),arrow=False,co=ink)
pg.draw_polyline([(128,454),(140,435),(152,454),(128,454)],color=color(ink),fill=color(white),width=1.5)
cell("","shape=triangle;direction=north;fillColor=#FFFFFF;strokeColor=#142E41;",128,435,24,19)

page("Architecture   /   logical layers","How the desk application handles a request",
     "One laptop hosts the browser, Flask process and database. Logical layers can share a single Python module.")
for i,(role,impl,task) in enumerate([
    ("Presentation","Browser","Display HTML and forms, collect input and print cards."),
    ("Request handling","Flask routes","Read the session, check access and select a response."),
    ("Business rules","Library service","Check copy status, loan limits, reservations and fees."),
    ("Persistence","SQLite","Store inventory, members, events and circulation records.")]):
    y=163+158*i
    txt(38,y,262,80,role,21,gray)
    node(324,y,912,80,"",fill=sky if i%2 else mint,stroke=pale)
    txt(344,y,229,80,impl,21,teal,left=True)
    txt(565,y,662,80,task,19,ink,False,left=True)
    if i<3:
        line((474,y+80),(474,y+158))
        txt(488,y+91,240,57,["HTTP request","Validated input","SQL operation"][i],17,teal,False,True)
        line((1096,y+158),(1096,y+80),dotted=True,co=gray)
        txt(812,y+91,265,57,["HTML, CSV or JSON","Result or refusal","Rows or write status"][i],17,gray,False)

def klass(x,y,name,props,w=246):
    node(x,y,w,43,name,19,ink,ink,white,True)
    node(x,y+43,w,108,"",fill=sky,stroke=pale)
    txt(x+11,y+45,w-19,104,props,17,ink,False,True)

def assoc(x,y,x2,y2,title,left="1",right="0..*"):
    line((x,y),(x2,y2),arrow=False,co=teal)
    if y==y2:
        txt(x+2,y+4,47,27,left,16,gray)
        txt(x2-49,y+4,47,27,right,16,gray)
        txt(x,y-36,x2-x,31,title,16,teal)
    else:
        txt(x-57,y+3,52,27,left,16,gray)
        txt(x-57,y2-30,52,27,right,16,gray)
        txt(x+5,(y+y2)/2-16,117,32,title,16,teal,True,True)

page("Domain model   /   UML class diagram","Titles, physical copies and their readers",
     "Multiplicity counts the full history. One copy can have many past loans but only one current use, either a loan or a reading.")
klass(70,169,"Member","memberId : Integer\nname : String")
klass(536,169,"Reservation","requestId : Integer\nqueueOrder : Integer")
klass(1002,169,"Book","bookId : Integer\ntitle : String\nauthor : String")
klass(70,390,"Staff","identity : String\nrole : String")
klass(536,390,"Loan","due : Date\nreturned : Date [0..1]\nfine : Money")
klass(1002,390,"Copy","copyId : Integer\n/status : String")
klass(70,607,"Audit","event : String\nat : DateTime")
klass(1002,607,"Reading","readingId : Integer\nstart : DateTime\nend : DateTime [0..1]")
assoc(316,237,536,237,"requests")
assoc(782,237,1002,237,"concerns","0..*","1")
assoc(1125,320,1125,390,"has","1","1..*")
assoc(782,464,1002,464,"concerns","0..*","1")
assoc(1125,541,1125,607,"records")
assoc(193,541,193,607,"produces")
line((316,292),(412,292),(412,466),(536,466),arrow=False)
txt(325,294,40,25,"1",16,gray)
txt(480,468,52,25,"0..*",16,gray)
txt(420,365,96,34,"takes out",16,teal)
txt(340,621,635,35,"Reservation and loan identify different things",20,teal,True,True)
txt(340,658,632,77,"A member reserves a title. When a copy becomes available,\nthe librarian checks the queue before issuing that copy.",18,ink,False,True)

page("Persistence   /   Entity relationships","SQLite tables and foreign keys",
     "Arrows point from the foreign key to the parent. Active loans are unique per copy. Requests for a book follow increasing reservation IDs.")
klass(70,167,"member","PK  id\nname, email (unique)\nactive",265)
klass(527,167,"reservation","PK  id\nFK  book, member\nUnique pair (book, member)",265)
klass(985,167,"book","PK  id\ntitle, author, category\ntags, active",265)
klass(527,405,"loan","PK  id     FK  copy, member\nissued, due, returned, fine\nOpen if returned is null",265)
klass(985,405,"copy","PK  id\nFK  book\nactive",265)
klass(985,606,"reading","PK  id     FK  copy\nstarted, finished\nOpen if finished is null",265)
klass(70,606,"audit","PK  id\nstaff, action, details, stamp\nStaff name stored as text",265)
for a,b,t in [(527,335,"member"),(792,985,"book")]:
    line((a,242),(b,242))
    txt(min(a,b),202,abs(a-b),34,t,16,teal)
line((527,480),(202,480),(202,318))
txt(222,438,268,36,"member",16,teal)
line((792,480),(985,480))
txt(792,438,193,36,"copy",16,teal)
line((1117,405),(1117,318))
txt(1125,344,88,34,"book",16,teal)
line((1117,606),(1117,556))
txt(1125,562,88,34,"copy",16,teal)
txt(391,612,539,40,"Why the audit table stands alone",21,teal,True,True)
txt(391,657,551,90,"The application stores the acting staff name with each event.\nIt can display the history without a staff table or a join to\nthe affected record.",17,ink,False,True)
def sequence(num,title,analysis,design,notes):
    for model,events,note in [("Analysis",analysis,notes[0]),("Design",design,notes[1])]:
        concept = model=="Analysis"
        page(f"OIM    /    {model} sequence    /    FR{num:02}",f"UC{num:02}    {title}",note)
        actor_name="Visitor" if num==1 else "Librarian"
        roles = (["Reader","Librarian",["Card index","Reading room","Member register","Loan ledger","Loan ledger","Waiting list","Card index","Loan ledger"][num-1],"Shelf"] if concept else [actor_name,"desk : UI","route : Flask","rules : Library","db : SQLite"])
        if concept and num in (7,8):
            roles[0]="Supervisor"
        x = [146,489,831,1174] if concept else [124,392,660,928,1196]
        if concept and num==3:
            roles=roles[:3]
            x=[210,660,1110]
        for pos,name in zip(x,roles):
            node(pos-96,155,192,56,name,18,ink if pos==x[0] else mint,ink if pos==x[0] else teal,white if pos==x[0] else teal,True)
            line((pos,211),(pos,748),arrow=False,dotted=True,co=pale,width=1.5)
        for i,event in enumerate(events):
            a,b=int(event[0]),int(event[1])
            msg=event[3:]
            y=266+int(i*468/(len(events)-1))
            reply=b<a
            line((x[a],y),(x[b],y),dotted=reply,co=gray if reply else teal)
            mid=(x[a]+x[b])/2
            w=min(abs(x[a]-x[b])-12,pdf.get_text_length(msg,fontsize=17)+18)
            node(mid-w/2,y-33,w,29,msg,17,white,None,ink if not reply else gray,False)

sequence(1,"Search catalog",
 ["01 Ask for a title","12 Look up the author and title","21 Matching call numbers","13 Check shelf location","31 Copies found","10 Give location and availability"],
 ["01 enter(query)","12 GET /catalog?q=...","23 catalog()","34 readCatalog()","43 titles and copy states","32 catalog rows","21 rank and render results","10 Show matches"],
 ["The shelf check is necessary because a catalog card alone cannot establish that a copy is present.",
  "The route filters catalog rows and ranks matches. A visitor can retry with another term if nothing matches."])

sequence(2,"Record in-library reading",
 ["01 Request desk reading","13 Locate a free copy","31 Copy","12 Hand over for reading","21 Return copy after reading","13 Reshelve copy","10 Confirm completion"],
 ["01 enter(copyId)","12 POST /action/read","23 run('read', form, staff)","34 checkAvailability(copyId)","43 free copy","34 saveReading(copyId)","43 session recorded","32 copy ID","21 refresh desk","10 Show active reading"],
 ["Staff keep the copy in the library. A guest does not need to register as a member.",
  "To finish, staff close the open reading for that copy. Until closure the same copy cannot be issued as a loan."])

sequence(3,"Register member",
 ["01 Submit registration details","12 Look up applicant","21 No matching record","12 Write new member entry","21 Assigned number","10 Hand over member card"],
 ["01 enter(details)","12 POST /action/register","23 run('register', form, staff)","34 insertMember(details)","43 memberId","32 member ID","21 updated directory","10 Show member and card"],
 ["The manual process uses a register. An applicant who already has a card can ask staff to check the entry.",
  "A unique email is required. The member ID identifies the borrower in subsequent loans. Registration does not grant staff access."])

sequence(4,"Borrow a copy",
 ["01 Present card and request","13 Check shelf","31 Available copy","12 Check open loans","21 Within limit","12 Enter member, copy and due date","21 Loan recorded","10 Hand over copy and due date"],
 ["01 enter(memberId, copyId)","12 POST /action/borrow","23 run('borrow', form, staff)","34 readEligibility(ids)","43 member, count, copy, queue","34 saveLoanAndClearHold(ids)","43 loan saved","32 confirmation and due date","21 refresh circulation","10 Show due date"],
 ["The manual issue entry links one member to one physical item. The desk updates the ledger before handing over the copy.",
  "Check copy, member, queue, duplicate title and three-loan limit. Issue for 14 days and clear the matching request."])

sequence(5,"Return a copy",
 ["01 Hand in the book","12 Find the open loan","21 Loan entry and due date","12 Mark returned and note fine","21 Updated entry","13 Replace copy","10 Confirm return and any fee"],
 ["01 select(copyId)","12 POST /action/return","23 run('return', form, staff)","34 getActiveLoan(copyId)","43 due date","34 closeLoan(copyId, today)","43 closed loan","32 copy ID and fee","21 refresh circulation","10 Show return status"],
 ["Staff consult the due date on the original loan and record the return once.",
  "Store the return date and EGP 2 per late day, or zero for timely returns. Release the copy subject to queue priority."])

sequence(6,"Reserve a title",
 ["01 Request a book","13 Check available copies","31 No copy available","12 Check previous requests","21 Current waiting list","12 Add name to end of list","21 New position","10 Confirm request"],
 ["01 enter(memberId, bookId)","12 POST /action/reserve","23 run('reserve', form, staff)","34 readTitleAndQueue(bookId)","43 availability and requests","34 appendReservation(ids)","43 request saved","32 member and book IDs","21 updated queue","10 Confirm hold"],
 ["This hypothetical paper waiting list illustrates the proposed queue policy. Confirm the original practice with library staff.",
  "Reservations refer to a title. When a copy returns, the first request has priority. Repeated active requests are refused."])

sequence(7,"Manage titles and copies",
 ["01 Submit new title and copies","12 Search index","21 No matching entry","12 File title and accession numbers","21 Catalog entry","13 Shelve labeled copies","10 Confirm accession"],
 ["01 enter(details)","12 POST /action/new","23 run('new', form, staff)","34 insertBook(details)","43 bookId","34 addCopy(bookId)","43 copy identifier","32 book ID","21 updated inventory","10 Show new title"],
 ["The supervisor represents the source of new stock. The example follows a new title through accession.",
  "Each physical copy receives a distinct ID. Additional copies share the title record so loans can identify a specific item."])

sequence(8,"Run reports",
 ["01 Request a circulation count","12 Read issue and return rows","21 Ledger entries","13 Check shelf totals","31 Stock count","10 Deliver handwritten totals"],
 ["01 chooseReport()","12 GET /reports","23 rows(sql)","34 readActivity()","43 circulation data","32 grouped rows","21 report view","10 Show totals"],
 ["For the paper report the librarian counts loans and checks remaining stock before handing over the figures.",
  "A staff member can review circulation or export CSV. Separate administrator privileges apply to the audit log and recovery."])

doc.set_toc(toc)
doc.set_metadata({"title":"Folio | Library system models","author":"CCE 418"})
doc.save(out/"Folio.pdf",deflate=True,garbage=4)
ElementTree(atlas).write(out/"Folio.drawio",encoding="utf-8",xml_declaration=True)
print(len(doc), "diagram pages")


editor=Path(__file__).with_name("build_uml_editor.html").read_text(encoding="utf8")
xml=(out/"Folio.drawio").read_text(encoding="utf8")
(out/"Edit.html").write_text(editor.replace("__ATLAS__",xml),encoding="utf8")
