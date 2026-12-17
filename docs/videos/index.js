window.chapters = [
  {
    "key": "opening",
    "title": "Folio and the library problem",
    "duration": 47.333,
    "items": [
      {
        "time": 0.0,
        "label": "Software engineering",
        "text": "Welcome to Folio, our library management system for Software Engineering at Tanta University. We\u2019ll follow a book from a reader\u2019s search to its return."
      },
      {
        "time": 9.167,
        "label": "The problem",
        "text": "Suppose two readers ask for Clean Code. The catalog lists two copies. One is already on loan. Can the other reader take the remaining copy home?"
      },
      {
        "time": 18.667,
        "label": "One copy, two requests",
        "text": "A visitor may already be reading it inside the library. A member may also be waiting for pickup. Counting titles alone gives the wrong answer."
      },
      {
        "time": 27.5,
        "label": "Scope and roles",
        "text": "Our solution tracks each physical copy. Visitors can discover books, members can borrow, librarians manage the desk, and administrators can audit and recover records."
      },
      {
        "time": 38.5,
        "label": "Presentation outline",
        "text": "We\u2019ll start with the requirements and costs, demonstrate the working system, explain its diagrams and code, and test what happens when a rule changes."
      }
    ],
    "start": 0.0
  },
  {
    "key": "planning",
    "title": "Requirements and feasibility",
    "duration": 178.167,
    "items": [
      {
        "time": 0.0,
        "label": "Project guide",
        "text": "Open the project guide. Each phase links to the report and the relevant diagram. The first model reconstructs the manual desk."
      },
      {
        "time": 8.5,
        "label": "Manual process",
        "text": "The manual workflow is a scenario to validate with staff. A catalog entry alone cannot tell a reader who currently has the last copy."
      },
      {
        "time": 17.167,
        "label": "Elicitation",
        "text": "To validate the assumptions, we would watch a checkout, compare the shelf with the paper register and ask staff how they handle a late return or a missing card."
      },
      {
        "time": 26.5,
        "label": "User stories",
        "text": "A visitor wants to search and read inside the library. A member also wants to take a book home. Those goals lead to different permissions."
      },
      {
        "time": 34.667,
        "label": "From goals to work",
        "text": "We grouped the wishes into eight user stories. Search, on-site reading, registration and borrowing form the core. Returns, reservations, inventory and reporting complete the cycle."
      },
      {
        "time": 46.5,
        "label": "Requirements",
        "text": "Each functional requirement has an acceptance criterion. A copy being read on site must remain unavailable for a home loan."
      },
      {
        "time": 54.5,
        "label": "Quality requirements",
        "text": "Quality requirements apply across workflows. They cover offline persistence, role restrictions, simultaneous requests, bilingual search and backup recovery."
      },
      {
        "time": 65.0,
        "label": "Traceability",
        "text": "Follow the fourth user story to requirement four, the borrowing use case, and test four. It belongs to the second iteration."
      },
      {
        "time": 73.0,
        "label": "Incremental delivery",
        "text": "After planning, the first iteration supplies catalog and member records. The second adds reading, checkout and return. The third handles reservations and reporting."
      },
      {
        "time": 83.5,
        "label": "Feasibility",
        "text": "The original design assumes one library desk on an existing laptop. Training and data entry still cost staff time."
      },
      {
        "time": 91.0,
        "label": "Alternative approaches",
        "text": "Paper requires manual reconciliation. A spreadsheet still relies on staff to protect the rules. An existing package needs a fit assessment. We chose a local prototype for one desk."
      },
      {
        "time": 102.833,
        "label": "Pilot schedule",
        "text": "Our illustrative plan allows twenty-four hours for analysis and models, forty for development and sixteen for verification. At twenty hours a week that takes four weeks."
      },
      {
        "time": 113.5,
        "label": "Five-year cost",
        "text": "Development, training and migration cost nine thousand five hundred Egyptian pounds up front. Annual running costs add two thousand one hundred. Over five years the total is twenty thousand."
      },
      {
        "time": 125.0,
        "label": "Value of staff time",
        "text": "Twenty transactions a day over two hundred and forty days, saving a minute and a half each, frees a hundred and twenty hours a year. We value that time at nine thousand pounds."
      },
      {
        "time": 135.5,
        "label": "Cost and benefit",
        "text": "The five-year estimate values time saved at twenty transactions a day. Saving ninety seconds per transaction gives a net value of twenty-five thousand Egyptian pounds."
      },
      {
        "time": 145.833,
        "label": "Payback",
        "text": "Five years of benefits are worth forty-five thousand pounds. Dividing by the cost gives a benefit to cost ratio of two point two five. Simple payback takes about sixteen and a half months."
      },
      {
        "time": 158.0,
        "label": "Sensitivity",
        "text": "Reduce the saving to thirty seconds. The estimate turns into a five-thousand-pound loss. A real pilot should measure how much time the desk actually saves."
      },
      {
        "time": 167.833,
        "label": "Recommendation",
        "text": "These figures estimate reusable staff time. We recommend a timed pilot, with paper forms available during the switch and a check that every fallback entry is reconciled."
      }
    ],
    "start": 47.333
  },
  {
    "key": "discovery",
    "title": "Finding and saving books",
    "duration": 65.833,
    "items": [
      {
        "time": 0.0,
        "label": "Worlds",
        "text": "Open Folio to explore six illustrated books. Switch landscapes with the arrow keys, or drag the jacket to turn the book around."
      },
      {
        "time": 8.5,
        "label": "Exploring the catalog",
        "text": "Here\u2019s the working application. The illustrated worlds introduce six featured titles. The complete sample catalog contains twenty-four titles, with separate records for their copies."
      },
      {
        "time": 19.667,
        "label": "Gallery",
        "text": "In the gallery, drag the row or move the slider. Select the center cover to see whether a copy is available."
      },
      {
        "time": 27.0,
        "label": "Search",
        "text": "Search for coding. The search engine groups related words like coding and programming, then ranks the results by similarity."
      },
      {
        "time": 34.833,
        "label": "Narrowing the results",
        "text": "Filter by category and availability to remove titles without a free copy. An empty result lets the visitor change the query without affecting any library record."
      },
      {
        "time": 44.833,
        "label": "Related titles",
        "text": "Open Clean Code. One of the two copies is free. The other books below it share topics with this title."
      },
      {
        "time": 51.833,
        "label": "My shelf",
        "text": "Use the bookmark to build a personal shelf. Saving a book here does not reserve it or change the inventory."
      },
      {
        "time": 58.5,
        "label": "Language and theme",
        "text": "The language button changes the layout to right to left. You can also switch the color theme without losing the books on your shelf."
      }
    ],
    "start": 225.5
  },
  {
    "key": "desk",
    "title": "Membership and circulation",
    "duration": 120.5,
    "items": [
      {
        "time": 0.0,
        "label": "Staff sign-in",
        "text": "Choose librarian or administrator and enter the demo PIN on the role card. Only the administrator can inspect the audit log or restore a backup."
      },
      {
        "time": 9.0,
        "label": "Registration",
        "text": "Register a visitor with a name and a unique email address. Use fictional details for this demonstration."
      },
      {
        "time": 16.167,
        "label": "A new account",
        "text": "Layla now appears as member seven. Another reader can share her name, but reusing her email would create a duplicate, so the system rejects it."
      },
      {
        "time": 25.0,
        "label": "Account status",
        "text": "Staff can update the card or suspend the account. A suspended member cannot borrow. Any waiting list entries must be cancelled before suspension."
      },
      {
        "time": 34.0,
        "label": "Membership card",
        "text": "Open Noor Ali's card. Her member number is M six. The QR code identifies her at the desk and the card shows her borrowing limit."
      },
      {
        "time": 43.0,
        "label": "Adding a title",
        "text": "Now a new title arrives. The librarian enters the title, author, category and keywords. Saving the form creates the catalog record and the first physical copy."
      },
      {
        "time": 54.0,
        "label": "Adding another copy",
        "text": "A second copy gets its own number under the same title. Only free copies can be retired, and an active title must keep at least one copy."
      },
      {
        "time": 62.833,
        "label": "Inventory",
        "text": "Open Clean Code. Copy C four is available while C five is on loan. Each physical copy has a separate identifier."
      },
      {
        "time": 71.333,
        "label": "QR labels",
        "text": "Print the labels or download an individual code. The circulation desk can also read a QR image when no camera is connected."
      },
      {
        "time": 79.5,
        "label": "Loan preview",
        "text": "Enter M six and C four. Check the member, cover and due date before confirming. New loans normally last fourteen days."
      },
      {
        "time": 88.167,
        "label": "Lending rules",
        "text": "Before saving, Folio checks that the account is active, the borrower has fewer than three open loans and they do not already hold this title. It also checks the copy and the queue."
      },
      {
        "time": 98.833,
        "label": "Checkout",
        "text": "The last available copy is now on loan. A second attempt to borrow the same copy will fail."
      },
      {
        "time": 105.167,
        "label": "Return",
        "text": "Return C four. There is one free copy again, and Noor's borrowing history still includes the completed loan."
      },
      {
        "time": 112.5,
        "label": "Recommendations",
        "text": "Open the member card again. Folio uses the words in previously borrowed books to suggest related titles such as Refactoring."
      }
    ],
    "start": 291.333
  },
  {
    "key": "operations",
    "title": "Reservations, reports and recovery",
    "duration": 84.5,
    "items": [
      {
        "time": 0.0,
        "label": "Reading room",
        "text": "A visitor can use copy C two in the reading room without joining. Staff finish the visit before the copy can go home."
      },
      {
        "time": 7.333,
        "label": "Queue",
        "text": "Dune has no free copy. Enter M one and reserve the title. This puts Maya first in the waiting list."
      },
      {
        "time": 14.5,
        "label": "Overdue loans",
        "text": "Filter the desk by overdue loans. Copy C three is five days late. At two Egyptian pounds per day, the estimated fee is ten pounds."
      },
      {
        "time": 23.667,
        "label": "Pickup",
        "text": "Return C three. The queue now offers pickup for Maya. A different member cannot take the copy while she has priority."
      },
      {
        "time": 31.333,
        "label": "Confirm the borrower",
        "text": "Selecting prepare pickup fills in the member and copy. The librarian still has to confirm checkout."
      },
      {
        "time": 38.0,
        "label": "Complete pickup",
        "text": "After confirmation, Maya has the open loan for Dune. Her reservation leaves the queue. The previous borrower\u2019s late fee remains on the original loan."
      },
      {
        "time": 47.333,
        "label": "Inventory and activity",
        "text": "The reports page separates shelf stock, loans, reserved copies and reading room visits. Each point on the chart covers seven days."
      },
      {
        "time": 56.0,
        "label": "Loan history",
        "text": "Filter returned loans by Dune to see the assessed fee. The CSV export includes the full history, even with a filter selected."
      },
      {
        "time": 64.333,
        "label": "Checking the export",
        "text": "Compare the copy and member numbers across the two Dune loans. The previous row carries the return date and fee. The new row has an empty return date."
      },
      {
        "time": 73.833,
        "label": "Recovery",
        "text": "Administration records staff actions. Download a signed snapshot before a change. Restoring it replaces the records, so use a disposable library to practice."
      }
    ],
    "start": 411.833
  },
  {
    "key": "models",
    "title": "UML workflows and architecture",
    "duration": 132.167,
    "items": [
      {
        "time": 0.0,
        "label": "Manual activity",
        "text": "Start with the current workflow. Follow the arrows from a reader's request through the index and the shelf check. The diamonds represent decisions."
      },
      {
        "time": 8.5,
        "label": "Reading activity diagrams",
        "text": "The filled circle marks the beginning. A rounded box represents work. At each diamond, follow the branch whose condition is true. The ring around the final dot marks completion."
      },
      {
        "time": 19.5,
        "label": "Proposed activity",
        "text": "The proposed workflow checks copy availability and membership before handing out a book. A visitor can still read inside the library."
      },
      {
        "time": 27.667,
        "label": "System hierarchy",
        "text": "The hierarchy divides the system into smaller services. These groups help the team estimate effort and decide which records to build first."
      },
      {
        "time": 36.333,
        "label": "Discovery and membership",
        "text": "In iteration one, visitors search and staff create member and inventory records. Each oval represents a goal an actor can achieve."
      },
      {
        "time": 44.833,
        "label": "Use case boundaries",
        "text": "The box defines the software boundary. The actors outside it represent roles. A line to a use case means that role participates in that goal. It does not specify execution order."
      },
      {
        "time": 56.5,
        "label": "Reading and circulation",
        "text": "Iteration two connects the librarian to reading sessions, loans and returns. Look at which operations require a member."
      },
      {
        "time": 64.5,
        "label": "Reservations and operations",
        "text": "Iteration three introduces reservations and reports. The administrator also has access to the audit log and recovery tools."
      },
      {
        "time": 72.833,
        "label": "Architecture",
        "text": "Follow a browser request through Flask to the library service. The service enforces the borrowing rules and uses SQLite to store the results."
      },
      {
        "time": 82.0,
        "label": "Domain model",
        "text": "A title can have many copies. A copy can have many loans over time, but only one open loan at a time."
      },
      {
        "time": 89.5,
        "label": "Multiplicity",
        "text": "The numbers beside each relationship describe how many records can be connected. A reservation belongs to a title so any suitable returned copy can serve the first member."
      },
      {
        "time": 100.167,
        "label": "Database schema",
        "text": "The foreign keys connect records. A loan points to a physical copy and a member. A reservation points to a title instead."
      },
      {
        "time": 108.5,
        "label": "Two interaction views",
        "text": "For each use case, the actor-system model pairs a user action with the visible response. The object interaction model explains which internal participants exchange messages to produce it."
      },
      {
        "time": 119.833,
        "label": "Reading sequences",
        "text": "In each pair, the first diagram analyzes the manual process. The second describes the software design. Vertical lines represent participants over time. Read horizontal arrows in order."
      }
    ],
    "start": 496.333
  },
  {
    "key": "sequences",
    "title": "UML sequences for all eight use cases",
    "duration": 133.667,
    "items": [
      {
        "time": 0.0,
        "label": "Search \u00b7 manual",
        "text": "Read each sequence from top to bottom. On the manual desk, the librarian checks both the card index and the shelf."
      },
      {
        "time": 7.333,
        "label": "Search \u00b7 design",
        "text": "In the design, the browser sends a search query. The route ranks the catalog matches and returns their availability."
      },
      {
        "time": 14.5,
        "label": "Reading \u00b7 manual",
        "text": "A visitor requests a book for the reading room. The librarian hands over the copy and puts it back after use."
      },
      {
        "time": 21.333,
        "label": "Reading \u00b7 design",
        "text": "The system creates a reading record for that copy. Finishing the visit releases it for the next reader."
      },
      {
        "time": 27.833,
        "label": "Registration \u00b7 manual",
        "text": "The librarian checks the register before assigning a membership number to a new applicant."
      },
      {
        "time": 33.5,
        "label": "Registration \u00b7 design",
        "text": "The application validates the details and stores a unique email address. A membership number does not grant staff access."
      },
      {
        "time": 41.5,
        "label": "Checkout \u00b7 manual",
        "text": "A member presents a card. The librarian checks the shelf and the loan ledger before handing over a copy."
      },
      {
        "time": 48.333,
        "label": "Checkout \u00b7 design",
        "text": "The service checks eligibility, availability and the waiting list. It then saves the loan and displays the due date."
      },
      {
        "time": 56.0,
        "label": "Rejected checkout",
        "text": "Here is an alternative path. The selected member has been suspended. The service refuses checkout. The test compares all seven tables to confirm that nothing changed."
      },
      {
        "time": 66.333,
        "label": "Return \u00b7 manual",
        "text": "The librarian finds the open entry, checks the original deadline and records the return."
      },
      {
        "time": 72.5,
        "label": "Return \u00b7 design",
        "text": "The service uses the saved deadline to calculate a late fee. It closes that loan only once."
      },
      {
        "time": 79.0,
        "label": "Reservation \u00b7 manual",
        "text": "When no copy is free, a paper waiting list records who asked first."
      },
      {
        "time": 83.833,
        "label": "Reservation \u00b7 design",
        "text": "The application rejects duplicate requests and preserves the order of members waiting for the title."
      },
      {
        "time": 90.0,
        "label": "Reservation rules",
        "text": "A member already holding this title cannot join the queue. After a return, the first member gets priority, and the remaining requests keep their order."
      },
      {
        "time": 99.0,
        "label": "Inventory \u00b7 manual",
        "text": "When stock arrives, staff check the index and record the accession number of each physical item."
      },
      {
        "time": 105.0,
        "label": "Inventory \u00b7 design",
        "text": "The application creates a title and its first copy. Staff can add further copies to the same title."
      },
      {
        "time": 111.667,
        "label": "Reports \u00b7 manual",
        "text": "A supervisor requests a count. The librarian compares the ledger with the books on the shelf."
      },
      {
        "time": 117.667,
        "label": "Reports \u00b7 design",
        "text": "The route reads the circulation records and renders the totals. The export request delivers a spreadsheet-ready history."
      },
      {
        "time": 125.167,
        "label": "Access control",
        "text": "A visitor trying to export the loan history gets a forbidden response. Hiding the export button alone would leave the underlying route unprotected."
      }
    ],
    "start": 628.5
  },
  {
    "key": "editing",
    "title": "Editing and saving UML",
    "duration": 45.167,
    "items": [
      {
        "time": 0.0,
        "label": "Open the model",
        "text": "Open the first activity diagram and choose Edit. Work on a copy so that the original atlas stays intact."
      },
      {
        "time": 7.0,
        "label": "Insert an action",
        "text": "Select Insert action. The plus signs show where the editor can split a connector into two arrows."
      },
      {
        "time": 13.5,
        "label": "Name the step",
        "text": "Choose a connector and type Check shelf. Apply the change to give the new action its name."
      },
      {
        "time": 19.167,
        "label": "Verify the links",
        "text": "Trace the two arrows through the new action. The surrounding sequence stays connected."
      },
      {
        "time": 24.333,
        "label": "Undo and redo",
        "text": "Undo the label and the insertion to restore the earlier diagram. Redo both steps to bring the change back."
      },
      {
        "time": 31.167,
        "label": "Save the atlas",
        "text": "Save the draw dot I O file. It contains all twenty-five models, including the changed activity."
      },
      {
        "time": 37.667,
        "label": "Reopen and confirm",
        "text": "Open the saved file and find Check shelf again. This verifies the edit survived a complete save and reload."
      }
    ],
    "start": 762.167
  },
  {
    "key": "engineering",
    "title": "From the design to the code",
    "duration": 92.667,
    "items": [
      {
        "time": 0.0,
        "label": "Implementation",
        "text": "In the public repository, start with the README. The Flask routes are in app dot py, the lending rules in library dot py, and search in catalog dot py."
      },
      {
        "time": 10.167,
        "label": "Layer boundaries",
        "text": "The browser displays a form. Flask verifies the staff role. The service makes the lending decision, and SQLite stores the result. Each layer has a distinct job."
      },
      {
        "time": 20.833,
        "label": "Cohesion and coupling",
        "text": "The member number can come from a keyboard, a camera or a QR image. All three paths use the same checkout rules, so changing the scanner leaves lending logic untouched."
      },
      {
        "time": 31.167,
        "label": "Data integrity",
        "text": "The copy identifier links a loan to a specific item. The member identifier links it to a borrower. A return fills in the return date and preserves the original record."
      },
      {
        "time": 41.833,
        "label": "One open loan",
        "text": "This unique index covers rows with an empty return date. It blocks a second open loan for a copy while allowing any number of completed loans."
      },
      {
        "time": 50.833,
        "label": "Atomic checkout",
        "text": "Flask starts a write transaction before the checks. On success, the loan, queue update and audit entry commit together. A rejected operation rolls back."
      },
      {
        "time": 61.167,
        "label": "Application interfaces",
        "text": "The public catalog returns JSON. Loan records and QR images require staff access. Only the administrator can download a signed snapshot."
      },
      {
        "time": 70.833,
        "label": "Ranking related books",
        "text": "We build a word profile from titles, authors, categories and keywords. Term frequency measures repetition. Inverse document frequency gives more weight to rarer terms."
      },
      {
        "time": 82.0,
        "label": "Similarity",
        "text": "Cosine similarity compares the direction of two profiles. A shared, distinctive programming term helps Refactoring rank above a novel after Noor borrows Clean Code."
      }
    ],
    "start": 807.333
  },
  {
    "key": "lab",
    "title": "Acceptance checks and policy changes",
    "duration": 119.5,
    "items": [
      {
        "time": 0.0,
        "label": "Engineering lab",
        "text": "In rehearsal mode, we open the engineering lab. Each check uses a temporary database, so the library at the desk stays unchanged."
      },
      {
        "time": 8.5,
        "label": "Trace a requirement",
        "text": "Select test four and run it. Compare the expected due date with the actual result, then inspect the rejected duplicate loan."
      },
      {
        "time": 16.333,
        "label": "Run all checks",
        "text": "Run the eight functional and five quality checks. The saved verification record includes sixty-two observations across these thirteen scenarios."
      },
      {
        "time": 25.667,
        "label": "Offline persistence",
        "text": "The first quality check closes and reopens a temporary database. It finds the same borrower and return date, and the database integrity check succeeds."
      },
      {
        "time": 35.5,
        "label": "Staff authorization",
        "text": "The second check verifies that guests cannot check out books. A librarian can open the desk, while audit access and restoration remain restricted to administrators."
      },
      {
        "time": 46.0,
        "label": "Alternative interaction",
        "text": "Open test five. An old return form arrives after another member has borrowed the copy. The system must reject the old form without changing any table."
      },
      {
        "time": 55.833,
        "label": "Concurrent requests",
        "text": "The concurrency check sends reading and borrowing requests for the same copy. Only one of the two clients can succeed."
      },
      {
        "time": 63.333,
        "label": "Bilingual behavior",
        "text": "The fourth check compares the results for coding and programming after a language switch. The direction changes to right to left and the same five title identifiers remain."
      },
      {
        "time": 73.5,
        "label": "Verifying recovery",
        "text": "The fifth check saves six members and eight loans. After adding a member and a loan, it restores the backup and compares every original field. The records match."
      },
      {
        "time": 83.833,
        "label": "Change request",
        "text": "Change the loan period to twenty-one days. The first loan keeps its original deadline. The second gets the later date."
      },
      {
        "time": 91.333,
        "label": "Compare fees",
        "text": "Both books come back on December eighteenth. The first loan costs six pounds in late fees. The second is on time."
      },
      {
        "time": 99.333,
        "label": "Change control",
        "text": "To adopt this policy, the team would update requirement four, revise the checkout test and review the sequence diagrams. We would run regression checks before merging the change."
      },
      {
        "time": 110.333,
        "label": "Verification record",
        "text": "Save the observations as JSON or print the five-page record. The last two pages document the alternative interactions and their recovery steps."
      }
    ],
    "start": 900.0
  },
  {
    "key": "closing",
    "title": "Results, limitations and next steps",
    "duration": 55.5,
    "items": [
      {
        "time": 0.0,
        "label": "What we verified",
        "text": "We began with two requests for the same book. Our demonstration showed how the copy record, the waiting list and the transaction checks decide who can use it."
      },
      {
        "time": 9.5,
        "label": "Running Folio",
        "text": "The online version gives each browser a temporary demo. Use fictional records and reset it from the demo menu. Changes in one browser stay separate from other visitors."
      },
      {
        "time": 19.833,
        "label": "Offline presentation",
        "text": "For the original one-desk system, extract the offline package on Windows with Python installed. Start saves the library locally. Rehearse creates a fresh practice library."
      },
      {
        "time": 30.833,
        "label": "Before real use",
        "text": "The demonstration uses public staff PINs and sample data. A real deployment needs individual staff accounts, a privacy review, tested backups and measurements from the actual desk."
      },
      {
        "time": 42.0,
        "label": "Conclusion",
        "text": "Folio connects eight user goals to working features, their UML models and repeatable checks. The report, diagrams, test evidence and complete source code are linked alongside this presentation. Thank you."
      }
    ],
    "start": 1019.5
  }
];
