# Neovim · Default motions

**[Download the offline trainer](https://github.com/a100t/neovim-guide/raw/refs/heads/main/neovim-v1.html)** · [418-page pocket PDF](neovim-v1.pdf) · [Live Neovim practice kit](https://github.com/a100t/neovim-guide/raw/refs/heads/main/neovim-v1-examples.zip) · [Standalone Typst](neovim-v1.typ)

Learn the default Normal-mode motions from marked cursor positions. No plugins or remappings. Open `index.html` or the downloaded HTML locally in a modern browser. No network or JavaScript required.

```text
user.name next
^   ^     ^
1   5    11
```

Start on `u`. A lowercase `w` stops on the dot at **1:5**. Uppercase `W` treats `user.name` as one nonblank run and reaches `next` at **1:11**. [See the board](neovim-v1.pdf#page=21) · [Predict both](neovim-v1.pdf#page=198) · [Write the keys](neovim-v1.pdf#page=235)

Yellow marks the start, mint the target and lavender a motion that stays put. Count lines and columns from **1**. A middle dot shows a space, ∅ an empty line and ↳ a wrapped continuation. Type `<CR>` for Enter, `<Space>` for Space and `<BS>` for Backspace in written drills. Press the actual keys in Neovim.

## Motion index

[All topics](neovim-v1.pdf#page=3) · [Key index](neovim-v1.pdf#page=6) · [How to read a board](neovim-v1.pdf#page=2)

| Sheets | Topic |
|---|---|
| 01–06 | [Steps and line edges](neovim-v1.pdf#page=8) |
| 07–12 | [Lines and columns](neovim-v1.pdf#page=14) |
| 13–18 | [Word units and punctuation](neovim-v1.pdf#page=20) |
| 19–24 | [Finding a character](neovim-v1.pdf#page=26) |
| 25–30 | [Searching the buffer](neovim-v1.pdf#page=32) |
| 31–36 | [Sentences, paragraphs and sections](neovim-v1.pdf#page=38) |
| 37–42 | [Matching and nesting](neovim-v1.pdf#page=44) |
| 43–48 | [Marks and remembered positions](neovim-v1.pdf#page=50) |
| 49–54 | [Window and display rows](neovim-v1.pdf#page=56) |
| 55–60 | [Precision and special cases](neovim-v1.pdf#page=62) |

## Drills

[Directory](neovim-v1.pdf#page=7) · [Keys](neovim-v1.pdf#page=4) · [Landing](neovim-v1.pdf#page=5) · [Pairs](neovim-v1.pdf#page=188) · [Spell](neovim-v1.pdf#page=225) · [Repairs](neovim-v1.pdf#page=298) · [Mixed](neovim-v1.pdf#page=311) · [Trace](neovim-v1.pdf#page=336) · [Ranges](neovim-v1.pdf#page=369) · [Live](neovim-v1.pdf#page=418)

- **Keys**: reproduce the requested route. **Landing**: predict a destination as `line:column`. Start each example independently.
- **Pairs** and **Spell**: compare 36 contrasts in both directions. **Repairs**: change a command that reaches the wrong cell. **Mixed**: 24 rounds of five targets.
- **Trace**: predict every stop of 16 four-move sequences. **Ranges**: use the built-in `y` operator to inspect 24 motion spans. It copies without editing. Write `<Space>` and `<NL>` for copied whitespace.
- The HTML checks exact notation. The live trainer checks the actual position, accepting other routes. Use **Hide feedback** to finish a page before grading.

## Practise inside Neovim

Extract the ZIP and run this in its root (80 × 30 terminal recommended):

```sh
nvim --clean --noplugin -i NONE -n -c "luafile practice.lua"
```

Move to the green cell, then enter `:Check`. Try `:Advance`, `:Again`, `:Card 14.2`, `:Drill 19`, `:Shuffle 10`, `:Exam 10` or `:Review`. Only missed IDs are saved in the kit. Use `:qa!` to exit this dedicated session.

**60 sheets · 300 verified routes · 988 answer fields.** Checked with `NVIM v0.13.0-dev-713+g2e8c60cb38`. This build ships with `nostartofline`. Other versions or filetypes may change jump columns, word boundaries or screen geometry. [Build and verification notes](CONTEXT.md) · [Neovim motion help](https://neovim.io/doc/user/motion.html)
