# Folio · Library Management System

Tanta University · Faculty of Engineering · Software Engineering CCE 418

[Play the full presentation](https://folio-cce418.vercel.app/videos.html) · [Try the demo](https://folio-cce418.vercel.app/) · [Project guide](https://folio-cce418.vercel.app/Folio.html) · [Download the offline edition](https://github.com/Abdelrahman-Nashaat/folio-library/releases/latest/download/Folio-Offline.zip)

### Presenting Folio

[Play the Arabic presentation](https://folio-cce418.vercel.app/videos.html#arabic) · [Download the Arabic MP4](https://folio-cce418.vercel.app/docs/videos/arabic.mp4)

The 26 minute 3 second Arabic edition follows the same 11 chapters with Egyptian Arabic narration, English technical terminology and the original visuals. Use the chapter menu to jump between topics, or expand the timed transcript to select an individual explanation. The Arabic MP4 includes chapter markers and plays independently of the English offline ZIP.

Open **videos.html** and press Play once for a continuous 17 minute 55 second presentation. The English narration is synthesized. The presentation combines captures of the running system, diagrams from the UML atlas, source excerpts and the recorded checks. The video includes visible captions. Expand the transcript to jump to any of 122 explanations. For a classroom without internet, play **docs/videos/presentation.mp4** locally.

| Start | Chapter |
| --- | --- |
| 00:00 | [The library problem](https://folio-cce418.vercel.app/videos.html#opening) |
| 00:47 | [Requirements and feasibility](https://folio-cce418.vercel.app/videos.html#planning) |
| 03:45 | [Finding and saving books](https://folio-cce418.vercel.app/videos.html#discovery) |
| 04:51 | [Membership and circulation](https://folio-cce418.vercel.app/videos.html#desk) |
| 06:51 | [Reservations, reports and recovery](https://folio-cce418.vercel.app/videos.html#operations) |
| 08:16 | [UML workflows and architecture](https://folio-cce418.vercel.app/videos.html#models) |
| 10:28 | [The 16 sequence diagrams](https://folio-cce418.vercel.app/videos.html#sequences) |
| 12:42 | [Editing and saving UML](https://folio-cce418.vercel.app/videos.html#editing) |
| 13:27 | [Implementation](https://folio-cce418.vercel.app/videos.html#engineering) |
| 15:00 | [Acceptance checks and policy changes](https://folio-cce418.vercel.app/videos.html#lab) |
| 16:59 | [Results and limitations](https://folio-cce418.vercel.app/videos.html#closing) |

### Hosted edition

Choose **Staff sign in** and enter **4180** for the demo administrator or **4181** for the librarian. The **Demo & videos** menu includes reset, the guide and the video library. Signing in adds the lab and live checkout. Use fictional information only.

Every hosted request uses a temporary in-memory SQLite database. The browser holds demo changes in a signed, readable session cookie. A reset clears the session. Multiple tabs share this cookie and simultaneous changes in separate tabs can overwrite each other. The hosted demo has limited storage. Use the local edition for persistent records or a larger exercise.

For deployment, run **python tools/web_build.py** and deploy **.qa/webapp** as a Flask project with a private random **FOLIO_KEY** environment variable. The deployment excludes the working database and any local keys. The offline edition requires no hosting account.

To regenerate the films on Windows, install the optional authoring dependencies Playwright, PyMuPDF, Pillow, edge-tts and imageio-ffmpeg. With Microsoft Edge installed, run these Python scripts under **tools** in order. Start with **narrate.py** (sends the English script to the speech service), then **film.py**, **briefings.py**, **render.py** and **videos_check.py**. The included videos play without those tools.

For the Arabic edition, also install NumPy. After capturing the same visuals, run **python tools/narrate.py --arabic** to synthesize the Arabic script, then **python tools/render_arabic.py** to generate the chaptered video, captions and transcript. Both voices use synthetic speech.

### Project overview

Folio tracks physical copies across the reading room, home loans and reservations. It runs on one laptop with synthetic records. The course report explains how each workflow connects to the requirements, diagrams and acceptance tests.

**Start with [Folio.html](Folio.html)** after extracting the ZIP. The project guide opens directly in Edge without a server. Select **Use cases → Borrow a copy** to compare the manual and design sequences, open the diagram editor, jump to report page 13 or review the normal and exceptional outcomes for T04. The guide shows the saved evidence. For a fresh run, open **Rehearse.cmd** and use the Engineering lab.

![Folio Worlds showing Dune during a solar eclipse](docs/Worlds.png)

## Explore Worlds

[Watch the 15-second walkthrough](docs/Folio-Worlds.mp4)

Open Folio as a visitor to see six featured books. Click a book to bring it closer, drag to turn it, or click **Drag to rotate** to flip it over. Click again on the book or press Escape to return. The left and right arrow keys and the landscape thumbnails switch books. **View book** opens the live copy list. The bookmark saves the title to **My shelf**.

The book uses local Three.js modules and WebGL 2. Browsers without WebGL show the illustrated cover with the same details and shelf controls. Staff land on the working catalog after sign-in and can open Worlds from there.

## Gallery

[Watch the 25-second tour from the gallery to a completed checkout](docs/Folio-Tour.mp4)

![Gallery with Dune at the center of seven book covers](docs/Gallery.png)

Choose **Gallery** in the visitor menu or use the gallery icon next to the grid and list controls. The gallery follows the current search, filters or personal shelf. Drag the covers, use the arrow keys or move the slider. Home and End jump to the first and last titles. The shuffle button selects a different title. Click the center cover to inspect copies. Escape closes the details first, then the gallery.

The gallery uses CSS 3D transforms and displays up to seven jackets at once. The landscape is stored locally. Both the illustrated jackets and the typographic covers for new books work in this view.

## Explore the catalog

![Folio catalog in the valley library](docs/Catalog.png)

Use the arrows on the illustration to switch between the valley, observatory and airship. The sun or moon in the header switches between dark and light modes. The app respects the operating system’s reduced motion preference.

Press **/** to focus search. Combine a topic with a category or availability and switch between covers and a list. **Surprise me** chooses a book from the visible results. Use the bookmark beside a book or in its detail view to add it to **My shelf**. The shelf belongs to this browser session and is separate from library membership and reservations. It can hold up to 150 titles. On a shared computer, remove personal bookmarks before leaving.

![Dune with its illustrated header, copy availability and related books](docs/Book.png)

Type **coding** to preview four matches. Press Enter to see the full results, or use the arrow keys and Enter to open a preview. Escape dismisses the suggestions. A visitor can follow **You might also like** to another title. Folio compares the selected book with the full collection using the same term weights as the recommendation engine. Staff see individual copies and circulation actions instead.

[My shelf](docs/Shelf.png) displays up to three saved jackets above the list. Select one to open the book. Removing its bookmark updates both the shelf and the jackets.

## Start on Windows

1. Extract the entire offline ZIP to a writable folder. Keep the vendor folder beside app.py. Python 3.13 is installed on the demonstration laptop.
2. Double-click **Rehearse.cmd** for a fresh practice library, or **Start.cmd** to keep records between launches. Leave the small server window open. If the browser stays closed, use the loopback address printed there.
3. Search as a visitor, or choose **Staff sign in**. Administrator PIN **4180** enables all screens. Librarian PIN **4181** enables circulation, members, catalog management and reports.
4. Press Ctrl+C in the server window to stop. Start.cmd retains your records. Each Rehearse.cmd launch creates a separate temporary database and signing key. Rehearsal snapshots are usable only within that run.

The GitHub source checkout omits vendor. On its first launch Start.cmd installs the two dependencies and their supporting packages into vendor using pip. This requires a network connection once. The offline ZIP includes them. Use Python 3.13 on Windows. No external accounts, API keys or hosted database are required.

## Present the project

- [Engineering report](docs/report/Folio.pdf) and [editable Word version](docs/report/Folio.docx)
- [UML atlas](docs/uml/Folio.pdf) · [offline editor](docs/uml/Edit.html) · [editable draw.io file](docs/uml/Folio.drawio)
- [PowerPoint with speaker notes](docs/slides/Folio.pptx)
- [API reference](docs/API.md) and [test evidence](docs/verification.txt)
- [Five-page verification record](docs/Acceptance.pdf) and [machine-readable observations](docs/acceptance.json)

### Engineering lab

Launch **Rehearse.cmd**, choose **Staff sign in**, use administrator PIN **4180**, then open **Rehearsal → Engineering lab**. The lab accompanies the English course report. It runs entirely on the demonstration laptop.

![Engineering lab with the checkout requirement, test results and design sequence](docs/Lab.png)

1. **Verification.** Select T04 and run it. Follow the link to FR04 on report page 13, compare the manual and design sequences, then select **Run all checks**. Every scenario starts with a fresh temporary SQLite database. Save the results as JSON or select the printer icon for a five-page A4 record. The report distinguishes untested cases from passes.
2. **Models.** Open the manual activity diagram and select **Edit model**. Choose **Insert action** and the first plus sign. Name the step “Check shelf”, apply it and save a new draw.io file. Use **Open saved file** to review the change. [Editor instructions](docs/uml/README.md)
3. **Loan policy.** Select 21 days and run both loans. The original deadline remains 15 December. The new deadline is 22 December. On 18 December the fees are EGP 6 and EGP 0 respectively. The experiment changes only the temporary test instance. The desk keeps its 14-day rule.
4. **Feasibility.** At 20 transactions a day, reduce the time saved from 90 to 30 seconds. The five-year net value changes from EGP 25,000 to a loss of EGP 5,000. Reset to the estimates in the report. The figures value staff time and depend on assumptions that require a pilot.

The 13 checks follow T01–T08 and Q01–Q05 on report pages 7 and 10–17. They exercise Flask requests and SQLite with a simulated date starting on 1 December 2026. Q01 reopens the same local database in a fresh app. A physical network disconnection is a separate demonstration. Q03 races two independent clients for C4. Q05 compares every member and loan field before and after a restore. Test files and rehearsal data are separate from saved records.

### Alternative interactions

Open **T05 → A copy has changed hands** after running the checks. Copy C4 has already passed from M6 to M1. A second return request still carries M6’s old loan identifier. Folio rejects it and leaves M1’s loan open. The lab compares every row in all seven application tables before and after that request. It can detect a wrong write even when the desk displays the expected error.

Each functional case includes one such extension of the actor–system interaction model (ASIM). See pages 4–5 of the verification record for the actor action, system response and next step for all eight cases. The full run records 46 main observations and 16 additional observations for those extensions.

### Live checkout for the final slide

![Live checkout of Clean Code in the rehearsal library](docs/Checkout.png)

1. Launch **Rehearse.cmd**, select **Staff sign in** and sign in as administrator with PIN **4180**. Open **Rehearsal** and select **Live checkout**.
2. The two copies of *Clean Code* have different states. C5 is on loan and C4 is available. Select **Lend C4 to Noor Ali · M6**. The count falls from **1 / 2** to **0 / 2** and the due date appears.
3. Select **Return C4**. One copy becomes available again. Open **C4 loan history** to show that the returned loan remains on file. In Members, open Noor Ali’s card to see how that history affects recommendations.

This screen uses the same checkout and return operations as Circulation. It runs only in a temporary rehearsal library. Restart Rehearse.cmd to restore the initial conditions before repeating the demonstration.

### Follow one copy through the staff screens

![Reports showing all 40 copies and eight weeks of loans and returns](docs/Insights.png)

1. In a fresh rehearsal, open **Reports**. The ring counts 35 copies on the shelf and five on loan. A free copy of a title with a queue counts as reserved. A copy being read in the library counts separately.
2. In [Circulation](docs/Circulation.png), enter **M6** and **C4**. Check the preview for Noor Ali, *Clean Code* and the proposed due date. Select **Check out**.
3. In [Members](docs/Members.png), choose **With loans** and search **M6**. The card shows one loan against a limit of three. In Reports, the ring now shows 34 copies on the shelf and six on loan.
4. Return C4 and reopen Reports. The ring returns to 35 and five. Hover over or tab to the latest week to see the issue and return recorded together. Each date on the chart ends a seven-day period. Expand **Loans by month** for the six most recent months with loans.

### Three-minute demo

Launch **Rehearse.cmd**, sign in and expand **Rehearsal** for shortcuts. To reset, stop the rehearsal server and run Rehearse.cmd again. Practice mode leaves your saved library alone.

1. Search **coding**. Explain why a result can match through a related word. Open **Clean Code**. C5 is out and C4 is free.
2. In Members, show Noor Ali's **M6** card. Open Circulation. Enter **M6** and **C4**, then check out. The title now has zero available copies. Return the copy and open M6's card to see related books including *Refactoring*. The history still contributes to recommendations after return.
3. Open **Dune**. Reserve the unavailable title for **M1**. In Circulation filter by **Overdue** and return **C3**. The initial 19-day-old loan incurs five late days on the day of initialization. Try issuing C3 to **M6** first. The service refuses. Click **Prepare pickup** in the queue. Check the prefilled M1 and C3, then confirm checkout. In Reports select **Returned** and search for Dune to show the fee. The CSV always exports the entire history.
4. Start a reading session on **C2**. Try issuing C2 to M6. Finish the session to free the copy. Open Reports to export CSV, then show the administrator audit log.
5. To demonstrate recovery, download a backup in Administration, add a test record and restore the snapshot in the same session. Restore replaces all current records. For a permanent installation, keep data/folio.key together with the database. Only snapshots signed by the matching key can be restored.

### QR demo without a camera

1. Open Circulation in a fresh rehearsal. Choose **Read QR from image** twice, first with [M6](docs/qr/M6.png) and then with [C1](docs/qr/C1.png).
2. Verify the two fields, then choose **Check out**. In Members, open Noor Ali’s card. The new loan, deadline and remaining borrowing capacity are visible there. Current fee estimates exclude completed loans.
3. To make new codes, use **QR PNG** on a member card or **Copy labels** in the catalog. Filter by title or an exact copy ID such as C4. Print the visible labels or save a single PNG. The [sample A4 sheet](docs/qr/Sample-labels.pdf) matches the initial 40 copies. Generate a new sheet after changing the collection.

The optional camera scanner reads the same codes and may require browser permission. The codes contain only a member or copy identifier. Staff still confirm checkout.

### Two-tab integrity demo

Open Circulation in two tabs. In the first, return C3 and lend it to M1. In the older tab, try to return the original C3 loan. Folio compares the loan ID on the old form with the current record and rejects the stale action. Refresh and verify that M1 still holds the book. The same check protects reading sessions.

**Live change.** In library.py change DAYS from 14 to 21, restart and issue another copy. Only new loans change. Existing loans use their saved deadline. Explain which requirements, tests and diagram labels need revision. For diagram edits open docs/uml/Edit.html locally and follow the atlas README.

## Implementation map

| File | Responsibility |
|---|---|
| app.py | Flask routes, roles, HTML views, exports and signed backups |
| library.py | SQLite tables, sample data, transactions and lending rules |
| catalog.py | Sample catalog and offline TF-IDF cosine ranking |
| editions.py | Presentation order, jacket matching and brief descriptions |
| static/collection.js | Scene controls, bookmarks, layout and keyboard interactions |
| static/book.js | 3D binding, jacket textures, lighting and rotation using Three.js |
| templates/worlds.html, static/worlds.js and static/worlds.css | Featured selection, navigation and fallback covers |
| templates/main.html | Jinja screens and English / Arabic labels |
| static/ui.js | Local QR decoding, member filtering and camera controls |
| static/style.css | Responsive layout, theme and card printing |
| test_folio.py | Disposable test databases and concurrent request checks |
| lab.py and scenarios.py | Rehearsal routes, requirements mapping and isolated acceptance scenarios |
| extensions.py | Alternate use-case paths and checks for unintended database changes |
| templates/lab.html and static/lab.js | Results, diagrams, loan policy and cost sensitivity |
| test_lab.py and tools/lab_check.py | Check isolation, detect a deliberately wrong deadline, validate Edge and reopen edited models |

Search expands a small English and Arabic synonym dictionary before comparing weighted term vectors. Recommendations aggregate previously borrowed titles and exclude those already read. This is a small content-based model with a limited vocabulary. It does not call a language model. Reading-room activity has no member link. The catalog labels free copies with pending reservations as **Held for pickup**. The Available filter excludes these titles until the queue clears. Reports include estimated fees on open loans and assessed fees on completed loans. The demo does not take payments.

## Verification and scope

Run **python -B -m unittest -v** from the root. The tests create temporary databases. The optional Edge test requires Playwright, installed separately. Run **python tools/browser_check.py** to capture the app, print a card, scan QR images, transact and check responsive layouts. The scripts under tools/build_* are authoring utilities. Editing the supplied Office and draw.io files directly requires none of them.

Run **python tools/gallery_check.py** with Playwright and Edge for the catalog interaction checks and local screenshot previews.

Run **python tools/visual_check.py** to check search previews, related titles, sign-in retries, all 24 gallery titles, bookmarks, staff filters, copy counts and the weekly chart with disposable data. The checks use Edge with Playwright and include portrait and landscape layouts.

Run **python tools/guide_check.py** with Playwright, Edge and PyMuPDF to check the standalone guide from disk. The test compares its references with the report, UML atlas and acceptance record, loads the diagrams and plays both videos with the browser offline.

Run **python tools/lab_check.py** with Playwright and Edge to reproduce the verification record, exercise all 25 diagram previews, edit an activity and test the financial calculations. It writes the test artifacts under .qa.

Run **python -B -S tools/offline_check.py** from the extracted package to extend Q01. Three separate Python processes issue C4, return it and verify the recorded history. Each process blocks Python socket connections, address lookups and datagram sends. The check leaves the laptop’s network settings unchanged.

Run **python tools/worlds_check.py** with Edge and WebGL 2 to check all six worlds, rotation, close-up, keyboard controls, bookmarks, responsive layouts and the illustrated fallback. Three.js is bundled under its [MIT license](static/three-LICENSE). The six landscapes are AI-generated artwork for this project.

Staff PINs are demonstration credentials visible in source. The service listens only on 127.0.0.1. Keep it on the demonstration machine. Use fictitious names and addresses. Signed backups detect changes but do not encrypt their contents. Data, snapshots, signing keys and local tooling are excluded from Git. Third-party code in static includes Lucide icons and jsQR with their license files. Local fonts include EB Garamond, Manrope and Noto Sans Arabic with their licenses. The library panoramas and 24 alternate jackets are AI-generated artwork for this demo. Newly entered titles receive a typographic cover unless the title and author match a known jacket.
