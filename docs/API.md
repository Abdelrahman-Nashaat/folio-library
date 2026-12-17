# Folio HTTP interface

Use the origin printed by Start.cmd. The port is allocated on each launch. Requests share the browser session. Open a new tab on the same origin after signing in for protected resources. Successful reads return HTTP 200. Missing privileges return 403. The browser posts form fields and follows a 302 redirect to the updated page. Read the status banner for validation errors.

## Read endpoints

| GET path | Access | Result |
|---|---|---|
| /api/catalog | Public | Array with id, title, author, category, tags, active, total, available and reserved |
| /api/catalog?q=coding&category=Computing&available=1 | Public | Ranked matching titles with a free copy and no reservation queue. Omit available to show all states. |
| /api/preview?q=coding | Public | Up to four search matches with id, title, author, art, available and reserved. Supports the same category and availability filters. Add shelf=1 to restrict results to this browser’s bookmarks. |
| /api/preview?related=3 | Public | Up to three other titles ranked by similarity to book 3 across the active catalog. A missing or inactive ID returns an empty list. |
| /api/loans | Staff | Array with id, copy, member, issued, due, returned, fine, name and title |
| /demo | Staff in rehearsal | Interactive C4 checkout and return using the same form operations as Circulation. The saved library returns 404 for this route. |
| /reports?find=C4 | Staff | Loan history with the copy filter prefilled. The CSV still includes the complete history. |
| /qr/C4 or /qr/M6 | Staff | SVG containing a copy or member ID |
| /labels | Staff | Printable HTML sheet of active copies with title and exact ID filters |
| /export.csv | Staff | UTF-8 CSV with a header and current loan history |
| /backup | Administrator | A signed snapshot for this installation |

IDs in JSON are integers. Dates use YYYY-MM-DD. An open loan has returned set to null. Fines are integer EGP. For instance, a copy due on 2026-12-15 and returned on 2026-12-17 costs 4 EGP at the default rate.

The available field counts physically free copies. The reserved flag is 1 when at least one request is waiting. A free copy of such a title can go only to the first member in line. The public catalog never names the member. Staff can use Prepare pickup on the circulation page. It fills the member and copy fields without creating a loan. POST /action/borrow rechecks priority when staff confirm.

## Rehearsal lab

The temporary server started by Rehearse.cmd also provides the following staff-only resources. Each lab run creates an independent application instance and removes its database after the check.

| Method and path | Result |
|---|---|
| GET /lab | Engineering lab and requirements map |
| GET /lab/file/report, /lab/file/atlas or /lab/file/editor | Course report, diagram atlas or editable model. Use ?page=17 on the editor for the checkout sequence. |
| POST /lab/check/T01 through T08, Q01 through Q05 | One isolated scenario with a timestamp, elapsed milliseconds, status and observations |
| POST /lab/check/policy | Send a days field from 1 through 60. Compare two loans and their fees under the original and proposed policies. |

T01 through T08 also run an alternate interaction in a second temporary database. In the JSON response, rows with `extension` set to true describe its observed response and the names of any changed tables. Both the main and alternate checks must pass for the case to pass. If the main scenario stops early, the alternate path remains untested.

## Form operations

The catalog also accepts **POST /shelf/{book_id}** for active titles. It toggles the bookmark in this browser session and returns a JSON boolean under the saved key. A missing title returns 404 and exceeding 150 bookmarks returns 409. Use **GET /?shelf=1** to show that shelf. This public operation does not change circulation records.

Use POST /action/ followed by an action from this table. Use same-origin requests. Optional back is a local path. A successful business operation writes one audit event in the same database transaction. A failed validation rolls back the attempted write.

| Action | Form fields |
|---|---|
| login | role and pin from the demo guide |
| logout, lang, dark | No fields |
| register | name, email |
| edit_member | member, name, email |
| toggle | member |
| new | title, author, category and optional tags |
| edit | book plus the fields for new |
| add, archive | book |
| retire, read | copy |
| finish | copy and record (active reading ID from the form) |
| return | copy and record (active loan ID from the form or the id field of /api/loans) |
| borrow | member, copy |
| reserve | member, book |
| cancel | reservation |
| restore | snapshot as a multipart file and confirm=on, administrator only |

Use integer IDs for book, reservation and record. Member and copy accept integers or prefixed values such as M6 and C4. Login, logout, bookmarks and display settings are public. The API relies on local demo sessions. It is intended for coursework on a single machine.

The service checks the record ID inside the write transaction. If a staff member submits an old form after the same physical copy has been issued again, the new loan or reading stays open. Refresh the page and verify the current borrower before submitting again.
