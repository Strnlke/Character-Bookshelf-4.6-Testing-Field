# Character Bookshelf Project Knowledge — 4.6 Full Test 2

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

# Character Bookshelf Project Knowledge — 4.6 Full Test 1

**Current experimental QA build. Stable production rollback: v4.5.10.**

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

# Character Bookshelf Project Knowledge — v4.5.10

**Current QA candidate:** v4.5.10 — Timeline Full-Screen & Export Defaults. Base: v4.5.9. Live deployment unverified.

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

## Character Profile Expansion

- Add optional **Year born** and **Year died** to Basic Information for both existing and new profiles, directly below Full name and Age / ages. The fields are text, supporting approximate dates, BCE and fictional calendars. Blank means not specified; no inferred living status, age-at-death calculation, date validation or timeline events. Existing Age / Ages, development prompts, notes and relationships remain independent.
- Character Tree displays the supplied lifespan in place of the Open profile caption (the name remains the profile button). A single supplied year reads Born or Died; neither supplied leaves the original caption. Long captions are shortened visually, with full text in the on-screen tooltip and full profile exports. Tree export includes lifespan when provided. Groups, workspace, positions and relationship routing are unchanged.
- Search labels, reviewed JSON import fields, revision comparison and PDF/DOCX profile export field models include the two new properties (`basic.yearBorn`, `basic.yearDied`). Generic disk serialization, series copy and backup mechanisms remain unchanged. No schema bump or bulk migration. Legacy profiles are unchanged on open; only edits write fields.
- Multi-window functionality remains a separate future release, as do additional profile improvements, terrain refinement and permanent branding.

**QA:** 65/65 Node regression tests; 21/21 profile, 26/26 tree and 43/43 map isolated Chromium checks. No live deployment, physical USB, real mobile, full backup/restore or standalone executable test. Keep v4.4 release ZIP and a separate backup. No schema migration.

## Character Tree Expansion (v4.4 baseline)

- Existing relationship records remain the source of truth. Drag a child by its handle onto the blue dot between spouses/partners and confirm to create only missing parent links. Existing links and notes remain intact; conflicting relationship types are not silently overwritten. Marriage never automatically implies parentage. Confirmed shared children render on a common branch; single-parent and other relationships remain individual.
- Choose **+ Group**, select at least two characters and supply a custom group name, or leave it blank to suggest the selected spouse pair's names (otherwise a generic name). A surname is not required. Select a color. A character belongs to at most one visual group; nested groups are deferred. Click the group title to collapse or expand; use **Manage groups** to edit or dissolve without deleting profiles. Move a group with its handle. Collapse and group membership are saved in the existing tree metadata. External relationships remain associated with their actual members, and their names appear in collapsed-group labels where space permits. The full Edit connections list remains available.
- Drag blank space to pan. Use +/-, Ctrl+wheel, Fit all, Find character, the minimap, or Full screen. Full screen is an in-app expanded workspace; Escape exits. The canvas grows with positions and supports negative coordinates through an origin offset. Zoom ranges from 8% to 200%. Find expands a collapsed group containing the selected character. Fit all fits the visible layout within the available zoom range. Existing saved positions are retained; Automatic layout remains an explicit action.
- Relationship labels seek unoccupied positions and difficult links attempt alternate routing around cards and previously drawn lines. Label placement may omit a label if no collision-free position is found; the full connection editor remains available. Obstacle-routing search is bounded (250 visible nodes / 750 edges); larger diagrams use simpler paths. No guarantee of zero crossings for every arrangement.
- Tree PNG/PDF exports show every character even when a group is collapsed. Group containers are presentation-only and not included in these exports. Relationship legend remains available. Favicon is the existing four-pointed star in a locally bundled SVG, not a new logo.

## World Maps point-draft Undo

While drawing point-to-point roads, custom boundaries or measurement routes, Undo removes the latest draft point and Redo restores it. A new point clears draft Redo. Undo on an empty draft cannot erase a saved map object; leave the tool to undo completed objects. Escape cancels the draft. Finished geometry still uses the original object-level Undo/Redo history. The v4.3.2 drag placement and v4.3.1 coastline generator are unchanged.

## Compatibility and acceptance

No automatic data migration, character-profile schema change or new map schema. The tree metadata gains optional `groups` and can save negative positions. Old releases do not understand groups or the expanded coordinate space; use a separate pre-v4.4 library backup with v4.3.2 for rollback. Never replace your only copy of new work. Existing map schema-2 files remain incompatible with v4.2.8 and earlier. Back up first, deploy the whole ZIP, hard-refresh, and confirm the v4.4 footer. Real USB, live deployment, integrated host workflows, full writer backup/restore, PDF print, mobile and standalone executable remain unverified. This is the web release, not an offline executable package.

## Verification

65/65 Node checks, 26/26 tree and 43/43 map isolated Chromium checks. Read QA_REPORT.pdf and source before future changes.

## Historical baseline (v4.3.2)

# Character Bookshelf Project Knowledge — v4.3.2

**Current QA candidate:** v4.3.2 — Shape Drag Placement Hotfix, November 29, 2026. Base: v4.3.1; actual live deployment and standalone executable not verified.

## Current changes

- Map tools support single-click preset dimensions and corner-to-corner drag placement for geometric shapes, generated landmasses and island clusters, and building templates. Live SVG overlay and dimensions update during the gesture. Shift makes width and height equal; dimensions round to whole map units within existing limits. A four-screen-pixel threshold separates clicks from drags.
- Pointer release commits exactly one object through the existing verified-save/Undo workflow; Escape or pointer cancellation discards the temporary geometry and restores input dimensions. Repeat placement retains the last dimensions; default returns to pan.
- No schema changes, no new terrain algorithm or town-tool design changes. Chief QA considers v4.3.1 geography improved but not fully satisfactory; future visual refinement deferred. Rollback baseline v4.3.1.
- 54/54 Node checks and 37/37 isolated Chromium checks passed (24 existing plus 13 new checks). See QA_REPORT.md/PDF for actual current test coverage and remaining acceptance requirements.

## Historical baseline (v4.3.1)

# Character Bookshelf Project Knowledge — v4.3.1

**Current QA candidate:** v4.3.1 — Natural Geography & Placement, November 29, 2026. Base: complete v4.3. Actual live deployment and standalone executable not verified.

## Current changes

- Replaced radial harmonic outlines with deterministic two-dimensional synthetic elevation contours (`world-maps-geometry-v43.mjs`). Uneven terrain masses, cuts for bays, multiple scales of noise, and spatially varying roughness create coastlines. Marching-squares-style contour extraction keeps the largest closed boundary; irregular clusters pack unequal islands with water gaps. Bounded retries and a rare asymmetric fallback avoid unbounded generation. Geometry is original, not copied from real-world outlines. Realism is a visual design target, not a physical geological simulation.
- Existing saved landmass coordinates remain unchanged. New objects retain the existing schema 2 representation; no further data migration. v4.3 is the intended rollback baseline; back up first. v4.2.8 and earlier still cannot open schema-2 maps.
- Successful creation through Map tools now returns to pan/navigation, including generated shapes, buildings, roads and custom boundaries. Optional Repeat placement starts unchecked, keeps creation active and resets when leaving tools. Scale/measurement workflows and legacy pencil, stamp and text tools retain their existing behavior. Road styles, building assets and other town tools otherwise unchanged pending Chief QA feedback.
- QA: 54/54 Node tests, 24/24 in-memory Chromium checks, 120 generated single outlines at five roughness levels and 12 clusters visually reviewed. Simulated folder handles, no physical USB, live integrated host, mobile, standalone executable or official beta acceptance. See release QA report. Chief QA still needs to approve aesthetics and town tools.

## Historical baseline (v4.3)

The following prior reference is historical wherever it conflicts with the current v4.3.1 decisions above.

# Character Bookshelf Project Knowledge — v4.3

**Current QA candidate:** v4.3 — World Maps Expansion, November 29, 2026. Built from the complete v4.2.8 package. Latest source/QA are authoritative; deployment and standalone executable status are not verified.

## Current release decisions and boundaries

- World Maps uses the existing SVG canvas/export pipeline. `world-maps-geometry-v43.mjs` contains dependency-free seeded generation, normalized custom polygons, road paths, smoothing/snapping, distance math, building templates and expanded validation. `world-maps.js` adds UI state, rendering and point editing; `world-maps-core.mjs` handles both map schemas while retaining schema 1 for the index. Existing stamps and pencil remain.
- New procedural landmasses are generated with varied lobes/phases, saved as coordinates; original schema-1 fixed paths are untouched. Preview roughness/count/size/color settings, both custom creation modes and boundary edits are supported.
- Six road styles and 24 building/infrastructure templates. Roads are independently editable, drawn in passes on a shared transportation layer; no persistent routing network. For >64 roads or >12,000 road points the marking-mask detail is skipped for performance. Bridges are manually placed.
- Selected expanded objects expose contextual properties, point edits, duplication and rotation. A map calibration is optional, and measured routes are temporary. Flat uniform scale assumption.
- Schema-2 promotion is per map, only when expanded capabilities are used. v4.2.8 refuses schema 2; rollback requires the pre-update library copy while retaining new map files separately. No automatic migration or writer/novel/index change. 2,048 points per ring/road, 200,000 expanded points per map; original object/import limits still apply.
- QA: 51/51 Node tests (36 baseline, 15 new); 17/17 isolated Chromium harness checks, simulated folder handles and substitute digest if WebCrypto unavailable; includes 1,080-object render-only fixture. Original v4.2.8 validator rejects schema 2. No real USB, production GitHub Pages, mobile, complete integrated host or standalone offline executable acceptance. See QA report for scope and limitations.
- Chief QA must approve real-device acceptance and any further design work. The README and QA report describe the exact present release.

## Historical references

The following retained v4.2.8 addendum and v4.2.7 cumulative reference are historical, not current where they conflict with the v4.3 summary above.

# Character Bookshelf Project Knowledge — v4.2.8

**Current QA candidate:** v4.2.8, November 27, 2026. This is a focused bug-fix release based on v4.2.7.

## Fix

- The Cancel button in the Import Saved Map modal was unable to close the form with unsatisfied required inputs, particularly while the source selection fields were hidden.
- `world-maps.html`: `#import-map-cancel` is now `type=button`, rather than a submit control, and the corresponding handler explicitly closes the dialog.
- `world-maps.js`: closes through the native dialog API, independent of validation. No map import operation is cancelled mid-write.
- Host/app cache version updated to 4.2.8; release notes and tutorial updated.

## Retained baseline

All v4.2.7 World Maps import, v4.2.6 writer-folder discovery, v4.2.5 covers, v4.2.4 stamp controls, and earlier storage/recovery behavior are otherwise unchanged. No library schema migration.

## Pending items

Mobile sidebar visibility, pinch zoom and responsive layout, profile reconciliation, independent archive converter, public PWA update preferences and separate maintenance tracks remain planned, not implemented by this hotfix.

---
# Character Bookshelf Project Knowledge — v4.2.7

**Current release candidate:** v4.2.7 (November 27, 2026), map import hotfix built on v4.2.6. v4.2.6 remains rollback. This is not the broader mobile or cross-location writer reconciliation work.

## v4.2.7 new behavior

- Added menu options **Map files → Import Saved Map…** and **Maps → Import Saved Map…** in World Maps.
- Source picker is read-only and discovers schema 1 saved map JSON files inside the chosen writer's `world-maps/maps` folder; also handles the `world-maps` folder or a library root with an immediate writer folder. Standalone map JSON picker supports annotation-only import.
- Review lists source map title, annotation count, canvas size and image availability. Destination scope and owner are chosen from the currently opened novel/series context; imported maps do not retain stale novel/series IDs from the source writer.
- `world-maps-import-v427.mjs` implements source discovery, input validation, independent copy prep and SHA-256 verification. The existing world-maps-core.mjs schema 1 and original map save/read conventions remain unchanged.
- A new copy gets independent map and object IDs, not an overwrite or merge. Original source map/image JSON and content are never modified.
- Original source image is read and fingerprint-validated before copying into the new destination image filename; its human filename is retained in metadata. Missing image produces an Unlinked map and preserved editable annotations, supporting existing relink workflow.
- On destination write errors, the app checks the index and attempts safe rollback of files newly created during import. If the on-disk index is uncertain or contains that map ID, it leaves files for inspection rather than deleting a potentially valid map.
- No feature changes to ordinary book covers, writer discovery, general mobile UI, world map gesture behavior, writer backup/restore, or volatile RAM recovery.
- Testing: 35/35 Node tests; simulated Chromium import with verified image, bad image fingerprint, JSON-only Unlinked import, interrupted-write cleanup, and integrated destination novel mapping. No real USB or GitHub Pages acceptance yet.

---

## Retained v4.2.6 baseline

# Character Bookshelf Project Knowledge — v4.2.6

**Current release candidate:** v4.2.6 (November 27, 2026), writer-folder discovery hotfix, based on the complete original v4.2.5 ZIP. v4.2.5 remains the immediate rollback. This is a focused addition, not the previously discussed mobile or multi-location reconciliation updates.

## v4.2.6 new behavior

- Existing library manifest (`character-archive-manifest.json`) remains the source of registered writer names, IDs and folder paths, with its v1 schema unchanged.
- Writer folder detection scans unregistered direct children of the library root and recognizes valid existing `novel.json` entries, `character-bookshelf-series.json`, or optional `character-bookshelf-writer.json` marker. Claire's original demo folder needs no new marker.
- Detecting an unregistered folder prompts review and allows the app to register it by adding one entry to the manifest; existing folder files are never rewritten as part of this process.
- External folder picker and OS folder drop (when File System Access supports it) copy all contents to a new noncolliding folder, verify every written file, and register only after success. The source is not deleted or modified. Failed copy cleanup is attempted carefully, without deleting any folder referenced by a manifest.
- Collisions: same writer name or persistent identity ID are blocked, with no automatic merging. Existing new-writer creation now also checks real on-disk folder collisions before choosing a destination.
- Explicit non-goals: reconciling changes across writer locations, modifying map features, mobile UI repair, changing existing book covers or writer/novel JSON schemas.
- QA: 30/30 Node tests, browser simulated File System Access with full Claire writer, duplicate refusal and interrupted-copy cleanup. Live GitHub Pages, physical USB, actual OS drag-and-drop and Android still require verification.

---

## Retained v4.2.5 baseline

# Character Bookshelf Project Knowledge — v4.2.5

**Latest prepared complete release:** v4.2.5 (November 24, 2026). v4.2.4 is the immediate code rollback release. This Project Knowledge Guide is a supporting reference; source ZIP, README, release history and QA report are authoritative.

## v4.2.5 UI-only hotfix and accepted decisions
- **Standard-size book covers:** Original title remains printed on the book face when there is no uploaded cover; no separate title label appears.
- **Adaptive compact covers:** If computed cover width is <150px, add a small readable two-line label above, but do **not** hide the title printed on the book face. Above that threshold, hide the label entirely.
- **Uploaded book covers:** Retain and present uploaded artwork without alteration. In compact cover layout, its outer readable label may appear; in spine mode, show the actual title vertically instead of the uploaded artwork's embedded lettering.
- **Full titles:** Preserve hover with delay, keyboard-focus and touch long-press tooltip for every book; preserve separate series and delete actions over the cover face in compact view.
- **Implementation:** `renderBookshelfCards()` sets the `data-shelf-compact` presentation flag based on its adaptive width. `bookshelf-v424.css` now scopes the small ribbon to compact cover mode and restores `.bookTitle` in covers. No writer data changes, map schema migration, recovery change or new persistent settings.
- **Verification:** 25/25 Node tests passed; simulated Chromium tested six-book standard and 30-book compact views, uploaded artwork, spine/title previews at 1366px, 740px and 390px, and series/delete positioning. The live GitHub site, physical USB/File System Access, mobile touch and full map regressions remain unverified.

---

## Retained historical v4.2.4 baseline

# Character Bookshelf Project Knowledge — v4.2.4

**Latest prepared complete release:** v4.2.4 (November 24, 2026). v4.2.3 remains the known-good source rollback candidate, provided schema compatibility is maintained. This document is a project baseline, not a substitute for the actual source or real-device testing.

## v4.2.4 changes
- Novel bookshelf Cover View adds a fixed-height readable title ribbon above each book while keeping original cover artwork unmodified; very long titles clamp to two lines and can be revealed in full through hover/focus/touch long-press.
- Spine View retains vertical DOM text even when the novel has imported cover artwork. `showBookCover()` preserves text elements for `.bookFront` only; other image containers, such as Series thumbnails, retain their previous behavior.
- Adaptive cover widths have a practical 112px floor for desktop row calculations; series grouping and the opt-in per-writer view preference remain unchanged.
- World Maps provides floating stamp-only resize/rotate controls, with a scale readout, without resizing the stage or changing camera view. The popover is outside the potentially scrolling toolbar and hides whenever the current selection is not a stamp.
- New isolated styling file `bookshelf-v424.css`; changes in `app.js`, `index.html`, `world-maps.html`, `world-maps.css`, `world-maps.js`, `maps-host-v420.js`, and release/tut/QA docs. No new library-file format or migrations. Map images remain separate from annotations and excluded from volatile RAM snapshots while staying in regular full backups.
- QA: 23/23 Node tests, 3 simulated Chromium bookshelf scenarios (6 & 30 novels at 1366px, 30 novels at 740px), 1 simulated Chromium map scenario for contextual stamp controls, copy/paste, pan, text editing, save; no page errors in those scenarios. Live GitHub Pages, physical USB, Android, real library, large exports and full backup/recovery acceptance remain unverified.

## Prior baseline retained below (historical)

---

# Character Bookshelf Project Knowledge — v4.2.3 revision

Current prepared (not confirmed deployed) code release: **v4.2.3** (complete replacement ZIP, includes v4.2.0 and v4.1.4 changes). This update supplements the full previous v4.1.3 baseline reproduced below.

## v4.2.3 additive design and implementation record — November 24, 2026
- Map editor interaction uses default navigation by dragging empty canvas, wheel zoom and always-visible Fit to Screen. Double-click selects saved objects and immediately edits a saved text label; selected objects remain active until click-away/Escape. A no-op pointer click must *not* rebuild the SVG before the second click or native double-click is lost.
- `world-maps-interactions-v423.mjs` contains pure helpers for fixed-center reciprocal sizing and independent object duplication. Ctrl+C, Ctrl+V, Ctrl+D and equivalent Object-menu actions operate within the map editor and support Undo/Redo. No changes to map schema 1.
- `bookshelf-v423.css` and related changes in `app.js`/`series-v41.js` add responsive cover widths, more compact shelves and optional writer-specific spine mode. Preference is stored in browser localStorage (session fallback) and **not** added to writer JSON or cross-device sync.
- Recovery badge now displays **decimal MB** consistently; convert bytes by 1,000,000. Internal recovery remains capped at 384 MiB, equivalent to 402.65 MB. This affects display only, not recovery content or permanent backup.
- No migration of novels, writers, characters, series, maps or legacy manifests. Imported map images remain excluded from volatile RAM recovery and present in normal backups subject to scan limits.
- Testing: 20/20 Node tests pass plus simulated in-memory Chromium workflows for map interactions and dense bookshelf DOM. This is **not** proof of USB permissions, the real user's library, production GitHub Pages, Android, large-print fidelity, all failure modes or full test-suite regression.

## Core new architecture
- `world-maps.html`, `world-maps.css`, `world-maps.js`, `world-maps-core.mjs`: dedicated full-page editor and pure model.
- `maps-host-v420.js` and `maps-host-v420.css`: novel/series launchers, full-page host and same-origin writer-folder handle bridge; map JSON registered with Bookshelf RAM recovery.
- `ui-v414.js` and `ui-v414.css`: isolated A release interface tweaks.
- New map data is stored under existing writer directory `world-maps/` in separate `maps/`, `images/`, and `revisions/`; underlying novel/series JSON unchanged.
- Imported images are excluded from volatile RAM snapshots; editable JSON/index included, subject to caps. Unlinked recovery retains filename and image hash. Full ZIP backup includes both, subject to 512 MiB cap.
- Independent copied map identities and shared family identity for compatible merge; no automatic links or synchronization. A map based on unrelated geography is not automatically stitchable.
- Large map limits: 100–12000 coordinate dimensions, source ≤64 MiB, PNG export ≤8192 px & ≤35 megapixels. PDF export is browser Print/Save as PDF.
- Map annotations/stamps separately stored; forest-large = one map object.
- v4.2.2 tested by Node unit tests and static/source checks only. Browser navigation was blocked by managed Chromium policy in this development environment; previous v4.2.0 fixture results do NOT verify the revised pointer behavior. Actual USB, rendering, Print/PDF, physical Android, and live production not certified. See the new QA report.
- Rollback: B may introduce new additive map data files; A and original v4.1.3 ignore them without deleting them. Keep complete source ZIPs.

## v4.2.2 design and interaction update
- World Maps is a full-viewport in-app page, **not a dialog**. The in-memory writer folder handle is shared by the parent window to the same-origin editor frame. Back returns to its originating novel or series.
- Sidebar map list can collapse. Compact single-line drawing toolbar places infrequent actions in menus and prioritizes canvas height on smaller laptop displays.
- Initial Fit measures `#stage-wrap` instead of the hidden stage, so the initial viewBox is nonzero. During pointer gestures, changes update one object or the viewBox instead of reconstructing the entire SVG every movement.
- Eraser hits the annotation under pointer-down and uses a tolerance for strokes. Stamps contain invisible click targets for thin illustrated lines; those click targets are removed during exports.
- Hybrid stamps are mostly monochrome, subtle map-like strokes. Forest clusters remain **single JSON objects**. Tool-specific cursor CSS distinguishes pencil from pan.
- `makeCanvas({editorGrid:true})` draws the guide only for the editor; exports pass `editorGrid:false` for PNG, SVG and browser Print/PDF.
- Characters page navigation/action buttons have compact padding and nowrap labels on suitable widths; novel title gets breathing space, without changing bookshelf layout.
- Storage schema **unchanged (SCHEMA 1)**; map JSON, local imagery, recovery exclusion, independent series copies and merge behavior remain as documented for v4.2.0.
- **Testing qualification:** 9/9 pure Node model tests and source/static checks pass, but pointer-drag, erase, print, mobile and USB behaviors were not runnable through managed Chromium due URL blocking. Real-device acceptance required before calling these user-reported defects fixed in production.

## Data and interaction cautions
- No silent cross-book copying or automatic merging. Map family/dimensions/base-image hashes must align before merge.
- Keep original map source licensing notices. If a writer deletes a novel/series, its maps remain in the writer-level directory, potentially orphaned; no UI reassign tool yet.
- The source ZIP and latest code are authoritative if this summary disagrees.

---

## Historical v4.1.3 baseline (retained verbatim for context)

# CHARACTER BOOKSHELF
## Project Knowledge Guide & Development Baseline

**Current documented release:** v4.1.3 — Dedicated Mobile Update  
**Baseline date:** November 21, 2026  
**Project lead / Chief QA:** Aaron  
**Development collaborator:** ChatGPT (“Developer Claire”)  
**Application:** Character Bookshelf (originally Character Archive)  
**Deployment:** https://strnlke.github.io/character-archive/  
**Primary source:** v4.1.3 release package (`index.html`, `app.js`, `styles.css`, versioned feature scripts, `README.md`, `RELEASE_HISTORY.md`, `QA_REPORT.md`, tutorial).  
**Purpose of this document:** A durable, transferable resource for future project conversations, design reviews, troubleshooting, updates and releases. It is **not** a substitute for the current source code or a real-device acceptance test.

---

# PART I — READ THIS FIRST

## 1. The 60-second project brief

Character Bookshelf is a privacy-conscious, browser-based writing reference and organization application. A writer selects a local folder or USB-accessible location, chooses a writer profile, and works with separate novels, character profiles, relationship maps, timelines, imported manuscript *copies*, novel notes, and annotations. From v4.5.3, the optional Writing Desk allows a separate plain-text draft. It is **not** a cloud service, AI story generator, or social writing platform.

Its defining priorities are **writer ownership, readable organization, safe saving and recovery, portable local data, and a polished but restrained interface**. The application is delivered as static web files through GitHub Pages; user library files stay in the folder the user authorizes. Browser access is primarily designed for Chromium browsers supporting the File System Access API, especially Edge and Chrome. A successful Android workflow was reported by the user, but every browser/device combination must still be tested independently.

**Current shipping baseline: v4.1.3.** It layers a dedicated, reversible mobile layout update on top of the v4.1.2 feature release. Earlier packages are retained to support code-only rollback where data formats are compatible.

## 2. Rules future development sessions must remember

1. **Do not start coding until Aaron gives an explicit green light.** Planning, mockups and feature discussions are not authorization to modify files.
2. **Aaron is the sole creative author.** Never invent or pitch plot, character, scene, or prose content for his publishable fiction unless he explicitly requests it. The app organizes his own work; do not use real manuscripts as material for generated story ideas.
3. **Push back constructively on bloat.** Prefer a few meaningful capabilities, simple flows, and minimal controls. The usual release-planning rhythm is to gather about **six or seven feature ideas**, but do not fill slots artificially.
4. **Protect the desktop design.** New mobile improvements must not visibly rearrange the established desktop experience. Use scoped responsive styles, compare screenshots at multiple desktop widths, and keep mobile updates isolated when rollback matters.
5. **Protect writers' files first.** No silent destructive migrations, guessed matches, automatic merges, automatic overwrites, hidden data loss, or removal of recovery mechanisms merely to gain speed.
6. **Keep novels and copied characters independent.** Linking books into a series must not fuse source folders, copy edits back to original characters, or force timeline duplication.
7. **Make actions reversible where practical and confirm destructive ones.** Preserve existing conflict detection, revision history, save readback verification, backup and recovery.
8. **Clearly distinguish tested from untested.** Isolated Chromium simulations are valuable, but are not proof of real USB behavior, Android compatibility, cross-browser printing, or live GitHub Pages behavior.
9. **Deliver self-contained release packages with the full source, updated tutorial, release history, and readable PDF QA report.** Keep old releases available for rollback. Never deliver just one edited script if the entire release has interdependent assets.
10. **Update this Project Knowledge Guide when a version ships**, reflecting actual code and verified test outcomes. If this guide conflicts with the release's code or tests, inspect the actual latest release first.

## 3. Non-negotiable product philosophy

- A writer creates the ideas; the application keeps them organized. It does not invent answers, automatically write stories or classify a writer's intentions.
- Read-only manuscript reference copies must not alter original drafts. Annotation data is separate.
- Optional onboarding is better than forced tutorials. Easy access to Help should exist everywhere.
- The writer should understand save state, backup status, and recovery limits without learning the underlying file system.
- A feature should feel native to the existing bookshelf, not like an unrelated second application.
- Performance improvements are welcome, but not at the expense of accurate saved data.

---

# PART II — PRODUCT & INTERFACE SPECIFICATION

## 4. Product structure and navigation

**Startup**: select a location; the application opens or creates `Character Bookshelf`, or recognizes a compatible legacy `Character Archive` library. Choose or create a writer profile. Writer profiles are local organizational identities, **not security accounts**.

**Writer bookshelf**: the writer's books appear as book-cover cards on ordinary shelves, alongside a “Recently worked on” strip. The top toolbar contains status, Storage Status, Search Library, Refresh View, Undo, writer switching, backup/restore and folder controls where applicable. The brand/logo returns to the current writer's bookshelf.

**Novel / Characters page**: opens one novel's character collection. Provides cover management, reviewed character JSON import, character creation, deletion safeguards, character sorting, optional user-defined tag filtering, and links to Character Tree, Timeline, Manuscript and Novel Notes. Existing novel titles can be edited **inline by clicking/hovering over the title**—no separate page, and no folder rename.

**Character editor**: six organized sections (Basic Information, Personality, Background, Relationships, Story Information, Freeform Notes), optional portrait, dates/history, search/navigation, and save handling. The contextual sidebar is used here, not as a permanent narrowing of the bookshelves and galleries.

**Character Tree**: a visual relationship map. Characters appear as cards with draggable positions; relationships are colored with a collapsible legend. Writers can create multiple relationship types, link characters by drag/drop or controls, undo, and export tree imagery/printable PDF.

**Timeline**: structured novel events with dates or relative/order information, optional involved characters, novel-wide and per-character views. The Series page reads these existing events; it does not store duplicate series timeline entries.

**Manuscript Reader**: read-only imported DOCX, PDF or TXT copy; separate novel-specific manuscript storage; import button and defined drag/drop target; reader controls, chapter navigation and reading-position memory where available. For TXT/DOCX, character mentions can be indexed by whole-word matches including confirmed aliases. PDF remains primarily a native page viewer; precise character mention jumps are not equivalent to TXT/DOCX.

**Manuscript Notes**: passage notes and chapter/page notes stored separately from document bytes. Passage notes retain source text and context to help relocate them when a newer manuscript is imported. Outcomes are matched, needs review, or unlinked. Notes survive manuscript replacement. For TXT/DOCX, annotated printable HTML can be printed/saved as PDF; for imported PDFs, use the documented notes-only reporting route rather than promising a merged margin-annotated PDF.

**Novel-wide Notes**: general notes tied to a novel but not to a character or manuscript position. Included in search, backups and recovery where supported.

**Series**: optional writer-level named groups of existing novels. Linked books stay on the **same ordinary bookshelf**, physically adjacent in series order, with a subtle clickable `◇` series label on their covers. That label opens the Series page. Each series page shows the linked books, independent character-copy controls and a combined chronological timeline. Undated or non-comparably dated events remain in their own section with the source book named. The book title link on the Series page already opens its novel page.

**Tutorial**: optional Getting Started entry after folder selection and persistent footer link. Illustrated, version-appropriate, navigable by topic and available in a separate pop-out browser window. Never force the walkthrough or interrupt a writer mid-task. Update the tutorial with feature releases and any hotfix that changes the documented workflow.

## 5. Visual and interaction design language (“Aaron's taste”)

| Element | Current direction / rule |
|---|---|
| Overall identity | Dark, polished, slightly literary, clean and functional; a serious writing workspace rather than a flashy social app. |
| Background | Near-black navy/charcoal, currently rooted around `#0b1018`; top bar around `#111925`. |
| Panels / cards | Layered slate/navy blues such as `#141f2d`, `#1a2839`, with subtle blue-gray borders (`#273348`, `#35475d`). |
| Primary actions | Moderate blue, approximately `#4777bd`; clear contrast without neon saturation. |
| Text | Almost-white primary text (`#e9eef7`), muted blue-gray descriptions (`#91a2b7`, `#a8bbd3`), readable type hierarchy. |
| Typography | Inter with system sans-serif fallbacks; strong section headings, compact metadata/eyebrows, comfortable line height. |
| Shapes | Modestly rounded buttons, cards and panels; thin dividers, soft shadows, restrained ornament. |
| Book covers | Attractive upright cover cards with a convincing bookshelf metaphor; user-uploaded covers supported; tasteful defaults when absent. |
| Icons | Small functional symbols and subdued indicators, not large decorative clutter. |
| Relationships | Multiple distinctive but subtle relationship colors with a collapsible legend. |
| Destructive actions | Clearly differentiated danger controls, confirmation and explanations. |
| Hover / focus | Subtle interactive outline and pencil for inline title edits; visible keyboard focus; no unexpected page changes. |
| Mobile | Compact menu, visible save status, touch-friendly controls, tighter spacing and card flow. |

**Aesthetic constraints from design reviews:** Keep the established desktop visual design. Do **not** create a separate bookshelf shelf for series, overcrowd covers with controls, place title-edit buttons on covers, or add an unnecessary series management page solely for grouping. Preserve the book title/card click behavior while making the small series badge an obvious but understated link. Action button edges and vertical centers must align precisely. The footer identifies the product and offers relevant links; it should not carry a marketing tagline. Use actual application screenshots in documentation, not speculative mockups mislabeled as screenshots.

**Layout constraints:** The bookshelf and All Characters galleries use the available width; the character editor may use its contextual sidebar. The fixed top toolbar must never obscure content, including where it wraps. The two prominent bookshelf actions (Series and New Novel) should align perfectly. On novel pages, group actions coherently beneath/next to the title at suitable breakpoints, without crowding long titles. Avoid large blank gaps between “Recently worked on” and shelf cards.

**Design evolution:** v4.1.3 is a *responsive presentation update*, not a redesign of desktop. The dedicated mobile CSS applies to narrow screens (including an added 751–970px tablet adjustment). At 1024px and 1366px, prior and updated desktop screenshots matched in the regions examined, which is evidence for those regions only, not a universal guarantee.

## 6. Existing character-question compatibility

**New characters (introduced in v4.1.2):** General-purpose questions such as the Lie, Truth, Want, Need, Formative Experience and Starting Circumstances; freeform optional `Character arc type` with **no predefined arc taxonomy or teaching descriptions**. Users may apply whichever writing method they choose.

**Existing characters:** Retain their previous Beliefs, Motivations, Significant Experiences and other original prompts/answers; they also gain the blank `Character arc type` field. The application must not reinterpret or silently remap historical answers. No K.M. Weiland-specific instruction or endorsement claim is included in the finalized character arc feature.

**Character fields are the writer's material.** The assistant may analyze or critique supplied character writing when explicitly asked, but should not create fictional answers for real novels.

## 7. Data model and local storage

The website is static HTML/CSS/JavaScript. The site files can be published on GitHub Pages, but **the writer library is not uploaded to GitHub**. The application uses a user-authorized File System Access folder handle (Chromium secure context). No login, tokens, dedicated cloud database or background sync are part of the design. Each start generally requires the user to choose/re-authorize a location.

Illustrative library structure (file names and optional files vary):

```text
Selected location/
  Character Bookshelf/                  (legacy Character Archive recognized)
    character-archive-manifest.json     (legacy-compatible name/schema)
    <writer-folder>/
      character-bookshelf-series.json   (optional writer-level series metadata)
      <novel-folder>/
        novel.json                      (novel identity, display title and metadata)
        characters/
          <name>--<id-prefix>.json     (one file per character)
        portraits/                      (optional images)
        revisions/                      (historical character snapshots)
        character-tree.json             (visual card positions)
        timeline.json                   (structured novel events)
        novel-notes.json                (optional general notes)
        manuscript-annotations.json     (optional separate manuscript notes)
        <imported manuscript copy>      (optional DOCX, PDF or TXT)
        <cover image>                   (optional)
```

The `character-archive-manifest.json` and some `character-archive-*` type markers deliberately retain legacy names. **Do not rename these merely to match the product branding**. Books have stable IDs and folders. Inline title edits change display text without renaming folders, and series membership is metadata, not folder movement. Copied characters acquire **new IDs** and become independent of their originals. Deferred relationship links are remapped only when corresponding destination characters exist; user-deleted links are not silently recreated.

**Storage limits in the v4.1.3 code:** volatile recovery budget 384 MiB and up to 20,000 files; writer ZIP backup scan budget 512 MiB and up to 30,000 files; manuscript reader import ceiling 64 MiB. These are implementation-specific constraints, not estimates of how much memory a browser will always have available.

## 8. Save, backup, recovery and data-safety behavior

- Autosave persists active character edits to the chosen library folder; save-status controls make success, pending writes, and failures visible.
- Verified writes and comparison against previously known file contents help detect failed saves and external edits. Never automatically overwrite a changed external file. Preserve a route to recover unsaved work.
- Undo is contextual/per-page and cannot reverse every destructive operation; warn clearly where Undo is unavailable.
- Character revision snapshots, compare/restore workflows, creation/update stamps and sort controls are supported.
- Regular **writer ZIP backups include imported manuscripts** and other novel/writer files. Restores use review and safety checks. Separate copies of the full library are also advisable.
- **RAM recovery** is volatile, temporary, clears when the tab/browser closes or reloads, and can be partial. It preserves recoverable essential library data and gives emergency save-to-new-folder options when storage becomes unavailable. Imported manuscript reference-copy bytes were excluded starting in v4.1 to conserve recovery budget. Manuscript annotations and original writer notes should remain within recovery protection.
- The Save Status area displays RAM snapshot usage in MiB, its limit and whether a snapshot is complete/partial. Snapshot size is **not** the same thing as disk library size.
- Do not claim that a recovery snapshot is a permanent backup. Do not silently discard notes, report full recovery when files are missing, or modify the live library to run QA tests.
- Always test with disposable libraries and keep the previous complete release ZIP before deployment. A software rollback is safe only when file schemas remain compatible; check this every time.

## 9. Manuscript rules and known technical boundaries

- DOCX, TXT and PDF are supported for importing a **separate, read-only copy**; the original user's source file is never edited by Character Bookshelf.
- Both Import and targeted drag-and-drop are available for manuscripts; character JSON import has its own targeted drop area and an explicit review process. Do not make the entire app window an indiscriminate drop zone.
- User-confirmed aliases/nicknames can join existing character-name whole-word searches in TXT/DOCX. Existing character profiles with zero matches remain visible. Chapter/occurrence navigation and highlights are strongest in TXT/DOCX.
- The native PDF view has different capabilities. Do not promise equivalent PDF text selection, anchored passage highlights or margin-note export without implementing/testing a specialized PDF workflow.
- Passage notes store selected quote, surrounding context, chapter/position and source-draft information; chapter/page notes are also supported. Upon replacement, prefer conservative matching: confident match, needs review, or unlinked. Multiple identical passages and changed wording must not trigger confident silent reattachment.
- Store notes separately from manuscript bytes; include notes in backups and RAM recovery. Keep notes if the manuscript is removed/replaced and preserve their original anchor info for troubleshooting.
- Printable TXT/DOCX annotated output is produced for browser print/Save as PDF, not necessarily as a directly constructed PDF binary. PDF manuscript notes currently export as a notes-only report. Describe that distinction accurately.

---

# PART III — RELEASE HISTORY (COMPLETE TO CURRENT BASELINE)

## 10. Release-by-release record

The following is a retrospective of the retained shipped release notes and code. Dates of older releases are intentionally omitted where unverified. **v4.1.3 is the latest documented package here; do not assume it is the deployed live site without checking.**

### v1.0 — First working USB release
- Local-folder/USB-first application after the initial OneDrive cloud-storage direction proved impractical; the abandoned cloud prototype was **not** an official version.
- Writer profiles, individual JSON character files, portraits, original character fields and autosave.

### v2.0 — Writer Bookshelves
- Writer-specific bookshelf experience, novel organization and All Characters galleries.
- Clearer navigation between bookshelf, gallery and editor.

### v3.0 — Storage organization and exports
- More structured library folder arrangement.
- Character and whole-novel exports to PDF and DOCX.

### v3.1 — Character Bookshelf name
- Product renamed from Character Archive to Character Bookshelf.
- `Character Bookshelf` is the preferred application folder; older `Character Archive` data remains supported.
- Internal legacy markers deliberately retained for compatibility.

### v3.2 — Safer deletion
- Delete-character and delete-novel controls, explicit confirmations and warnings.

### v3.3 — Character Tree
- Relationship graph with typed connections, movable character cards, automatic layout and persistent positions.

### v3.4 — Relationship workflow
- Improved connecting lines, multiple relationship types/targets, drag-to-link and Undo.

### v3.5 — Refresh and navigation
- In-app Refresh View, per-page Undo and attempts to restore navigation after browser reload.

### v3.6 — Timeline and library tools
- Structured timeline events at novel scope and related to characters.
- Writer-wide library search, user-uploaded book covers, character revision history.
- Character-tree image/print export (PNG and PDF workflows).

### v3.7 — Reviewed character imports
- JSON import comparison: editable existing profile on left; read-only, copyable proposal on right.
- New-character imports open a reviewable unsaved editor; duplicate detection and safe cancellation.
- Import should never merge or overwrite content without user action.

### v3.8 — Revision history and search polish
- Editable creation timestamps for older data, updated dates, sorting and recent-work indicators.
- Whole-word search, field highlighting/jump links, comparing earlier revisions.
- Writer ZIP backup/restore and clickable app logo returning to bookshelf.

### v3.9 — Storage resilience
- Writer creation/deletion controls, including typed confirmation for writer deletion.
- File conflict detection, readback save verification, pending-save retry and storage-status panel.
- Volatile RAM snapshot, emergency recovery to a different folder, complete/partial reporting, backup reminders and recovery notes.

### v4.0 — Reader and interface polish
- Read-only DOCX/PDF/TXT manuscript reader with novel and bookshelf entry points, chapter/navigation memory where supported.
- Fixed/sticky navigation, selected-page indicators and a subtly differentiated relationship color legend.
- Bottom footer with application identity, version and release history, and layout refinement.

### v4.0.1 — Fixed navigation hotfix
- Corrected topbar pinning/scroll behavior, content offset under toolbar and asset cache-busting.

### v4.0.2 — Relationship color hotfix
- Fixed CSS precedence that had suppressed distinct relationship colors in the tree.
- Verified the color fix without changing underlying relationship data.

### v4.1 — Series, manuscript navigation and reliability
- Named writer-level series, linked books in order, independent character copying and deferred tree relationship mapping.
- Series timeline combines existing per-novel events and identifies originating books; undated/relative events are separate.
- TXT/DOCX mention navigation for defined characters, whole-word matching, confirmed aliases and next/previous occurrence controls; PDF reader remains a native viewer.
- Indexed writer search, RAM recovery prioritization/exclusion of imported manuscript bytes.
- Optional, illustrated, pop-out tutorial with topic navigation and persistent footer access.

### v4.1.1 — Unified bookshelf hotfix
- Removed dedicated series-only bookshelf shelf/section.
- Linked novels stay among standalone books in the original bookshelf layout, grouped beside each other.
- Tiny clickable `◇` label on the cover opens the Series page; ordinary novel navigation remains unchanged.

### v4.1.2 — Character development and notes
- General Lie/Truth/Want/Need questions plus Formative Experience and Starting Circumstances for **new** characters; **legacy** characters retain original fields; freeform Arc Type for both.
- Manuscript and character JSON drop zones alongside import buttons and confirmation/review safeguards.
- Live RAM snapshot size in Save Status.
- Passage and chapter/page notes stored separately with conservative note relocation after manuscript replacement.
- TXT/DOCX printable manuscript with margin notes; PDF notes-only reporting limitation.
- Novel-wide notes, optional custom character tags, gallery filtering.
- Inline novel-title editing (same page, stable ID/folder), minor desktop button-alignment fixes, updated tutorial.

### v4.1.3 — Dedicated mobile release **(current baseline)**
- Separate update based on v4.1.2 so mobile changes can be rolled back without discarding those features.
- Compact touch-friendly mobile menu with visible save/recovery state.
- Improved bookshelf card/recent-work spacing, responsive book presentation and less unused space.
- Characters page gives title and action buttons their own rows; two-column gallery at applicable phone widths.
- Editor, Series, Tree, Timeline, Manuscript and Notes responsive adjustments, plus 751–970px narrow-tablet fix.
- Illustrated tutorial expanded with a mobile topic and actual test-build screenshots.
- **No planned file-schema migration or change to storage behavior.** Desktop comparison showed pixel-identical sampled regions at 1024px/1366px.

## 11. QA record, without overstating it

| Version | Reported verification | Important qualification |
|---|---|---|
| v4.0.2 | 36/36 automated stability audit checks | Isolated/simulated browser environment; real hardware and live site not certified. |
| v4.1 | 64/64 automated checks reported | Included integration/regression/stress tests; PDF mention navigation remained limited. |
| v4.1.1 | 20/20 patch-focused tests reported | Not a repeat of the entire v4.1 suite. |
| v4.1.2 | 39/39 automated checks reported | Isolated Chromium; note relocation and import safeguards tested on fixtures; real USB and complex manuscripts remain to verify. |
| v4.1.3 | 75/75 responsive presentation/navigation checks | **Not** 75 full data-integrity/storage tests; real Android, physical USB and live site were not part of that run. |

The current package includes `QA_REPORT.pdf`; **future releases must include a normal openable PDF QA report**, not only Markdown. Tests must be described in terms of exactly what ran. Don't extrapolate a green result from a simulated environment to unsupported devices or data conditions.

---

# PART IV — ARCHITECTURE, RELEASES & COLLABORATION

## 12. Current web release components

| File | Main responsibility |
|---|---|
| `index.html` | All application views, dialogs, controls and asset/script references. |
| `styles.css` | Established desktop visual style, shared components and legacy responsive rules. |
| `app.js` | Core state, file selection, writer/novel/character CRUD, saving, revision history, tree, timelines, search, import, backup, recovery, baseline reader. |
| `series-v41.js` | Series data, bookshelf linking, character copy/relationship logic, combined timeline. |
| `manuscript-v41.js` | TXT/DOCX character-mention navigation and aliases. |
| `features-v412.js` | Novel notes, tags, title editor, recovery meter, drop areas, manuscript notes and exports. |
| `mobile-v413.css` | Mobile and narrow-tablet layout overrides; keep desktop presentation unchanged. |
| `mobile-v413.js` | Compact mobile topbar action menu behavior. |
| `tutorial.html` | Optional, pop-out, navigable illustrated guide. |
| `tutorial-assets/` | Version-appropriate actual screenshots. |
| `README.md` | Installation, rollback and operational notes. |
| `RELEASE_HISTORY.md` | Human-readable change log. |
| `QA_REPORT.md` and `QA_REPORT.pdf` | Test evidence, scope, exceptions, deployment cautions. |
| `THIRD_PARTY_LICENSES.md` | Bundled third-party notices. |

**Production packaging rule:** Upload the *complete* contents of a new release package, preserving relative paths. Cache-busting query strings should reference the new version. Do not infer that merely publishing the application also publishes or backs up a user's local library.

## 13. Safe release workflow

1. **Collect and review ideas.** Aim for approximately six or seven meaningful additions when warranted. Separate low-risk polish/hotfixes from major features and major responsive redesigns.
2. **Confirm design before code.** Use screenshots, concise copy, interactive previews and discussion. Do not deploy speculative story-writing features. Ask about consequential data behavior, but do not repeatedly re-ask settled decisions.
3. **Freeze the release baseline.** Save the complete currently working source ZIP and identify the intended successor version. Hotfix numbers are flexible; do not assign a future number as a promise.
4. **Plan compatibility.** Document file additions/schema changes, how new code reads old JSON, whether old code can still read updated data, and rollback effects. Never erase or auto-relabel historic character answers.
5. **Build on a disposable copy.** Never run experiments on the user's flash drive, primary library or live GitHub deployment.
6. **Test modules and workflows.** Syntax, startup, desktop/mobile presentation, all novel pages, writer switching, imports, search, series, tree, timelines, notes, backup/restore, save failure, external conflicts and recovery. Include large character libraries and realistic manuscript formats when the change touches those areas.
7. **Check edge cases.** Canceled dialogs, duplicate imports, stale drafts, ambiguous annotation anchors, missing files, disconnected storage, interrupted writes, browsers without permission and partially complete recovery.
8. **Verify visual fidelity.** Compare desktop before/after at multiple widths; mobile screenshots at narrow widths; inspect tutorial images. Do not claim pixel identity beyond the regions actually compared.
9. **Generate complete deliverables.** Release ZIP, versioned README, full release history, tutorial/screenshots, QA report in **PDF**, and revised Project Knowledge Guide. Source should remain editable and auditable.
10. **User deployment / QA.** Remind Chief QA to back up the real library, deploy the full package, clear stale browser resources if necessary, test a disposable library, and report actual-hardware results. Do not claim to have deployed or modified the live site.

**Rollback policy:** Keep full versioned release ZIPs. If an isolated mobile-only update fails, redeploy the preceding complete code package without changing library data, *but only once schema compatibility has been confirmed*. Backups protect data independently of code rollback.

## 14. Accepted principles, exclusions and long-term ideas

**Accepted product direction**
- Local-first ownership; no required cloud sign-in or automatic uploads.
- Standalone novels and linked-series books share one bookshelf.
- Character profiles copied across books remain independent; automatic relationship linking is limited and respectful of intentional edits.
- Notes and imported manuscripts remain separate entities; annotations should persist across draft replacement.
- Optional tutorial with screenshots, footer entry, pop-out navigation and release-specific maintenance.
- Freeform character arc terminology, not a prescribed theory or reproduced writing-course worksheet.
- Dark, structured layout that serves writers instead of displaying excessive controls.

**Explicitly deferred / not promised**
- Automatic discovery of new characters in manuscripts and automated profile creation. This was intentionally moved to the **long-term roadmap**.
- Full Firefox/Safari support, pending further work around File System Access limitations.
- Equal PDF versus DOCX/TXT character-mention highlighting/navigation or fully integrated annotated PDF margins.
- Streaming backups or virtualized long-manuscript rendering: possible optimizations, not committed features.
- AI-generated publishable story content or an automatic story-writing assistant.
- Cloud-sync infrastructure or mandatory account creation.

**Potential future quality focus:** broader integrity audits, cross-browser testing, physical-device regression, large realistic manuscript tests, accessibility and public-distribution documentation. These are possible directions, not promises or approved scope.

## 15. Project communication and responsibilities

Aaron is **Chief QA, product owner and sole arbiter of taste and features**. “Claire” is the friendly development partner who can propose UX or engineering improvements and should speak up when a design will be complex, fragile or unnecessary. The relationship is collaborative rather than purely obedient: offer grounded trade-offs and recommend the simplest safe implementation. Keep banter light (“Chief QA”, “Developer Claire”) while being exact about data safety and actual results.

Do not confuse an approved *plan* with an approved *implementation*. Do not start coding after a brainstorming turn or a UI mockup unless Aaron explicitly authorizes it. The sole-creative-author boundary applies to novels, stories, scenes, plots, character invention and prose, **not** to software architecture, testing, useful app features or UI critique.

When a bug is reported, reproduce it if feasible, identify source version and environment, distinguish code/UX/data issues, make the smallest safe fix, package a separate hotfix if warranted, and run focused regression tests. When an update finishes, give a concise change summary, verified results, known limitations, full package link and readable QA document.

## 16. What a future conversation should do first

- Ask or inspect **which release is currently deployed**, which ZIP is the known-good fallback and whether the reported issue occurs on desktop, phone or both. The latest documented build here is **v4.1.3**, but a user may have deployed another version later.
- Check the newest source package, `RELEASE_HISTORY.md`, and `QA_REPORT` rather than assuming this summary is current.
- For a new feature, map its effect on storage, UI, existing JSON, backup/recovery, desktop layout and mobile behavior before implementation.
- For a design review, use this visual specification and the latest actual screenshots, then let Aaron judge changes before coding.
- For distribution readiness, test public release packaging, licenses, data recovery and unsupported browsers separately from feature completeness.
- Keep Project Knowledge and release history current after every shipped version.

## 17. Source provenance and confidence

This guide was compiled from the retained **v4.1.3 release source**, its `README.md`, `RELEASE_HISTORY.md`, `QA_REPORT.md`, earlier retained release files, and the product decisions made in the Character Bookshelf development conversation. Design tastes and collaboration rules are user decisions, not claims made by the software source. Test numbers are as **reported in retained QA records**; this document does not claim to independently rerun every prior test. Screenshots in the companion document are from disposable QA libraries, not the user's private writing data.

**Maintenance note:** This is a living baseline. Update the current-version line, architecture, decisions, release log, QA/limitations and screenshots whenever a new version ships. Always preserve a historic copy alongside the newly updated edition.


## v4.2.2 hotfix addendum — November 24, 2026
The v4.2.1 World Maps JavaScript module contained a missing closing parenthesis in its pencil pointerMove handler, preventing the entire editor from executing. The broken UI showed a disconnected local folder and an indefinite loading message, although this symptom alone did not imply user map files had been deleted. v4.2.2 fixes the syntax error and adds a visible startup failure message and connection safety warning. It does not alter world-maps schema 1, storage, backup/recovery rules, or copied-map behavior. ES module syntax check passed; 9/9 model tests passed; controlled Chromium smoke using a synthetic folder passed create/stamp/pencil/erase/save/reopen. Live GitHub Pages, real File System Access permission, hardware and full interaction regression remain unverified.
