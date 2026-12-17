import fs from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import {pathToFileURL} from "node:url";
const runtime = process.env.CODEX_RUNTIME || path.join(os.homedir(), ".cache/codex-runtimes/codex-primary-runtime/dependencies");
const skill = process.env.SLIDES_SKILL || path.join(os.homedir(),".codex/plugins/cache/openai-primary-runtime/presentations/26.1215.10148/skills/presentations");
process.env.RUNTIME_NODE_MODULES = path.join(runtime,"node/node_modules");
const lib = p => import(pathToFileURL(p).href);
const {Presentation,PresentationFile,FileBlob}=await lib(path.join(process.env.RUNTIME_NODE_MODULES,"@oai/artifact-tool/dist/artifact_tool.mjs"));
const {finalizePresentation,makeSpeakerNotesParagraphs}=await lib(path.join(skill,"container_tools/artifact_tool_utils.mjs"));
const {defineLayoutSlot,fillLayoutSlot}=await lib(path.join(skill,"container_tools/native_layout_slots.mjs"));
const workspaceDir=await fs.mkdtemp(path.join(os.tmpdir(),"FolioSlides-"));
console.log(workspaceDir);
const draft=path.join(workspaceDir,"build"),out=path.join(workspaceDir,"output");
for (const dir of [draft,out,"docs/slides"]) await fs.mkdir(dir,{recursive:true});
const font="Georgia",fontPolicy={basis:"design",families:[font]}, ink="#153F36",paper="#FBF7EC",rust="#AC4116",apricot="#FFAD72";
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const pos=(left,top,width,height)=>({left,top,width,height});
const style=(pt,color=ink,bold=false,italic=false)=>({fontSize:pt+"pt",typeface:font,color,bold,italic,alignment:"left",verticalAlignment:"middle",insets:{left:0,right:0,top:0,bottom:0},autoFit:"none",wrap:"square"});
const master=deck.masters.add("Folio");
function layout(name,bounds,pt,c) {
  const l=deck.layouts.add(name);l.setParentLayoutId(master.id);
  const slot=defineLayoutSlot(l,{name:"Title",type:"title",index:0,position:bounds,style:style(pt,c)});
  return [l,slot];
}
const cover=layout("Cover",pos(74,168,1100,216),123,paper);
const body=layout("Paper",pos(68,39,1150,83),34,ink);
const dark=layout("Forest",pos(68,39,1150,83),34,paper);
const tableIds=[];
function page(title,cues,sources,template=body){
  if(title.endsWith("."))throw Error(title);
  const [l,slot]=template,s=deck.slides.add({layoutId:l.id});
  s.background.fill=template===body?paper:ink;
  fillLayoutSlot(s,slot,title);
  s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources});
  return s;
}
function txt(s,name,t,box,pt,color=ink,bold=false,italic=false){
  const a=s.shapes.add({name,geometry:"textbox",position:box,fill:"none",line:{style:"solid",width:0,fill:"none"}});
  a.text=t;a.text.style=style(pt,color,bold,italic);
}
function compare(s,rows){
  for (const [i,[label,description]] of rows.entries()){
    const y=164+i*153;
    txt(s,"Concept "+i,label,pos(68,y,350,119),25,rust,false,true);
    txt(s,"Explanation "+i,description,pos(444,y,748,119),21);
  }
}
function table(s,values,columnWidths,top=204,height=381){
  tableIds.push(deck.slides.items.length);
  const t=s.tables.add({values,rows:values.length,columns:columnWidths.length,left:68,top,width:1144,height,columnWidths});
  const rule={style:"solid",fill:"#B8C7BE",width:1};
  values.forEach((row,r)=>{
    t.rows[r].height=r?(height-66)/(values.length-1):66;
    row.forEach((v,c)=>{
      const cell=t.getCell(r,c);
      cell.fill=r?(r%2?paper:"#EEF0E5"):ink;
      cell.margins={left:17,right:14,top:6,bottom:6};
      cell.anchor="center";
      cell.text.style=style(r?17.5:17,r?ink:paper,!r);
      cell.borders={top:rule,left:rule,bottom:rule,right:rule};
    })
  })
}
const intro=(s,t)=>txt(s,"Context",t,pos(68,121,1140,61),19,rust,false,true);
let s=page("Folio",["Can a visitor read a book here without joining? Can two people borrow the same copy? These questions determine what Folio must track."],["Tanta University, Software Engineering CCE 418, week 4, slide 19."],cover);
txt(s,"Subtitle","Library Management System",pos(82,391,1090,78),37,apricot,false,true);
txt(s,"Course","Tanta University, Faculty of Engineering",pos(85,566,1070,43),18,paper);
txt(s,"Module","Software Engineering, CCE 418",pos(85,612,1070,40),18,paper);
s=page("Who can take a book home?",["The manual library already allows visitors to read on site. Requiring a member account to search would change that policy.","A librarian records transactions on behalf of the reader. The member is the borrower even though staff operate the screen."],["Week 4, slide 19 and sheet 4, question 7. Folio requirements FR01 to FR05."]);
compare(s,[["Visitors","Anyone can search the catalog. A librarian records when a visitor starts and finishes reading a copy on site."],["Members","A visitor can register at the desk. Only a member can take a copy home."],["Library staff","Librarians record loans and returns. Administrators can also review the audit log and restore backups."]]);
s=page("A local system for a single library desk",["The technical decision assumes one workstation and a local database. Multiple branches would require a different deployment plan.","A financial estimate needs staff time and catalog entry costs. A real pilot should measure minutes saved per transaction before the library commits."],["Week 5, slides 4 to 9 and sheet 5, question 3. Folio feasibility study."]);
compare(s,[["Technical scope","The browser connects to Flask on the same laptop. SQLite stores the catalog and transactions offline."],["Costs and benefits","Using an existing laptop avoids a hosting bill. Staff still need time to enter records and learn the system."],["Operational risk","If the laptop fails, the desk could lose its records. Staff need a separate backup and a way to test recovery."]]);
s=page("How much staff time would justify the cost?",["At 20 transactions a day for 240 days, saving 90 seconds each frees 120 hours per year. Valuing an hour at EGP 75 gives EGP 9,000 per year.","The estimate assumes EGP 9,500 up front and EGP 2,100 each year. If staff save only 30 seconds per transaction, five years of benefits fall to EGP 15,000. Time a pilot before expanding."],["Folio feasibility study, page 5. The break-even threshold is EGP 20,000 divided by EGP 75 per hour and 24,000 transactions, times 3,600 seconds per hour. All figures are illustrative."],dark);
txt(s,"Assumptions","Illustrative five-year estimate at 20 transactions per working day",pos(68,131,1143,66),19,apricot,false,true);
txt(s,"Break even","40 seconds",pos(66,214,1121,167),81,paper);
txt(s,"Calculation","Saving this much time per transaction would cover the estimated cost of EGP 20,000.",pos(71,398,1081,122),26,paper);
txt(s,"Qualification","At 90 seconds saved, staff could reuse time worth EGP 45,000 over five years. The library would need a pilot to measure actual savings.",pos(71,544,1097,120),19,apricot);
s=page("Eight use cases across three iterations",["Start with the records that a loan depends on. Then cover circulation and finally reservations and reporting.","Trace FR04 to UC04 and follow it through the interaction models. The matching numbers make it easy to locate related work."],["Week 6, slide 8. Folio requirements traceability matrix, FR01 to FR08."]);
intro(s,"Each requirement shares its number with the use case that implements it");
table(s,[["Iteration","Use cases","What staff can demonstrate"],["1. Catalog","UC01, UC03, UC07","Find a title, add copies and register a new member."],["2. Circulation","UC02, UC04, UC05","Track a reading session or process a loan and its return."],["3. Reservations","UC06, UC08","Queue requests for an unavailable title and report on library activity."]],[255,301,588],218,404);
s=page("A title can have several physical copies",["Use the domain diagram to distinguish the one-to-many relationship between Book and Copy from the history of loans on a copy.","If both copies are unavailable, a member can reserve the title. The next available copy goes to the first member in the queue."],["Week 9, slides 13 and 18. Folio domain model and UC06."],dark);
txt(s,"Example","Two copies of the same title",pos(68,169,1110,82),31,apricot,false,true);
txt(s,"Case","A visitor reads copy A at the library. A member takes copy B home.",pos(68,267,1115,157),36,paper);
txt(s,"Implication","Neither copy is available. When the visitor finishes, the librarian can release copy A while the loan on copy B stays open.",pos(71,489,1097,140),22,paper);
s=page("UC04 at the circulation desk",["ASIM stands for actor–system interaction modeling. Each row pairs a visible action with the response the librarian can observe.","For this normal flow, choose an eligible member and an available copy. Keep internal checks in the object interaction model."],["Week 10, slides 2 to 6 and sheet 10, question 3. Folio UC04."]);
intro(s,"The actor–system interaction model (ASIM) records what the librarian sees and does");
table(s,[["Librarian action","Folio response"],["Open Circulation.","Show the fields for the borrower and copy."],["Identify the member and the physical copy.","Display both identifiers in the form."],["Select Check out.","Show the loan with a due date 14 days after checkout."]],[528,616],213,400);
s=page("How does Folio process a checkout?",["OIM stands for object interaction modeling. A sequence diagram shows which object sends each message and in what order.","A second request for the same copy must fail even if someone submits an old form. Explain why the service must check availability again."],["Week 7, slides 17 and 18. Week 11, slides 4 and 12. Folio UC04 design sequence and library.py, single_loan index."]);
compare(s,[["Flask route","The browser sends the member and copy IDs. Flask checks staff access and calls the library service."],["Library service","The service checks the loan limit and copy availability. It also checks whether another member has priority."],["SQLite","The database stores the new loan. A unique index prevents two open loans for one copy."]]);
s=page("Tests for the borrowing rules",["These are expected outcomes. Use a member with two loans for the boundary test, then try a fourth loan with another available copy.","The late fee is an example policy. Returning a copy on the due date costs nothing. Two days late costs twice the daily fee."],["Folio FR04 to FR06 and circulation test cases. Week 10, slide 4."]);
intro(s,"The demo allows three active loans per member and charges EGP 2 per late day");
table(s,[["Starting condition","Action","Expected result"],["Two active loans","Borrow an available copy.","Folio accepts the third loan."],["Three active loans","Try to borrow another copy.","Folio refuses a fourth loan."],["A copy is already on loan","Try to lend it again.","Only the original loan stays open."],["A loan is two days overdue","Return the copy.","The late fee is EGP 4."]],[344,354,446],207,432);
s=page("How Folio recommends a book",["TF–IDF means term frequency times inverse document frequency. A term that appears in almost every record carries little weight.","Cosine similarity compares the direction of two vectors. A close match suggests related wording, which may or may not reflect the reader’s interests."],["Folio catalog.py, tokens and rank. Sample catalog with title 3 as the sole borrowing history."]);
compare(s,[["Search terms","The catalog links “coding” to “programming”. A search for “coding” can find Clean Code through its tags."],["Term weights","TF–IDF gives a distinctive word more weight than a common word. Cosine similarity ranks related titles."],["Reading history","For a member who has only borrowed Clean Code, the sample catalog suggests Refactoring first."]]);
s=page("A live checkout and return",["Sign in as a librarian. In the original sample data, copy C4 of Clean Code is available. Check it out to member M6, then verify that Refactoring appears among their recommendations.","Refresh the catalog after checkout and after return. Finish by opening the report to verify that the loan remains in the history."],["Folio catalog and circulation workflows, UC01, UC04 and UC05."],dark);
if(process.argv[2]){
  const file=await fs.readFile(process.argv[2]);
  s.images.add({blob:file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),contentType:"image/png",alt:"Folio on the demonstration laptop",fit:"contain",position:pos(66,134,783,531)});
  txt(s,"Demonstration","Borrow the last available copy of Clean Code.",pos(893,164,317,164),22,apricot,false,true);
  txt(s,"Check","The catalog should show zero available copies. Return the book and search again. One copy should now be available.",pos(893,337,320,276),19,paper);
}else{
  txt(s,"Question","What changes when a member borrows the last available copy?",pos(68,175,1124,190),40,apricot,false,true);
  txt(s,"Check","Find a title with no reservations. Check it out and search again. After the return, the catalog should show one available copy.",pos(70,448,1098,165),24,paper);
}
const candidatePath=path.join(draft,"draft.pptx"),finalPath=path.join(out,"Folio.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
await finalizePresentation({workspaceDir,candidatePath,finalPath,
pythonExecutable:path.join(runtime,"python/python.exe"),
integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry",...tableIds.flatMap(i=>["--require-native-table-slide",String(i)])],
requiredNativeTableOwnerSlides:tableIds,fontPolicy,verifyArtifactToolImport:true,receiptPath:path.join(draft,"receipt.json")});
const check=await PresentationFile.importPptx(await FileBlob.load(finalPath));
for(const [i,slide] of check.slides.items.entries()){
 const png=await check.export({slide,format:"png",scale:1});
 await fs.writeFile(path.join(workspaceDir,(i+1)+".png"),new Uint8Array(await png.arrayBuffer()));
}
await fs.copyFile(finalPath,"docs/slides/Folio.pptx");

