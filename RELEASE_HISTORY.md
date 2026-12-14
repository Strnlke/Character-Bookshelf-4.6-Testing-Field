# Release History — Character Bookshelf

## v4.6 Full Test 2 — Permission clarity and quiet synchronization (QA only)

**December 13, 2026 | Base: Full Test 1; stable rollback v4.5.10. Not production approved.**

Chief QA reported successful Full editing operation, slight navigation slowdown, a sub-second blank Timeline transition, flashing and refresh notifications in a linked window, and apparent editing in all windows despite View only being selected. The exact live Edge permission failure was not independently reproduced. Inspection established that FT1's mode toolbar could scroll away and its child-mode selector did not set the current mode; its auto-sync called the legacy full refresh, clearing Undo broadly and rebuilding the page. FT2 makes those distinctions explicit and hardens permissions rather than assuming the report was only confusion.

### Changes
- The startup selector now requires an explicit mode before connecting. The fixed, measured header displays the actual mode. The separate **New window mode (not current)** selector controls children only. Full editing and View only launch view-only children; Parallel profiles can launch parallel or view-only children. Close all connected editors and reconnect to change mode; the release does not introduce live mode switching. Linked fallback retains its assigned mode. Mixed application/core versions fail closed at startup when the version check runs.
- Direct and linked View only connections use read permission; directory wrappers remove create options and block disk writes/removals. Restricted inputs are genuinely read-only or disabled, and capture-phase event and save guards remain. Existing read-only text can be selected and copied. Full editing remains unrestricted. Parallel mode still limits mutation to profile text/creation; other library operations remain gated.
- Auto-sync receives changed paths and reads only current-novel profile files. Verified profile data updates in memory, redraws the affected view only when needed and leaves the tree intact for note-only changes. Dirty/focused editors are not overwritten. Structural changes, other-novel paths, missing or mismatched files and unsupported views show **Changes elsewhere · Sync from disk**; an explicit sync is required for those changes. This is a deliberate staged limitation, not universal live sync.
- Automatic profile updates no longer call the legacy Refresh view path or its toast. Only the changed profile's editor Undo scope is invalidated; unrelated scopes are retained. Explicit manual refresh still invalidates potentially stale Undo as in v4.5.10. Do not restore stale undo after an external change.
- Reduced repeated banner writes and mutation-observer work (particularly in Full editing); ignore revision-copy notifications and suppress the Timeline entry animation. Timing on TinyDS has not been benchmarked. The reported slowdown and blank transition need user retest. No weakening of verified saves, locks, or journaling to optimize speed.
- No mandatory disk-format change, new manuscript/map behavior, docking or visual overhaul. Existing limitations on locks across profiles/machines/older releases still apply.

### Developer verification
65/65 Node regression tests passed (two version assertions updated for FT2). 38/38 Chromium DOM integration checks passed using simulated handles, Web Locks, storage, broadcasts and child attachment, including direct and linked View only fields, disabled delete, fixed mode indicator, blocked model mutation, quiet sync, retained unrelated Undo, note-only tree stability, explicit structural refresh notice, concurrent conflicts, draft export, simulated interruption and rollback with untouched v4.5.10. Zero unexpected page errors in that run. Native Chromium origin navigation was blocked before assertions by ERR_BLOCKED_BY_ADMINISTRATOR. No native Edge, actual USB, physical performance, or full legacy browser-suite rerun is claimed for FT2. FT1 legacy results below are historical only. The user-reported issues remain pending live acceptance.

### Chief QA acceptance sequence
1. Close all FT1 QA windows after exporting any needed unsaved drafts. Preserve a separate TinyDS backup; disconnect CB Flash. Deploy the FT2 delta over the complete FT1 Testing Field (not production). Reopen in isolated QA browser context; confirm 4.6 Full Test 2 in fixed header/footer.
2. **View only first:** choose View only explicitly before selecting TinyDS, then select a writer and novel. Confirm current mode reads View only. Try typing in character notes, deleting, editing tree/timeline and writing desk; no changes should save. Open a linked workspace; confirm View only in both and independent navigation. Close one, verify the other remains usable.
3. Close viewers. Open Full editing and a linked View only window. Edit one character in Full editing; verify the viewer updates its displayed profile without an automatic refresh toast, or the tree stays stable if its display has not changed. Structural changes may require Sync from disk. Verify Full editing still saves, and report Timeline transition/latency.
4. Only after this passes, close all and reconnect in Parallel profiles. Continue conflict, recovery, USB and real rollback testing. Prefer a separate regular Edge QA profile for persistent crash journals. InPrivate clears them after the final window closes.

**Disposition: QA candidate only; do not publish to production.**

---

# Release History — Character Bookshelf

## v4.6 Full Test 1 — Multi-Window Workspace (experimental QA build)

**December 13, 2026 | Base: complete v4.5.10. Not approved for production.** First integrated build following the independent Alpha 1.1 test lab. Alpha 1.1 passed its 14 planned user tests; that is prototype evidence, not acceptance of this build.

### Scope and safeguards
- Full editing (default): a single unrestricted editing session per library, with linked view-only windows. Existing workspace features remain available in this mode. Close unrestricted editors before starting parallel editors on the same library.
- Parallel profiles: multiple independent profile editors and new-character creation; other writes are blocked, including tree layout, relationships, timeline, manuscript, maps, imports, deletes and portraits. View only: independent reading, with no library writes; map editor is unavailable in restricted modes. This staged scope is deliberate until multi-file operations are audited for concurrency.
- Open workspace creates a linked window pinned to its writer/library with independent navigation. Tree card arrows open profile windows; New character in window opens creation in parallel mode. Clean visible windows synchronize changes; use Sync from disk if necessary. Dirty editors are not automatically refreshed. A folder switch requires closing and starting a fresh workspace.
- Native Web Locks coordinate session modes and exclusive parallel profile writes within the same browser origin/profile. Exact-byte baseline checks detect conflicting revisions; verified revision copies and readback protect writes. Explicit conflict choices preserve an archived local draft or make the local version the next saved version; no automatic merge. Existing on-disk profile and manifest formats are unchanged.
- Character drafts are journaled in browser localStorage when available, scoped to deployment path and library/window/record. Window drafts lists separate copies; Draft recovery JSON exports them. In parallel mode a matching draft can be loaded for review. Restricted-mode Window recovery ZIP contains last observed cached files and separate journals, not a complete live library or guaranteed current copy. Full editing retains existing emergency recovery. Non-profile changes do not gain new browser journaling. Export drafts before closing InPrivate or clearing data.
- No coordination with v4.5.10, standalone maps, another browser profile, another machine or external tools. Never open the same physical library in those environments during a test. No mandatory migration, docking, ultrawide redesign or Glass UI. Browser locks are not a substitute for backups or power-loss durability.

### Install and exercise
1. Keep the original v4.5.10 full release and a separate verified pre-test copy of TinyDS. Physically unplug production CB Flash. Close older editors. Prefer a dedicated regular Edge QA profile; InPrivate clears journals when its last window closes and may restrict folder access.
2. Upload the GitHub Update Only package over the complete v4.5.10 QA repository, preserving paths. Do not upload private library files. Verify the footer says 4.6 Full Test 1. Do not deploy to production.
3. Start Full editing, connect TinyDS, confirm existing library opens, verify ordinary edits and backup. Open a View only window and confirm reading and synchronization. Close all connected windows before switching modes.
4. Start Parallel profiles, connect TinyDS, navigate to a novel and its tree. Set New window to Parallel profile, open two existing characters using their card arrows, then use New character in window. Test independent edits, cross-window updates, and blocked unrelated writes. For conflicts, prepare competing edits promptly (profiles autosave); verify both versions, export drafts, and resolve explicitly. Test actual popups, opener closure, physical USB loss, and abrupt renderer termination using disposable data only.
5. Before rollback, export drafts and make a separate backup of the current QA copy. Close all 4.6 windows; revert the QA deployment commit (or replace the complete site with v4.5.10). Reopen the same TinyDS copy in 4.5.10 and check the new character and edits. Never overwrite later work with an old backup blindly. If incompatible or damaged, stop and use separate copies for recovery.

### QA status
65 Node regression checks, 27 mocked multi-window Chromium checks, and 164 selected legacy Chromium checks passed (256 assertions total across distinct scopes). The 27 checks use actual app DOM in separate frame realms with simulated locks, handles, storage, broadcast and child attachment. The legacy suites exercise core profile (21), recovery (28), timeline (52), manuscript (33), and novel transfer (30) paths with simulated storage, not the new coordination layer. Unmodified v4.5.10 reopened the mock library after parallel saves and creation, read the saved profile and saved again. A refresh race was found and fixed; final mocked integration and Node checks passed. Native browser-origin navigation was blocked by the test environment before assertions (ERR_BLOCKED_BY_ADMINISTRATOR). Real popup handoff, native locks, File System Access, physical TinyDS, complete production regression, draft-loading/keep-local targeted retest, long-running operation and real rollback acceptance remain outstanding. No production readiness claim.

---


## v4.5.10 — Timeline Full-Screen & Export Defaults (QA candidate)

**December 13, 2026 | Base: complete v4.5.9.** Chief QA reported that the Hourly Timeline Full screen button did not expand the workspace. The actual host class was `timelineVisual`, while full-screen CSS targeted `tlVisual`. Correct the selectors, expand the in-app panel to the browser viewport, and rerender on entry/exit using the existing timeline state. Preserve day, interval, zoom, character filter and selected lanes; retain scroll offsets where the new viewport permits. Escape and the Exit full screen button close the view; event dialogs remain accessible. Graph uses the same fixed path. Standard Timeline and Character Creator controls are unchanged. This is in-app full screen, not operating-system full screen.

The existing **Page breaks (Word / PDF)** label is retained. Page breaks start unchecked for each newly opened Download Manuscript session (Extended and Custom); the user can still explicitly enable them. Other export defaults and the original manuscript are unchanged. No storage/schema changes or new dependencies. Browser cache-busting URLs updated for changed runtime assets.

**QA:** 165 fresh passing checks: 65 Node regression, 52 Timeline browser checks and 48 manuscript browser checks. Actual viewport geometry, enlarged canvas viewport, retained lanes/settings, Escape and button exit, and editing in expanded mode verified. Default DOCX has no forced page-break markup; default short PDF fits on one page; explicit opt-in still generates Word and PDF page breaks. New download session resets the checkbox. Tests use injected production HTML/CSS/JS in isolated Chromium, simulated storage and, where required, a test SHA-256 bridge. First Node run had two outdated version assertions, corrected and rerun successfully. Historical Timeline and ZIP-transfer version assertions updated; ZIP-transfer suite not rerun. Existing page-break test now explicitly opts in. Earlier full-screen check only examined a state class; strengthened to check actual geometry. Live Edge, physical USB, full standalone and unrelated browser suites not tested. Keep v4.5.9 and a pre-update library backup for rollback.

**Roadmap:** v4.6 Multi-Window Workspace; v4.7 docking and ultrawide; v4.8 tentative Glass UI. No multi-window implementation in this hotfix.

## v4.5.9 — Direct Novel JSON Import & Export (QA candidate)

**December 13, 2026 | Base: complete v4.5.8 release.** The existing Import novel button accepts `.json` and `.zip` files. Choose the original `4.5.7.json` directly from Claire’s bookshelf, review and confirm. No manual compression or separate writer is necessary. On a novel’s character collection page, Export novel offers Download ZIP and Download JSON. Whole-writer backup/restore remains ZIP-only and unchanged.

Both formats share the existing selected-novel validation, duplicate checks, destination verification, rollback and recovery registration. JSON imports use a versioned bundle with a file manifest and safe paths; canonical exports preserve file bytes as UTF-8 strings or base64 and include CRC-32 per entry for accidental corruption detection. The earlier `character-bookshelf-qa-novel-bundle` version 1 is supported, including structured JSON objects, which are serialized to UTF-8 on import. That legacy format has no per-entry CRC. The source file is not modified. Arbitrary JSON and generic compressed ZIPs are not supported. JSON is limited to 48 MiB decoded payload and 64 MiB encoded file, with the existing file-count limit; use the existing ZIP option for larger novels. Actual maximum-size testing is outstanding. No change to persistent library schemas, map identities policy, separate writer restores, or original-manuscript protection.

**QA:** 143 freshly passed checks: 65 Node, 20 focused JSON browser checks, 30 existing ZIP transfer browser checks, 28 recovery browser checks. The original supplied JSON imported into a disposable Claire bookshelf; existing unrelated files stayed unchanged. Tests covered cancellation, duplicate rejection, rollback of a failed map-index write, invalid data and checksum rejection, direct JSON download, byte-preserving export/reimport, existing ZIP transfer and recovery. Two existing version-only assertions were updated to 4.5.9; other assertions retained. Browser tests use isolated Chromium, injected application scripts, simulated directory handles and a test-only SHA-256 bridge. No live Edge, physical USB, maximum-size, multi-window concurrency, standalone executable or unrelated workspace browser regression testing was performed. Retain the source and pre-update library backup. Use the GitHub Update Only package over complete v4.5.8.

**Roadmap:** v4.6 Multi-Window Workspace; v4.7 docking and ultrawide; v4.8 tentative Glass UI. No coding for these planned features in this release.

## v4.5.8 — Novel Import & Export (QA candidate)

**December 13, 2026 | Base: complete v4.5.7 release.** A writer can now add a selected novel to an existing bookshelf rather than restoring an entire writer as a new profile. On the destination bookshelf choose **Import novel**, select an app-generated ZIP, review the book, and confirm. A writer backup containing multiple books offers a book selector. The existing writer-restore preview also offers **Import a novel instead** when a writer is selected. Whole-writer backup and separate restoration remain available. On the book's character collection page, **Export novel ZIP** creates a portable one-book package.

- Transfer all files inside the chosen novel folder, including profiles, portraits, cover, tree, timeline, notes, character revisions, the imported manuscript, markings, additions, Writing Desk and persistent Undo. The original manuscript and novel payload bytes are preserved; the novel's folder metadata is adjusted to its new location.
- Indexed novel maps, their linked source images and matching map revisions travel with the book. If the source belongs to a series, create an independent series containing only the imported book and copy its series-scoped maps. Map and series IDs are newly allocated to avoid coupling them to existing writer-level data. Existing series and map records are retained, not merged into the imported series. Other novels and unrelated maps are excluded.
- Reject duplicate novel title or ID, conflicting/unsafe paths, corrupted ZIP entries, missing required reference files and invalid supported metadata. Preserve a fresh folder name rather than reusing a populated directory. Read and compare bytes before writes, verify every written file and publish novel.json last. On a detected failure, attempt to roll back only this import's changes; if the destination has changed or becomes inaccessible, report incomplete rollback and retain the source ZIP. Empty staging folders may remain. Successful imports update existing RAM recovery bookkeeping; ordinary recovery exclusions still apply.
- Package format deliberately reuses the app's existing uncompressed writer-backup ZIP container, with a novelPackage flag for one-book exports. A standalone JSON or generic compressed ZIP is not a novel package. Existing 512 MiB / 30,000-file limits apply. No persistent schema migration and no remote service. Cross-tab or cross-computer concurrency and crash-atomic multi-file commits remain outside this release; perform transfers with only one editing window open. Unindexed/orphan map files and unrelated writer metadata are not copied.

**QA:** 123 fresh passing checks (65 Node regression, 30 focused novel-transfer Chromium checks, 28 emergency recovery Chromium checks). The exact prior 4.5.7 QA writer backup was imported into a disposable simulated Claire bookshelf. Existing novel, map and other writer files were byte-for-byte unchanged; writer-level series/map indexes gained only the imported records. Tests also covered cancellation, duplicate protection, a failed shared-index write and corrupt final novel readback with rollback, one-book export and reimport, multi-book selection, map image and revision transfer, unsafe paths and corrupt ZIP rejection, and separate writer restoration. Browser navigation is blocked by the QA environment; tests inject the production scripts, use simulated storage handles and a test-only SHA-256 bridge, and exercise the production map validator through a data-URL module. Live deployment, native File System Access, physical drive failure, multi-tab conflicts, large libraries, mobile and standalone acceptance remain outstanding. Unrelated workspace suites were not rerun. Retain v4.5.7 and back up before installing; use the GitHub Update Only ZIP over the full v4.5.7 release.

**Roadmap:** v4.6 Multi-Window Workspace; v4.7 two-workspace docking and adaptive ultrawide layouts; v4.8 tentative Glass UI. No implementation of these features in this release.

## v4.5.7 — Character Tree PNG Quality Hotfix (QA candidate)

**December 13, 2026 | Base: complete v4.5.6 release.** Chief QA reported poor PNG quality but approved Character Tree PDF. PNG alone now uses a separate vector-to-raster presentation path: crop unused outer margins, retain the original relative card positions and routing, keep names/roles within cards, and wrap the complete relationship list into up to three columns. Render at up to 3x intrinsic vector resolution, limited to 8,192 pixels per side and 24 million pixels total. Oversized diagrams can still be reduced; the download toast reports dimensions and warns when below 1x. Very long card text is abbreviated (names use up to two lines); relationship entries wrap. All characters, including collapsed group members, remain included. As before, this is an expanded schematic rather than a screenshot; portraits, group frames and UI chrome are not added. No new dependencies, schema changes, or library writes beyond the existing pre-export flush. Existing PDF source and raster functions are unchanged.

**QA:** 157 passing checks freshly executed (65 Node, 18 PNG-specific, 26 Character Tree, 21 profiles, 27 existing PDF/UI). Disposable Chromium harness; the tested PNG changed from 2680 x 2010 to 3108 x 1992 with less dead space and three-column legend. A fixture with distant nodes also generated a bounded PNG. The PDF from the same fixture was byte-for-byte identical to the legacy PDF path. Prior visual version assertions were updated only for the app version; unchanged map resource versions remain at 4.5.6. Other browser suites were not rerun. Actual reported PNG was not provided, so acceptance of the user's real tree remains outstanding; no live Edge, physical USB or standalone testing claimed. Retain v4.5.6 and back up before deployment.

**Roadmap:** v4.6 Multi-Window Workspace (synchronization, safe saves and recovery); v4.7 two-workspace Docking and adaptive Ultrawide support (constrain text-heavy layouts; expand canvas-based workspaces); v4.8 tentative Glass UI. These are planning only.

## v4.5.6 — Direct PDF Export & Interface Refinements (QA candidate)

**December 13, 2026 | Base: complete v4.5.5 release.** PDF actions now download real `.pdf` files locally, with no print dialog, intermediate HTML or new tab. Existing PDF viewing is unchanged.

- Profile and whole-novel character collection PDF: paginated text and available portraits.
- Character Tree and World Maps: full graphic rendered onto a PDF page. Raster resolution is bounded to browser-safe limits; SVG remains available for scalable map art. Tree PNG and map PNG/SVG remain unchanged.
- Annotated manuscript PDF: original reference text with inline notes at matched passages and an appendix for notes requiring review. Native PDF sources continue to produce a notes-only report, with page references. Original source download remains byte-for-byte unchanged. For added writing, use Custom Export with Writing Desk additions and notes selected.
- Custom / Extended export: genuine PDF option replaces the print-oriented HTML option; Word and TXT remain. Chapter headings, page breaks, highlights, notes and confirmed additions use the existing export model. The checklist is vertically aligned and the Download action sits beside Back and Close. The approved protection and formatting notices remain.
- Shared `pdf-v456.js` runs entirely locally, without remote services or additional libraries. Standard Western text is selectable; other glyphs use a browser-rendered fallback and may not be searchable or copyable. Visual exports are raster images. Generated files reconstruct content rather than preserving complex original layout. Annotated notes are inline rather than in a side column. Large documents, unusual scripts and actual browser save settings require acceptance testing.
- No library schema change, no migration, no changes to storage/recovery or Writer's Desk editing. Retain v4.5.5 and back up before upgrading. Multi-window v4.7 and tentative glass UI v4.8 remain separate.

**QA:** 331 completed passing checks (65 Node, 27 focused PDF/UI, 5 focused map PDF, 43 manuscript, 37 refinements, 33 workflow, 46 timeline, 21 profile, 26 tree, 28 recovery). A separate 43-check broad map suite was interrupted by environment timeout after 39 passing checks; not included in 331. No live Edge, physical USB, full library restore, standalone or maximum-capacity acceptance claimed. PDF files were parsed using PyMuPDF; representative renders inspected. The older printable HTML assertions were updated to verify actual PDFs; version-only assertions updated for this release.

## v4.5.5 — Manuscript Workflow Refinements (QA candidate)

**December 13, 2026 | Base: complete v4.5.4 release.** Chief QA requested workflow and safety refinements only. No glass UI or multi-window development. The standard Reader remains the default.

- **Writing Desk:** Clear All and Undo remain adjacent but are placed at the far right of the existing toolbar (wrapping as necessary on narrower screens). Copy All, Save, Add to Manuscript, Focus mode and draft exports are unchanged.
- **Custom insertion:** Choose a custom location and continue. The desk attempts a verified save before opening the existing Reader with a movable, collapsible floating panel. Navigate chapters or search original text; choose an Insert here control before a readable original paragraph, or insert at the end. Optional preview is non-persistent. Confirm saves and verifies the addition; Confirm and Cancel return to the originating workspace, restoring the desk draft, selection and scroll where possible. Failed writes retain the proposed addition and permit retry/recovery. Pending writes must be resolved before cancellation or another manuscript change. No separate browser window or multi-window coordination.
- **Protection wording:** New writing is added only to the Character Bookshelf copy; the uploaded source remains unchanged and separately downloadable. Extended export displays the approved note: “Added text may not match your original manuscript's formatting. Review your exported document before submission or publication, as some adjustments may be necessary.” The additional existing export explanation clarifies that reconstructed Word/HTML/TXT exports do not preserve the complete original layout, tables or images.
- **Reader controls:** Edit and Remove on placed additions, including those saved in v4.5.4. Edit opens a movable, expandable editor for the added section only, with word count, save and cancel. Removal requires confirmation. One persistent addition Undo copy restores the last edited/moved/removed section and its placement; a later edit/removal may replace that copy. Manage additions remains available for unplaced text and moving. Neither original bytes nor desk text is changed. The optional added-writing label can be hidden while controls remain available.
- **Character mentions:** Index original text and placed additions in display order, using existing whole-word name/alias matching. Counts and jump-to-match update on addition edits/removals/restores. Original paragraph identifiers remain independent of this index; existing notes and highlights still attach to source paragraphs only. Unplaced additions are not counted until placement review; native PDF text is not indexed.
- **Download Manuscript:** One menu in Reader with Original Manuscript (exact imported bytes), Extended Manuscript (includes placed additions), annotated PDF/source notes report, Custom Export (Word, TXT or printable HTML with options), and Added writing only (TXT). Existing annotated PDF print workflow still reports original source notes only; use combined Custom Export with notes and printable HTML for added text. The Desk's independent draft exports remain where they are; its recovery download is retained. No in-place modification or professional typesetting. Combined export blocks unplaced additions rather than omitting them silently.
- **Data safety:** Existing version-1 sidecar supports an optional `additionUndo` object containing the previous addition and index. No automatic migration or original manuscript edits. Existing 16 MiB sidecar and 2,000-record limits still apply. The same verified save/conflict/recovery pipeline is used. Confirmed attempted changes are recoverable; unconfirmed floating-editor text is not committed to the manuscript or guaranteed by RAM recovery. Keep the tab open; finish or cancel before switching libraries. Imported references remain excluded from emergency RAM recovery. Back up before upgrade; rollback to older code is not certified to preserve new Undo history.
- **Deployment:** GitHub Update Only requires the complete v4.5.4 deployment; preserve paths, never delete existing files or upload writer data, and hard-refresh after GitHub Pages deploys. Full ZIP retained for archives. No live deployment or physical USB tests performed. Multi-window remains planned for v4.7, glass UI for possible v4.8.

**QA:** 342/342 checks passed in completed suites (65 Node, 33 new, 37 prior refinements, 43 prior manuscript, 46 timeline, 21 profile, 26 tree, 43 maps, 28 recovery). The initial maps command timed out after 29 checks; the isolated rerun completed all 43. Isolated Chromium and simulated storage; physical USB/live deployment and full acceptance still outstanding. See QA_REPORT for scope.

## v4.5.4 — Manuscript Workspace Refinements (QA candidate)

**December 13, 2026 | Base: complete v4.5.3 release.** Chief QA requested Copy All, Add to Manuscript, Clear All and Undo. Existing Writing Desk layout, default read-only reader and other workspaces remain intact.

- **Copy All:** copies the complete current plain-text draft, including unsaved text, whitespace and line breaks, without changing selection or writing to disk. Uses the browser Clipboard API; if permission fails, export TXT or copy manually.
- **Clear All / Undo:** adjacent controls. Confirm before clearing. Clear and Undo perform verified saves of the draft and one persistent undo copy in `writing-desk.json`. Undo can swap restored text with newly typed text after confirmation. A second Clear explicitly asks before replacing the previous undo copy. No automatic multi-level history; save/export important writing independently. If a save fails, keep the tab open and use recovery; the attempted draft and undo text remain available.
- **Add to Manuscript:** available for readable DOCX/TXT imports. Choose end of manuscript, end of a chapter (including an added chapter), new chapter at the end, or before a paragraph (select it in Reader or specify its number; preview confirms the location). A separate editable copy is stored as an addition in `manuscript-markings.json`. The desk is not cleared and imported source bytes are never changed. Duplicate additions at the same location require confirmation. Edit or move an added passage, or remove it with confirmation, in Manage manuscript additions. Added writing is displayed in Reader with optional labels; chapter counts include placed additions. Added text is not yet searchable by the original mention/annotation tools. Existing chapter marks and highlights still operate on imported paragraphs.
- **Export:** the marked/combined DOCX, TXT and printable HTML export includes placed additions by default. Uncheck Writing Desk additions to omit them. Download original returns unchanged imported bytes. Existing source-notes PDF report does not include additions. New Word exports reconstruct readable text and do not preserve every source formatting element. PDF imports do not support precise insertions. No imported manuscript is required to use Copy All, Clear All or Undo.
- **Revision review:** additions are tied to the original source checksum and paragraph location. If the imported source changes, all additions are preserved but require explicit placement review; combined export is blocked rather than silently dropping or misplacing them. Download added writing (TXT) is available separately even if the original reference is absent. Existing chapter/highlight relocation rules are unchanged. Move controls operate at paragraph boundaries, not arbitrary character offsets. Moving a new chapter without its heading requires confirmation.
- **Data safety:** new optional `undoText` and `additions` fields extend the existing version-1 workspace files; no automatic migration. Same-tab verified saving, baseline conflict detection, pending recovery and writer ZIP use the existing paths. Limits remain 2,000,000 UTF-16 units per text and 16 MiB per sidecar; up to 2,000 addition records. Clear/Undo reject oversized combined records before modifying the editor. Imported manuscript bytes are excluded from RAM recovery, so recovering additions does not restore the imported reference. No cross-window concurrency guarantee. Older releases are not certified to edit these records; keep a pre-update library backup for rollback.

**QA:** 309/309 checks passed in the completed runs (65 Node, 37 new refinements, 43 previous manuscript, 46 timeline, 21 profile, 26 tree, 43 maps, 28 recovery). Browser harnesses use disposable simulated storage, and the new clipboard check uses a test clipboard stub. A parallel World Maps run was interrupted at 32 passing checks; the isolated rerun completed 43/43. Physical USB, live Edge clipboard permissions, real Microsoft Word, large libraries, full restore, real mobile and native executable acceptance remain outstanding.

**Deployment:** Full release for archive/rollback. GitHub Update Only requires the complete v4.5.3 deployment; upload all extracted contents, preserve paths, do not delete existing files, and hard-refresh after deployment. Back up the actual library before upgrading. The Manuscript expansion is still subject to Chief QA acceptance. Multi-Window remains a separate future update; glass UI remains tentative.

## v4.5.3 — Manuscript Workspace Expansion (QA candidate)

**December 13, 2026 | Base: v4.5.2 Timeline Workspace Expansion.** The Chief QA approved the Timeline in ordinary use and removed the separate Character Creator expansion from the roadmap. This release changes only the Manuscript workstation plus the small shared lifecycle/recovery hooks needed to safeguard original writing. The existing reader remains the default, and the new Writing Desk is optional.

- **Writing Desk:** open from the Manuscript workspace even without an imported reference. One separate plain-text draft per novel, with word count, in-app focus mode, explicit Save draft/Ctrl+S, TXT and genuine Word exports. Navigation attempts a verified save and blocks departure if it fails. This is not an autosaving rich-text or multiple-draft editor. Save regularly; closing or crashing the browser can lose text only in memory. Draft text is limited to 2,000,000 UTF-16 code units and the workspace JSON files to 16 MiB each. No text generation or cloud upload.
- **Chapter Manager:** click a paragraph in the reader and use + Chapter; enter a title or leave blank for automatic numbering. Recognized existing headings stay in the Contents list. Added markers appear before the selected paragraph and include word counts in the Contents list. Rename, move to a selected paragraph, jump or remove a marker without deleting the manuscript. Chapter counts exclude recognized headings and use whitespace-delimited words.
- **Highlighter:** select text within one paragraph (up to a 100,000-character source paragraph), choose yellow, green, blue, pink or purple, and save. Optional notes, edit colors, remove, jump and filter highlights by color in the manager. Highlights are separate from character mentions and passage notes. Visible highlighting uses Chromium's CSS Custom Highlight API. The manager is capped at 2,000 markings. Native PDF remains read-only with page notes and the existing notes report; precise chapter markers and highlights require DOCX/TXT.
- **Revision preservation:** markers retain source SHA-256, paragraph text, neighboring context and precise offsets. For a new source checksum, only a unique exact paragraph with matching adjacent context is placed automatically; ambiguous or changed passages stay in Needs review and may be explicitly reattached. Removing or replacing a reference does not delete markings or the desk draft. No original manuscript bytes are modified by markup or export.
- **Export marked copy:** select Word (DOCX), TXT, or downloadable printable HTML (open it then Print / Save as PDF). Include added chapter headings, optional page breaks for Word/print, highlights and notes on included content. Unplaced included markings are listed separately, not guessed. TXT uses visible bracketed highlight labels; Word uses run shading and Heading 1 style. Exports reconstruct readable text, not original Word formatting, tables, images, layout, or native Word comments. Original recognized headings remain part of the source text. The older margin-note printable export remains available and unchanged; choose the new marked export to include new markers/highlights. No table of contents export in this candidate.
- **Data and safety:** `writing-desk.json` and `manuscript-markings.json`, both independent version-1 records inside the novel folder. No schema migration; existing files are not rewritten on open. New saves use existing verified putJSON/writeHandle plus a sidecar baseline comparison and same-tab write lock. Dirty text and failed marking writes are included in emergency recovery even if the file handle cannot be acquired. Normal writer ZIP includes the sidecars. Imported reference bytes and map source images remain excluded from volatile recovery. Pending changes remain in memory on a failed write; a failed first creation may leave an empty file and require recovery to a different folder rather than an unsafe overwrite. Multi-window locking and atomic external editing are not implemented; do not edit the same library in multiple tabs. No changes to recovery copy speed/verification. No bulk migration or changes to Character Creator, Timeline or maps functionality.
- **Deployment:** full ZIP for archival and rollback; GitHub Update Only ZIP assumes the complete v4.5.2 release, preserves relative paths and leaves all other files in place. Back up library data independently; test disposable data before using real writing. A rollback to v4.5.2 will not expose the new sidecars; keep v4.5.3 and separate backups of new writing. Older versions are not certified for writing to a library that contains new data.

**QA:** 272/272 checks passed (65 Node, 43 manuscript, 46 timeline, 21 profile, 26 tree, 43 maps, 28 recovery). Isolated Chromium with simulated handles; focused test uses test-only SHA-256 bridge because sandbox blocks normal browser navigation. See QA_REPORT.md/PDF for remaining acceptance.

**Roadmap (current):** v4.5.3 Manuscript Workspace Expansion; v4.7 dedicated Multi-Window Workspace (including Character Tree New Character pop-out, separate save/synchronization QA), version may be reconsidered by Chief QA. Tentative glass UI visual overhaul after multi-window; no styling overhaul in this release. Character Creator expansion off the docket unless a need is identified. Recovery speed optimization remains shelved.

## v4.5.2 — Timeline Workspace Expansion (QA candidate)

**December 10, 2026 | Base: v4.5.1 Emergency Recovery Hotfix.** Build from the complete user-uploaded v4.5.1 package. Keep Standard as the default when opening the dedicated Timeline workspace. Graph and Hourly are optional navigation choices; no Character Creator layout or controls have changed.

- **Graph:** chronological positioning on a year axis or sequential/even event spacing. Dates with a matching explicit calendar year refine positions within the year. Unknown-year events stay in a separate section and are never assigned a guessed date. Select a plotted event to edit the single original event. Existing character filter applies. Scroll or drag blank space to pan; zoom 50–300%, reset, expanded in-app Full screen, Escape exits. Export a standalone SVG of the currently filtered graph, including its unplaced events.
- **Hourly:** a shared timeline is always shown first. Select a calendar date or numbered Story Day, navigate previous/next day or jump to a day containing events, and display a full 00:00–24:00 grid with 15-minute, 30-minute, one-hour or two-hour intervals. Overlapping events use separate columns in the shared track. Optional character timelines are collapsed by default; expand and select one or more characters to show their individual tracks alongside the shared one. Collapse to hide the extra tracks. This never duplicates event records. Standard remains the default even if the user last visited Hourly.
- **Precision:** within the dedicated Timeline event editor, expand Optional day, time & color. Select a calendar date, numbered story day or no exact day. Start and end times are optional. A point event has no inferred duration (a minimum-height card is used for readability). A duration may cross midnight when explicitly marked Ends next day; it must be shorter than 24 hours. Date-only and unscheduled events remain available via the Unscheduled events list, not assigned to an invented time. Calendar dates use Gregorian dates (years 0001–9999); numbered story days (1–999999) support other calendars. Day-type and freeform date text remain separate; no automatic conversion. A calendar date supplies a blank Year field and must match a supplied Year. Existing freeform Date or relative time, notes, manual order and character links are retained. Color is optional. SVG export includes the selected day, visible tracks and unscheduled appendix. Full-screen is an expanded in-app workspace, not a separate window.
- **Data:** one `timeline.json` per novel, existing type and version 1 retained. Optional event-level `timing` object (`dayType`, `date`, `storyDay`, `start`, `end`, `nextDay`, `color`) is written only when precision/color is deliberately supplied, or edited for an event that already has metadata. Loading and switching views do not write files. Preserve event-level unknown fields when loading/editing; ordinary writes continue through verified `putJSON`/`writeHandle`. A same-tab timeline write guard and stale Undo check protect against overlapping saves and stale in-memory timeline actions. Character Creator structured timeline still uses the existing interface; hidden precision inputs are disabled there, and existing timing metadata survives an edit. Legacy year/order sorting, manual reordering and deletion are retained. No bulk migration and no change to the v4.5.1 emergency recovery copy routine or capacity limits. No independent windows or cross-window editing.
- **Rollback warning:** v4.5.1 and earlier timeline readers rebuild event records without the additive `timing` field and may discard it on subsequent writes. Keep a pre-update backup and v4.5.1 package. Do not edit a v4.5.2 library with an older build if you need to retain timing data. Older versions are not a safe write-compatible rollback for newly timed events; use the separate pre-update library copy or retain the v4.5.2 data separately.
- **QA:** 65/65 Node regression checks, 46/46 focused Timeline Chromium checks, 21/21 profile, 26/26 tree, 43/43 maps and 28/28 recovery checks (229 total). Isolated browser harnesses with simulated file handles and synthetic records; legacy suites passed before the final timeline-only styling/quick-list adjustments. Focused suite and Node rerun after final changes. The sandbox blocked browser URL navigation, so no live deployment test is claimed. Actual Edge/USB, real mobile, full backup/restore round trip, 400 MB recovery, multi-window and standalone executable remain unverified. A failed write with a resolved file handle was tested; failure before handle lookup, external conflict during timeline editing and a real disconnected drive are not certified. Keep a healthy backup, test on a disposable library, then inspect the new views on the actual deployed site.

**Roadmap:** v4.5.3 Character Creator Expansion (separate); v4.6 Manuscript Workspace Expansion (Writing Desk, Chapter Manager, chapter counts, highlighter, annotated export); v4.7 Multi-Window Workspace (independent windows, Character Tree New Character pop-out, cross-window synchronization/save integrity/recovery). Recovery performance optimization remains shelved. No other workstation expansions in this release.

## v4.5.1 — Emergency Recovery Hotfix (QA candidate)

**Base:** v4.5. No schema change. Reported by Chief QA on two Windows computers: Edge rejects the Documents folder during emergency recovery. Chromium directory-picker protection cannot be bypassed by the web application.

- Direct, uncompressed folder recovery is the primary workflow. Select an existing `Character Bookshelf Back-up` folder on a working drive or create it once in the picker; the interface provides the exact name and a Copy button. Browser clipboard refusal selects the text instead.
- Every recovery creates a new dated child folder with a random uniqueness suffix. Existing recoveries are not modified or automatically deleted. A known original library or its descendants cannot be selected as the destination. Choose a different physical drive; the web app cannot reliably identify physical volumes or prove ancestry if the original handle is inaccessible.
- Cancelled or refused selections display plain-language guidance and preserve the available RAM snapshot. The browser may not distinguish cancellation from protection-related refusal. The app cannot create a folder inside Documents without permission from the browser.
- Writes to the new folder are independent of original-storage save tracking. Each file is read back and compared byte for byte; the manifest is written last. An unfinished attempt remains separate and cannot be opened using Continue working. A fresh attempt uses a new folder.
- Continue working rechecks available recovery bytes and the manifest before reconnecting, then restores the selected writer and, where supported, novel/profile/tree/timeline/manuscript view. The verified snapshot seeds RAM for the new library instead of discarding its bytes during the switch. Partial recovery is clearly labeled; no claim of complete original-library restoration is made.
- Try original location again invokes existing conflict-aware Refresh View. Other recovery options provides an uncompressed ZIP download and a report. A ZIP is a last resort, must be extracted before opening, and downloading is not proof of a successful disk save. Direct folder recovery requires no ZIP or extraction.
- Existing snapshot budget (384 MiB / 402.65 MB, 20,000 files) and exclusions remain: imported manuscript copies and map source images are not captured; partial recovery may only contain the current writer and other files may be missing. Keep the tab open, maintain independent normal backups, and use originals to re-link excluded references.

**QA:** 65/65 Node regression tests; 28/28 focused recovery Chromium checks; 21 profile, 26 tree, and 43 map Chromium checks passed in this hotfix work. Simulated file handles and synthetic sample data only. Physical USB/Windows Edge picker, clipboard success, full-capacity recovery, actual browser/drive crash, real mobile, full backup/restore, live deployment and offline executable acceptance remain unverified. Retain v4.5 and a separate real backup before testing.

**Roadmap:** v4.5.x profile refinements remain open; v4.6 Manuscript Workspace Expansion (Writing Desk, chapter markers/management, highlighter, annotated export under discussion); v4.7 dedicated Multi-Window Workspace including Character Tree New Character pop-out and separate save/synchronization QA. No implementation of these deferred features in this hotfix.

## v4.5 — Character Profile Expansion (QA candidate)

- Add optional **Year born** and **Year died** to Basic Information for both existing and new profiles, directly below Full name and Age / ages. The fields are text, supporting approximate dates, BCE and fictional calendars. Blank means not specified; no inferred living status, age-at-death calculation, date validation or timeline events. Existing Age / Ages, development prompts, notes and relationships remain independent.
- Character Tree displays the supplied lifespan in place of the Open profile caption (the name remains the profile button). A single supplied year reads Born or Died; neither supplied leaves the original caption. Long captions are shortened visually, with full text in the on-screen tooltip and full profile exports. Tree export includes lifespan when provided. Groups, workspace, positions and relationship routing are unchanged.
- Search labels, reviewed JSON import fields, revision comparison and PDF/DOCX profile export field models include the two new properties (`basic.yearBorn`, `basic.yearDied`). Generic disk serialization, series copy and backup mechanisms remain unchanged. No schema bump or bulk migration. Legacy profiles are unchanged on open; only edits write fields.
- Multi-window functionality remains a separate future release, as do additional profile improvements, terrain refinement and permanent branding.

- 65/65 Node regression checks; 21/21 focused profile, 26/26 existing tree and 43/43 existing map Chromium harness checks. Real-device acceptance pending. Retain v4.4.


## v4.4 — Character Tree Expansion (QA candidate)

- Shared parent drop targets, explicit family branches, collision-aware routing and labels. Collapsible named/color-coded groups, pan/zoom, fit, full-screen workspace, finder and minimap. Optional group metadata; original links intact.
- Map point-draft Undo/Redo, local star favicon. No new map schema or terrain changes.
- 65/65 Node checks; 26/26 tree and 43/43 map isolated Chromium checks. Real-device acceptance pending. Retain v4.3.2 and a separate pre-update library backup.

## v4.3.2 — Shape Drag Placement Hotfix (QA candidate)

- Click-and-drag placement with live preview and dimensions for geometric shapes, generated landmasses/islands and building templates.
- Single-click preset placement remains; Shift constrains equal dimensions, Escape cancels, and Repeat placement retains the last dimensions.
- No schema or geography-generator change; v4.3.1 remains the rollback baseline.
- 54/54 Node checks and 37/37 isolated Chromium checks passed (24 existing plus 13 focused checks); real-device acceptance pending.

## v4.3.1 — Natural Geography & Placement Update (QA candidate)

- Replaced the radial irregular outline generator with locally computed elevation contours, uneven headlands, bays, variable coastline detail and unequal island clusters. No external assets or AI service.
- New Map tools return to pan after each successful object placement; optional Repeat placement is unchecked by default and resets on exit. Measurement remains available while measuring.
- Existing saved outlines remain unchanged. No additional schema migration. Existing town templates and road behavior retained apart from placement.
- 54/54 Node checks and 24/24 isolated Chromium harness checks passed; 120 single outlines and 12 clusters reviewed. Real-device acceptance remains pending.

## v4.3 — World Maps Expansion (QA candidate)

- Offline-capable procedural landmass and island geometry, varied shapes with preview/roughness/count controls, and geometric placement inside the editor.
- Custom point-to-point and freehand closed boundaries for land, water and buildings; optional smoothing and draggable boundary points.
- Editable road routes, six transportation styles, visual intersections, optional endpoint snapping and lane markings.
- 24 top-down architectural/infrastructure templates, independent width/height, editable names/notes/colors, contextual editing and layer ordering.
- Map scale calibration and temporary route measurement; all map creation logic is bundled locally.
- Existing map schema 1 and index remain readable; expanded maps use schema 2 and older releases refuse them. No automatic data migration.
- 51/51 Node tests and 17/17 in-memory Chromium harness checks passed, including a render-only 1,080-object fixture; physical device/live deployment acceptance remains outstanding.

## v4.2.8 — Map Import Cancel Hotfix (QA candidate)

- Cancel in Import Saved Map closes the dialog without validating hidden required fields.
- No changes to map copying, source files, storage, other dialogs, or mobile UI.

## v4.2.7 — Import Saved Editable Maps Hotfix (QA candidate)
- Adds an explicit **Map files → Import Saved Map** workflow to bring editable maps from a different writer/library folder into the active writer's selected novel or series.
- Accepts a source folder containing `world-maps/maps/` plus its image directory, or one map JSON file. Image-backed folder imports copy images only after SHA-256 source fingerprint validation; JSON-only imports remain Unlinked until re-linked.
- Always generates independent map/annotation IDs, previews source/destination, refuses ID overwrite, preserves original source files and never merges/synchronizes existing maps.
- Failed writes leave the map index unchanged and attempt safe cleanup of unregistered staged files; recovery/backup formats unchanged.
- 35/35 Node regression tests and simulated Chromium browser workflows passed; not yet validated on physical USB or live GitHub Pages.

## v4.2.6 — Writer Folder Discovery Hotfix (QA candidate)
- Detects unregistered writer folders copied directly into the active library by validating legacy book/series metadata.
- Writer selection gains a Scan button, external folder picker, Chromium folder drop area, and reviewed registration preview.
- In-place registration updates only the library manifest. External folder import copies to a new directory with per-file verification; existing writer data is not overwritten or merged.
- Refuses duplicate writer names/IDs, checks the manifest for external changes, and avoids accidental collisions with folders that exist on disk but are not registered.
- 30/30 Node tests and Chromium simulated-folder import scenarios, including actual Claire 30-book/312-file data, passed. No real USB/OS folder-drop/live deployment testing yet.


## v4.2.5 — Classic Cover Titles & Compact Labels (QA candidate)
- Restored on-cover titles for generated book covers in standard and compact layouts.
- Supplementary readable title boxes appear **only** when adaptive cover width is under 150px; standard covers have no separate box.
- Uploaded cover artwork stays unmodified; the existing full-title hover/focus/long-press preview remains for every book.
- Spine View continues using vertical, live text, including books with uploaded artwork. Book deletion and series badges stay on the cover rather than the compact label.
- No map-code, storage, recovery, writer/novel JSON schema, series behavior or imported manuscript changes.
- 25/25 Node tests and 5 focused Chromium bookshelf cases passed; real-device/live-site acceptance remains outstanding.


## v4.2.4 — Bookshelf Readability & Contextual Stamp Controls (QA candidate)
- Cover view gains consistent-height readable title ribbons above cover art. Titles truncate after two lines without changing the original cover file; complete title tooltip on hover, keyboard focus or touch long-press.
- Spine view always uses vertically typeset live text even for books with uploaded cover art. Book-cover content is preserved in the underlying DOM for mode switching and only shown in Cover View.
- Slightly less aggressive cover density protects legibility while preserving adaptive sizing, user-selected spine mode, and existing series grouping behavior.
- World Maps shows a compact resize/rotate popover only for a selected stamp; the overlay is absolutely positioned relative to the map workspace to avoid changing canvas dimensions or camera view. It hides on deselection or non-stamp selection.
- `bookshelf-v424.css` isolates the bookshelf presentation change. No local-library schema or map JSON change, migration, deletion, or automatic sync.
- 23/23 Node tests, browser rendering at 1366px (6 & 30 books) and 740px (30 books), and synthetic map-edit workflow passed. Live USB, GitHub Pages, Android, print/export and comprehensive backup/recovery still require actual hardware QA.

## v4.2.3 — Map Interaction & Adaptive Bookshelf (previous release)
- Default drag-to-pan navigation, double-click selection and saved text editing, Ctrl+C/V/D on annotations, fixed-center reciprocal resizing and permanently visible Fit to Screen.
- Adaptive bookshelf density and per-writer opt-in Spine View; recovery badge units converted to decimal MB for clarity.
- Previous candidate retained independently for rollback.

## v4.2.2 — World Maps Startup Hotfix (QA candidate)
- Fixed a missing closing parenthesis in `world-maps.js` pencil drawing logic; v4.2.1's entire map module failed to parse and therefore never connected to the writer's existing map files.
- Added a visible startup/connection failure state and removed the inappropriate standalone-folder prompt from failed embedded sessions.
- Improved exclusive menu handling, cache-busting, updated docs and realistic ES-module syntax testing.
- No schema migration and no deletion or replacement of map data; compatibility with v4.2.0/v4.2.1 map JSON retained.
- Browser smoke verified using disposable simulated storage; real GitHub/USB/device acceptance still required.

## v4.2.1 — World Maps full-page workspace, interaction repairs and hybrid stamps (candidate)

- Replaced the World Maps modal with a full-viewport in-app page while retaining the same writer folder bridge and independent map schema.
- Reorganized editor chrome: compact tools, contextual stamp chooser, collapsible map list, Views menu for Fit/zoom/editor grid, Back navigation.
- Fixed initial Fit using the visible stage container rather than the hidden SVG (preventing a zero-size viewBox).
- Reworked pointer gesture handling: move only the active object's SVG attributes during dragging; update the viewport directly when panning; preserve pointer capture without replacing the whole SVG tree mid-gesture.
- Eraser now removes the clicked annotation at pointer-down, with a small hit tolerance for thin pencil strokes; stamps include transparent selection hit regions that are removed from exports.
- Pencil uses a distinct pencil cursor; grabbing cursor appears only during Pan dragging.
- Stamps use restrained monochrome hybrid-cartography linework and retain one-object cluster storage.
- Editor grid never renders into any export format (PNG, SVG, Print/Save as PDF); it is visible only in the editor.
- Characters page nav/action buttons are smaller with single-line labels and better novel-title flex sizing.
- Maintains additive `world-maps/` storage, verified-save and image-excluded RAM recovery architecture; **no schema migration**.
- Confirmed 9/9 pure map-data Node tests; full browser pointer tests were blocked by Chromium environment URL policy and remain for real-device QA. No deployment performed.

## v4.2.0 — World Maps (Release B)
- Adds novel and series World Maps launchers, locally stored maps/overlays and limited recovery/backup integration.
- Blank canvas, optional grid and shapes; imported licensed image and independent annotations.
- Text, pencil, stamps/clusters, object editing, undo/redo.
- Independent series/novel copies; combined versions with all/select, preview, duplicate protection and revision.
- PNG/SVG/Print-to-PDF; Unlinked source re-link or blank/reset choices.

## v4.1.4 — Interface Refinement (Release A)
- Slim header; redundant top Storage Status hidden, footer status retained.
- Import Character upload/drop popover; reviewed imports preserved.

## Previous releases (retained source)

# Release History

## v4.1.3 — Dedicated Mobile Update

- Mobile-only compact action menu; save and recovery status remain visible.
- Fixed cramped book/novel headings and inconsistent action layouts on narrow screens.
- Tightened vertical gap above book covers; horizontally scrollable recent characters and shelf rows on phones.
- Touch-friendly navigation on character, tree, series, timeline, manuscript, notes, and character gallery views.
- Fix for 768px novel heading overflow; desktop reference at 1024px and 1366px pixel-identical in sampled regions.
- Tutorial expanded with mobile instructions and actual test-build screenshots.
- **No storage or file-schema changes.** Dedicated release for easy code-only rollback to v4.1.2.

---

# Character Bookshelf — Release History

## v4.1.2 — Character Development & Manuscript Notes

- General Lie/Truth/Want/Need prompts for newly created profiles; older profiles retain historical questions, with a freeform arc type for all.
- Drag-and-drop imports for manuscripts and character JSON, retaining existing confirmations and duplicate reviews.
- Current RAM recovery size in the save-status toolbar.
- Passage and chapter/page manuscript notes stored separately, conservative reattachment after revisions, and TXT/DOCX printable margin-note export (PDF imports have notes-only export limitation).
- Novel-wide notes, searchable across the writer library, and optional character tags with gallery filters.
- Inline book-title editing and desktop action-button alignment polish.
- Illustrated tutorial updated for this release; mobile redesign remains separate.


## v4.1.1 — Unified Bookshelf Series Links

- Removed dedicated bookshelf rows and headings for series.
- Linked books now remain among standalone novels on the ordinary bookshelf, grouped beside each other in series order.
- A subtle clickable ◇ series label on each linked cover opens its specific Series page.
- Updated the tutorial and actual bookshelf screenshot for the unified layout.

## v4.1 — Linked Novel Series, Manuscript Navigation & Reliability

- Link novels within a named series, display them together on the bookshelf, and reorder them without moving the original folders.
- Series page that merges per-book structured timeline events chronologically, with an explicit source-book label and a separate undated/relative-events section.
- Copy characters and portraits between linked books as independent profiles. Relationships are deferred until both copied endpoints are available, then remapped to the destination IDs. Intentionally removed links remain removed.
- TXT/DOCX manuscript character sidebar, confirmed aliases/nicknames, whole-word mention counts, chapter context, jump-to-occurrence highlights, and next/previous controls. The native PDF reader does not support precise mention indexing in this version.
- Exclude imported manuscript reference bytes from volatile RAM recovery, prioritize essential JSON, and retain imported manuscripts inside regular writer ZIP backups.
- Temporary writer-wide search index with save invalidation and staleness refresh.
- Illustrated, optional tutorial with nine navigable topics, real v4.1 screenshots, pop-out window and a permanent footer Tutorial link.
- Preserve the v4.0.2 fixed navigation and relationship colors, and existing USB library/character file formats.



This is an archival summary of the release notes built into Character Bookshelf v4.0. Entries are based on the retained development releases, not the unfinished OneDrive-era prototype. Precise historical release dates are omitted where unverified.

## v4.0.1 — Pinned Navigation Hotfix

- Fixed top toolbar positioning during page scrolling at desktop and mobile widths
- Reserved space automatically for the toolbar to avoid covering content
- Refreshed asset URLs to avoid stale stylesheet and script caches

## v4.0 — Visual & Manuscript Reading

- Sticky navigation and clearer active-page indicators
- Subtle, distinct relationship colors and a collapsible legend
- Read-only DOCX, PDF and TXT reader with novel and bookshelf entry points
- Version footer with complete release history
- Responsive navigation and layout refinements

## v3.9 — Storage Reliability & Recovery

- Writer deletion safeguards and simplified writer creation
- Verified writes and file conflict detection
- RAM snapshots, recovery to another folder, and recovery reports
- Storage status and backup reminders

## v3.8 — Character History & Library Tools

- Created/updated dates and sorting
- Whole-word writer-wide search with highlighted destinations
- Compare revisions and export or restore writer backups
- Recently worked on and clickable Bookshelf logo

## v3.7 — Character Import Review

- Compare proposed updates next to editable existing profiles
- Review imported new characters before saving
- Duplicate detection and safe cancellations

## v3.6 — Timeline & Library Enhancements

- Novel and character-linked timeline events
- Writer-wide library search and uploaded book covers
- Character revision history and relationship tree PNG/PDF export

## v3.5 — Refresh & Navigation

- In-app Refresh View
- Per-page Undo and preserved navigation after browser reload

## v3.4 — Relationship Tree Improvements

- Clearer tree connections and extended relationship types
- Multiple target connections and drag-to-link
- One-step Undo

## v3.3 — Character Tree

- Editable relationship map with automatic layout
- Persistent character card positions and relationship types

## v3.2 — Deletion Safeguards

- Delete characters and novels with confirmation warnings

## v3.1 — Character Bookshelf Naming

- Application renamed Character Bookshelf
- New Character Bookshelf folder name; compatibility with existing Character Archive folders

## v3.0 — USB Bookshelf & Exports

- Refined USB library folder organization
- PDF and DOCX character and whole-novel exports

## v2.0 — Writer Bookshelves

- Writer-specific bookshelves
- All Characters galleries and improved navigation

## v1.0 — Original USB Release

- First functional USB-based character library, writer profiles, autosave, portraits, and individual JSON character files
- Initial cloud storage integration proved unsuccessful, prompting a transition to USB-based local storage.


