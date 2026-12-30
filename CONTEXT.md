# Neovim · Default motions

This is a keyboard recall guide. Each sheet gives five small, independent tasks on one buffer. The board shows the actual text and the two positions; the explanation belongs next to the exact keys. The reference, key index and drill directory are separate. The HTML works offline without scripts. Its embedded ZIP is identical to the published practice kit.

## Notation and scope

- Start in Normal mode. Key sequences are case-sensitive. In written answers enter the literal notation `<CR>`, `<Space>` or `<BS>`; in Neovim use Enter, the space bar or Backspace. A count is a sequence of digits typed before a motion. Read `2f,` as `2`, `f`, comma.
- Positions are one-based **buffer line:column**. Examples use ASCII without tabs, so in these buffers character columns and byte columns agree. Screen columns can still differ after wrapping. The visible space, empty-line and continuation markers in the guide are absent from the actual buffers.
- Every reference starts independently. A prepared mark or search is already in effect at the yellow cell. **Trace** is cumulative instead. In **Ranges**, `y` is the measuring operator, not part of the motion. The printed span is checked against a real register, including its final newline for a linewise operation.
- The reference uses built-in Normal-mode motions. In Neovim's terminology, jump-list travel (`CTRL-O`, `CTRL-I`), change-list navigation (`g;`, `g,`), scrolling (`CTRL-D`, `CTRL-U`) and text-object selection (`iw`, `a(`) are separate topics. See `:help motion.txt`, `:help jump-motions`, `:help scrolling` and `:help text-objects`.
- The clean build used for these examples has `nostartofline`, `whichwrap=b,s`, `wrap`, `wrapscan` and zero `scrolloff`. Older versions may give different jump columns. A filetype, a user mapping or a plugin can also change what you see. Compare with `:verbose nmap w`, `:set iskeyword?`, `:set startofline?` and a clean session.

## Practice

From the extracted ZIP root, in a dedicated terminal window, run:

```sh
nvim --clean --noplugin -i NONE -n -c "luafile practice.lua"
```

Use `:Drill 14` for a good first contrast. The trainer creates a scratch window with the correct geometry, sets up the cursor, and highlights the destination. Use **your own motion keys**, then `:Check`. `:Advance` loads the next question. `:Again` restores a fresh copy of the same exercise. Try `:Card 19.2`, `:Shuffle 10`, `:Exam 10` or `:Review`. A miss stays in review until a first-try success. There are no trainer key mappings. Only the session's colon commands are added. Progress is a plain text list of missed exercise IDs beside the extracted files. `:qa!` exits this dedicated instance.

`boards/` contains the original unmarked text for manual practice. Keep trailing spaces intact. The accompanying `answers/` files provide starting coordinates, any preparation and the intended keys. Use the live session for exercises that depend on a specific window width. To check your installation against the entire answer key, run from the kit root:

```sh
nvim --clean --noplugin --headless -i NONE -n -c "luafile check.lua"
```

## Authoring and verification

The numbered source files in `authoring/` each have six sheets. An `@@` header identifies the topic, help tag, local rule and optional window size. `>` introduces the board: `·` denotes one ASCII space and `↵` separates lines. Each task starts with `origin keys destination`, followed by ` :: prompt :: note`. A single number means a column on line one. In the origin, `@a:2:9` requests a local mark a at 2:9. In a command, `⇒` separates prior setup from the requested answer. `~` separates successive motions on a route. These authoring markers are not keys to press.

`pairs.txt` points at two independently verified motions starting in the same state. `traces.txt` records four successive motions and all four expected positions. `ranges.txt` specifies exact register contents, including whitespace. `engine.lua` replays the keystrokes with remapping disabled and checks the buffer change tick. `motions.py` checks the observations against the authored positions instead of assuming that the explanation is correct.

Build from the repository root with Neovim on PATH, Python 3.11+, the `typst` Python package, Ubuntu Mono and Ubuntu Sans or Ubuntu. The generated `.typ` is standalone. The audit additionally uses PyMuPDF and Playwright with Chrome. Set `BROWSER_CHANNEL=chromium` for Playwright's Chromium.

```sh
python -X utf8 authoring/motions.py
python -X utf8 authoring/build.py
python -X utf8 authoring/audit.py
```

The builder also runs the motion checks. For individual audits pass `book`, `site` or `kit`. The kit audit extracts a fresh ZIP and exercises all 300 tasks, then checks review across two Neovim sessions. The browser audit compares every answer field with the embedded deck and checks the navigation, exact feedback, blind practice and reset with page scripts and network access disabled.
