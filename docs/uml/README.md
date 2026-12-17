# Folio diagram atlas

Open **Folio.pdf** for the presentation. Its bookmarks follow the same order as the editor.

| Pages | Subject |
|---|---|
| 1–2 | Manual and proposed activity flows |
| 3 | Functional decomposition |
| 4–6 | Use cases by iteration and subsystem |
| 7 | Logical architecture |
| 8 | Domain classes, associations and multiplicities |
| 9 | SQLite fields and foreign keys |
| 10–11 | UC01 · Search catalog |
| 12–13 | UC02 · Record in-library reading |
| 14–15 | UC03 · Register member |
| 16–17 | UC04 · Borrow copy |
| 18–19 | UC05 · Return copy |
| 20–21 | UC06 · Reserve title |
| 22–23 | UC07 · Manage titles and copies |
| 24–25 | UC08 · Reports |

## Live edit in the exam

1. Double-click **Edit.html** in this folder. It runs offline in Edge or Chrome.
2. Choose page 17 and click “Show due date”. Change the wording, press **Apply**, and check the result. **Undo** reverses one change. **Redo** restores it.
3. Choose **Save .drawio** to download an editable copy of all 25 pages. Reopen that copy with **Open saved file**. Use **Print page** for a single-page PDF.
4. On activity pages 1 and 2, choose **Insert action**. Five long arrows per page can each accept one new action. Select a plus sign to split the arrow. Use one or two short lines for the action label and click **Apply**. For example, add “Check shelf” between “Consult the index” and the first decision on page 1.
5. Save the edited atlas and reopen it to verify the new action and both arrows. The offline editor reconstructs its supported insertions and labels from the file. For free positioning, additional nodes or other structural changes, use draw.io Desktop and keep those edits in draw.io. Arrows are separate vector elements.

## Reading the sequences

Each even page from 10 onward shows an informal scenario for discussion with staff. These manual procedures are modeling assumptions. The following odd page shows the successful interaction in the proposed system. Time runs downward. Solid arrows denote requests and dashed arrows denote replies. The diagram follows the principal scenario, such as adding the first copy of a new book for UC07.

Design sequences summarize the main messages. Flask routes call the Library service. Database message names describe SQL operations, which can span several statements. A successful command also writes its audit event in the same transaction. The route redirects and refreshes the display. The diagrams combine these steps for clarity.

## Rebuild the original atlas

From the project root, run `python tools/build_uml.py` with PyMuPDF installed. This regenerates all three original files in docs/uml and does not read in changes from the editor. Keep modified files under separate names.
