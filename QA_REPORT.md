# QA Report — Character Bookshelf v4.5.10

## v4.5.10 — Timeline Full-Screen & Export Defaults (QA candidate)

**December 13, 2026 | Base: complete v4.5.9.** Chief QA reported that the Hourly Timeline Full screen button did not expand the workspace. The actual host class was `timelineVisual`, while full-screen CSS targeted `tlVisual`. Correct the selectors, expand the in-app panel to the browser viewport, and rerender on entry/exit using the existing timeline state. Preserve day, interval, zoom, character filter and selected lanes; retain scroll offsets where the new viewport permits. Escape and the Exit full screen button close the view; event dialogs remain accessible. Graph uses the same fixed path. Standard Timeline and Character Creator controls are unchanged. This is in-app full screen, not operating-system full screen.

The existing **Page breaks (Word / PDF)** label is retained. Page breaks start unchecked for each newly opened Download Manuscript session (Extended and Custom); the user can still explicitly enable them. Other export defaults and the original manuscript are unchanged. No storage/schema changes or new dependencies. Browser cache-busting URLs updated for changed runtime assets.

**QA:** 165 fresh passing checks: 65 Node regression, 52 Timeline browser checks and 48 manuscript browser checks. Actual viewport geometry, enlarged canvas viewport, retained lanes/settings, Escape and button exit, and editing in expanded mode verified. Default DOCX has no forced page-break markup; default short PDF fits on one page; explicit opt-in still generates Word and PDF page breaks. New download session resets the checkbox. Tests use injected production HTML/CSS/JS in isolated Chromium, simulated storage and, where required, a test SHA-256 bridge. First Node run had two outdated version assertions, corrected and rerun successfully. Historical Timeline and ZIP-transfer version assertions updated; ZIP-transfer suite not rerun. Existing page-break test now explicitly opts in. Earlier full-screen check only examined a state class; strengthened to check actual geometry. Live Edge, physical USB, full standalone and unrelated browser suites not tested. Keep v4.5.9 and a pre-update library backup for rollback.

**Roadmap:** v4.6 Multi-Window Workspace; v4.7 docking and ultrawide; v4.8 tentative Glass UI. No multi-window implementation in this hotfix.

## Browser evidence
## timeline
PASS loaded application reports v4.5.10
PASS standard opens by default, list preserved
PASS opening timeline is read-only, legacy and custom data intact
PASS graph optional, standard hidden
PASS graph shows all events including unknown dates
PASS chronological graph uses actual elapsed years
PASS sequential graph mode
PASS graph export valid standalone SVG, includes all records
PASS legacy dialog fields untouched, precision optional
PASS hourly opens shared timeline with character lanes collapsed
PASS hourly has 00:00 through 24:00 and exact point time
PASS overlapping events get separate lanes
PASS unspecified time remains available but unplaced
PASS unscheduled quick list remains collapsed and available
PASS unplaced event can be edited without scrolling the entire day
PASS opt-in character lanes show linked event without new records
PASS collapse returns to shared timeline
PASS interval changes grid
PASS zoom changes visual dimensions
PASS overnight continues next day with exact end
PASS calendar date navigation isolates date events
PASS calendar next day
PASS character filter uses existing links
PASS hourly full screen fills real viewport
PASS hourly full screen retains settings and lanes
PASS hourly canvas viewport grows
PASS Escape exits actual full screen
PASS graph full screen fills real viewport
PASS graph button exits full screen
PASS event dialog works while expanded
PASS full screen can exit after event dialog
PASS hourly export includes overnight, unplaced, shared view
PASS add from hourly prefills selected story day
PASS invalid duration rejected without write
PASS new event saved with exact timing, linked character and color
PASS reopen loads precision
PASS editing event updates same record
PASS undo restores timing through verified existing path
PASS standard list shows new timed event and original freeform date
PASS editing legacy event preserves arbitrary fields and does not invent precision
PASS Character Creator event dialog unchanged, precision hidden and disabled
PASS Creator add retains linked character and standard fields
PASS re-enter Timeline resets to standard
PASS calendar-year mismatch requires deliberate correction
PASS explicit date supplies blank year
PASS mobile viewport retains optional hourly navigation and scroll grid
PASS no data writes from view switching or export
PASS 500 event graph render-only stress fixture
500 graph events render ms: 49
PASS failed tracked timeline write keeps dialog and leaves verified file unchanged
PASS failed timeline write is retained in existing recovery pending bytes
PASS retry verifies save and clears pending data
PASS no browser page errors

## ms
PASS reader is default and existing annotations / mentions visible
PASS no draft or marking files created by viewing
PASS original chapter recognized with word count
PASS chapter marker is persisted separately
PASS chapter heading and word counts appear in reader
PASS green highlight persists exact text offsets
PASS highlight is visibly registered
PASS character mention decoration and saved highlight coexist
PASS second color independent
PASS color filtering keeps chapter and matching highlight
PASS read-only imported reference bytes unchanged
PASS existing passage annotation still saves independently
PASS extended export defaults to no page breaks
PASS custom export defaults to no page breaks
PASS default DOCX contains no forced page breaks
PASS default PDF keeps short chapters together
PASS Word export genuine DOCX with heading, shading and page breaks
PASS TXT export contains explicit highlight notation
PASS direct PDF preserves visual marking and heading
PASS new download session resets page breaks to unchecked
PASS Writing Desk opens independently of reader
PASS draft word count and unsaved state
PASS draft verified in separate recoverable JSON
PASS focus mode opens
PASS Escape closes focus mode
PASS draft TXT export exact
PASS draft Word export includes both lines
PASS switching to reader verifies unsaved draft first
PASS reopening loads saved draft
PASS markings relocate to unique unchanged paragraph and context
PASS ambiguous highlight stays review-needed rather than guessed
PASS explicit reattachment persists revised source
PASS failed marking write preserves last verified record and pending marking
PASS pending marking included in snapshot
PASS retry commits pending marking
PASS DOCX source loads via real importer and parser
PASS unmatched markings kept across DOCX replacement
PASS DOCX text can be highlighted
PASS removing a marking never removes source text
PASS failed handle lookup retains dirty draft
PASS recovery snapshot contains unsaved draft before handle lookup
PASS direct recovery includes new draft without original drive
PASS continue working loads recovered writing draft
PASS recovered copy does not pretend excluded reference exists
PASS normal writer ZIP includes draft and marking sidecars
PASS external draft conflict refuses overwrite
PASS mobile writing controls remain available
PASS no browser page errors

## Node evidence
TAP version 13
# Subtest: saved map Cancel has no dependency on form validation
ok 1 - saved map Cancel has no dependency on form validation
  ---
  duration_ms: 1.359286
  type: 'test'
  ...
# Subtest: compact title condition is based on cover width, not universal
ok 2 - compact title condition is based on cover width, not universal
  ---
  duration_ms: 1.175017
  type: 'test'
  ...
# Subtest: uploaded artwork and spine titles remain intact
ok 3 - uploaded artwork and spine titles remain intact
  ---
  duration_ms: 0.25758
  type: 'test'
  ...
# Subtest: 120 contours across five roughness levels are bounded, connected and varied
ok 4 - 120 contours across five roughness levels are bounded, connected and varied
  ---
  duration_ms: 3160.934778
  type: 'test'
  ...
# Subtest: clusters retain the requested count, separate islands and unequal island sizes
ok 5 - clusters retain the requested count, separate islands and unequal island sizes
  ---
  duration_ms: 1799.622363
  type: 'test'
  ...
# Subtest: stored pre-update landmass coordinates survive validate and independent copy without regeneration
ok 6 - stored pre-update landmass coordinates survive validate and independent copy without regeneration
  ---
  duration_ms: 93.782491
  type: 'test'
  ...
# Subtest: coastlines vary by seed; repeat seed deterministic
ok 7 - coastlines vary by seed; repeat seed deterministic
  ---
  duration_ms: 347.235314
  type: 'test'
  ...
# Subtest: roughness and island counts alter geometry
ok 8 - roughness and island counts alter geometry
  ---
  duration_ms: 390.779113
  type: 'test'
  ...
# Subtest: legacy shapes valid; newly generated landmass schema 2
ok 9 - legacy shapes valid; newly generated landmass schema 2
  ---
  duration_ms: 127.408776
  type: 'test'
  ...
# Subtest: closed geometry normalizes points and rejects degenerate boundary
ok 10 - closed geometry normalizes points and rejects degenerate boundary
  ---
  duration_ms: 0.565045
  type: 'test'
  ...
# Subtest: smooth paths close or stay open as requested
ok 11 - smooth paths close or stay open as requested
  ---
  duration_ms: 0.584584
  type: 'test'
  ...
# Subtest: route length and endpoint snapping
ok 12 - route length and endpoint snapping
  ---
  duration_ms: 0.303168
  type: 'test'
  ...
# Subtest: expanded objects reject schema 1 and invalid coordinates
ok 13 - expanded objects reject schema 1 and invalid coordinates
  ---
  duration_ms: 0.723615
  type: 'test'
  ...
# Subtest: unknown building and missing custom boundary rejected
ok 14 - unknown building and missing custom boundary rejected
  ---
  duration_ms: 0.557203
  type: 'test'
  ...
# Subtest: copy/recovery preserve independent geometry and calibration
ok 15 - copy/recovery preserve independent geometry and calibration
  ---
  duration_ms: 1.258152
  type: 'test'
  ...
# Subtest: combine promotes legacy target without modifying source
ok 16 - combine promotes legacy target without modifying source
  ---
  duration_ms: 0.729052
  type: 'test'
  ...
# Subtest: duplicate road offsets points, building resize independent
ok 17 - duplicate road offsets points, building resize independent
  ---
  duration_ms: 0.340174
  type: 'test'
  ...
# Subtest: rotate road preserves length
ok 18 - rotate road preserves length
  ---
  duration_ms: 0.194234
  type: 'test'
  ...
# Subtest: schema2 JSON discovery and independent import
ok 19 - schema2 JSON discovery and independent import
  ---
  duration_ms: 0.922635
  type: 'test'
  ...
# Subtest: invalid calibration rejected
ok 20 - invalid calibration rejected
  ---
  duration_ms: 0.307114
  type: 'test'
  ...
# Subtest: building templates valid; geometry cap enforced
ok 21 - building templates valid; geometry cap enforced
  ---
  duration_ms: 1.445356
  type: 'test'
  ...
# Subtest: discovers original map JSON in a separate writer folder without writing
ok 22 - discovers original map JSON in a separate writer folder without writing
  ---
  duration_ms: 24.666958
  type: 'test'
  ...
# Subtest: standalone JSON import keeps image unlinked without its source folder
ok 23 - standalone JSON import keeps image unlinked without its source folder
  ---
  duration_ms: 2.764111
  type: 'test'
  ...
# Subtest: invalid file, fake image hash and unsafe image paths are rejected
ok 24 - invalid file, fake image hash and unsafe image paths are rejected
  ---
  duration_ms: 5.558888
  type: 'test'
  ...
# Subtest: UI exposes separately labeled saved-map import and source-folder/JSON selection
ok 25 - UI exposes separately labeled saved-map import and source-folder/JSON selection
  ---
  duration_ms: 0.817516
  type: 'test'
  ...
# Subtest: real SHA-256 rejects tampered original images before import
ok 26 - real SHA-256 rejects tampered original images before import
  ---
  duration_ms: 13.525337
  type: 'test'
  ...
# Subtest: all release JavaScript files parse, and module entry point imports
ok 27 - all release JavaScript files parse, and module entry point imports
  ---
  duration_ms: 743.363148
  type: 'test'
  ...
# Subtest: stamp enlarge then shrink retains position and original size
ok 28 - stamp enlarge then shrink retains position and original size
  ---
  duration_ms: 1.042487
  type: 'test'
  ...
# Subtest: shape and text resize reversibly without shifting center
ok 29 - shape and text resize reversibly without shifting center
  ---
  duration_ms: 0.364401
  type: 'test'
  ...
# Subtest: duplicate retains properties, creates new independent ID and shifts only position
ok 30 - duplicate retains properties, creates new independent ID and shifts only position
  ---
  duration_ms: 0.31767
  type: 'test'
  ...
# Subtest: duplicated pencil stroke shifts its path and does not mutate original
ok 31 - duplicated pencil stroke shifts its path and does not mutate original
  ---
  duration_ms: 0.47631
  type: 'test'
  ...
# Subtest: full-page toolbar exposes Fit, uses navigate by default and has no Select/Pan buttons
ok 32 - full-page toolbar exposes Fit, uses navigate by default and has no Select/Pan buttons
  ---
  duration_ms: 0.566467
  type: 'test'
  ...
# Subtest: user facing RAM recovery is displayed in decimal MB
ok 33 - user facing RAM recovery is displayed in decimal MB
  ---
  duration_ms: 2.087157
  type: 'test'
  ...
# Subtest: bookshelf introduces optional mode toggle and preserves series grouping
ok 34 - bookshelf introduces optional mode toggle and preserves series grouping
  ---
  duration_ms: 2.709118
  type: 'test'
  ...
# Subtest: World Maps entry point parses AS AN ES MODULE (regression v4.2.1)
ok 35 - World Maps entry point parses AS AN ES MODULE (regression v4.2.1)
  ---
  duration_ms: 59.085933
  type: 'test'
  ...
# Subtest: World Maps is loaded with map core in app HTML
ok 36 - World Maps is loaded with map core in app HTML
  ---
  duration_ms: 1.723216
  type: 'test'
  ...
# Subtest: Existing map index schema remains unchanged
ok 37 - Existing map index schema remains unchanged
  ---
  duration_ms: 0.280745
  type: 'test'
  ...
# Subtest: blank map retains valid independent canvas geometry
ok 38 - blank map retains valid independent canvas geometry
  ---
  duration_ms: 12.514877
  type: 'test'
  ...
# Subtest: cluster stamps count as one saved object
ok 39 - cluster stamps count as one saved object
  ---
  duration_ms: 0.35725
  type: 'test'
  ...
# Subtest: independent copy does not share annotations
ok 40 - independent copy does not share annotations
  ---
  duration_ms: 0.811817
  type: 'test'
  ...
# Subtest: compatible map copies can be combined
ok 41 - compatible map copies can be combined
  ---
  duration_ms: 0.612516
  type: 'test'
  ...
# Subtest: duplicates are skipped in repeated imports
ok 42 - duplicates are skipped in repeated imports
  ---
  duration_ms: 1.099693
  type: 'test'
  ...
# Subtest: selected-only annotation import respects IDs
ok 43 - selected-only annotation import respects IDs
  ---
  duration_ms: 0.42304
  type: 'test'
  ...
# Subtest: incompatible maps refuse merges
ok 44 - incompatible maps refuse merges
  ---
  duration_ms: 1.09162
  type: 'test'
  ...
# Subtest: recovery drops source bytes but retains name/fingerprint/objects
ok 45 - recovery drops source bytes but retains name/fingerprint/objects
  ---
  duration_ms: 0.526887
  type: 'test'
  ...
# Subtest: no writing-library schema changes
ok 46 - no writing-library schema changes
  ---
  duration_ms: 0.68801
  type: 'test'
  ...
# Subtest: explicit shared parentage only; direction normalized and originals unchanged
ok 47 - explicit shared parentage only; direction normalized and originals unchanged
  ---
  duration_ms: 25.24059
  type: 'test'
  ...
# Subtest: shared linking only adds missing parents and rejects conflicting types
ok 48 - shared linking only adds missing parents and rejects conflicting types
  ---
  duration_ms: 6.194718
  type: 'test'
  ...
# Subtest: collapsed group hides internal nodes only; external endpoint retains member name
ok 49 - collapsed group hides internal nodes only; external endpoint retains member name
  ---
  duration_ms: 2.477577
  type: 'test'
  ...
# Subtest: group validation avoids duplicates and removes stale members from view
ok 50 - group validation avoids duplicates and removes stale members from view
  ---
  duration_ms: 0.447977
  type: 'test'
  ...
# Subtest: labels do not overlap other labels or cards on fixture
ok 51 - labels do not overlap other labels or cards on fixture
  ---
  duration_ms: 34.715899
  type: 'test'
  ...
# Subtest: synthetic graph projection and routing with 10 characters
ok 52 - synthetic graph projection and routing with 10 characters
  ---
  duration_ms: 6.468052
  type: 'test'
  ...
# Subtest: synthetic graph projection and routing with 50 characters
ok 53 - synthetic graph projection and routing with 50 characters
  ---
  duration_ms: 69.080498
  type: 'test'
  ...
# Subtest: synthetic graph projection and routing with 100 characters
ok 54 - synthetic graph projection and routing with 100 characters
  ---
  duration_ms: 231.784621
  type: 'test'
  ...
# Subtest: synthetic graph projection and routing with 250 characters
ok 55 - synthetic graph projection and routing with 250 characters
  ---
  duration_ms: 559.135531
  type: 'test'
  ...
# Subtest: synthetic graph projection and routing with 500 characters
ok 56 - synthetic graph projection and routing with 500 characters
  ---
  duration_ms: 19.961538
  type: 'test'
  ...
# Subtest: relationship route detours around unrelated cards
ok 57 - relationship route detours around unrelated cards
  ---
  duration_ms: 1.389391
  type: 'test'
  ...
# Subtest: compact-only cover label, original title, spine title and accessible tooltip supported
ok 58 - compact-only cover label, original title, spine title and accessible tooltip supported
  ---
  duration_ms: 9.934113
  type: 'test'
  ...
# Subtest: stamp popover only shows for selected stamps and is not inside scrollable toolbar
ok 59 - stamp popover only shows for selected stamps and is not inside scrollable toolbar
  ---
  duration_ms: 0.994434
  type: 'test'
  ...
# Subtest: versions match and legacy index schema remains unchanged
ok 60 - versions match and legacy index schema remains unchanged
  ---
  duration_ms: 2.835508
  type: 'test'
  ...
# Subtest: writer discovery recognizes legacy book and series metadata without requiring a writer marker
ok 61 - writer discovery recognizes legacy book and series metadata without requiring a writer marker
  ---
  duration_ms: 1.921216
  type: 'test'
  ...
# Subtest: user approves registration; existing writer folder is not overwritten or merged
ok 62 - user approves registration; existing writer folder is not overwritten or merged
  ---
  duration_ms: 0.941714
  type: 'test'
  ...
# Subtest: external writer folder copy is preflighted, independent, and failure cleaned up
ok 63 - external writer folder copy is preflighted, independent, and failure cleaned up
  ---
  duration_ms: 0.475359
  type: 'test'
  ...
# Subtest: UI offers scan, folder choose, drag/drop, and a review dialog
ok 64 - UI offers scan, folder choose, drag/drop, and a review dialog
  ---
  duration_ms: 0.456451
  type: 'test'
  ...
# Subtest: version is updated and all existing map source paths remain unchanged
ok 65 - version is updated and all existing map source paths remain unchanged
  ---
  duration_ms: 0.525044
  type: 'test'
  ...
1..65
# tests 65
# suites 0
# pass 65
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 5205.00594
