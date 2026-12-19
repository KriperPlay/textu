# textu
<img width="150" height="150" alt="icon" src="https://github.com/user-attachments/assets/7a6d174c-4c4e-4ec3-a593-130036ac3ca3" />

[Русская версия](README.ru.md)

**textu** is a small command-line tool that renders a plain-text file as an image. The text is placed inside a dark, rounded "window" (like a code-editor screenshot), and every common English word is colored by its part of speech: pronouns, prepositions, conjunctions, auxiliary verbs, verbs, nouns, adjectives and adverbs each get their own color.

## Project structure

| File          | Purpose                                                                 |
|---------------|-------------------------------------------------------------------------|
| `textu.py`    | Main script: CLI, image layout, window drawing, word coloring.          |
| `themes.py`   | Color palette (`THEME`) and the word-to-color dictionary (`KEYWORDS`).  |
| `example.txt` | Sample English text to try the tool on.                                 |
| `GoogleSans.ttf` | Font file. **Not included**, you must put it next to the script.     |

## Requirements

- Python 3.8+
- Libraries: `Pillow`, `click`, `tqdm`
- A TrueType font named `GoogleSans.ttf` in the directory you run the script from (or change the `FONT` constant in `textu.py`).

```bash
pip install pillow click tqdm
```

## Usage

```bash
python textu.py FILE [-l LABEL] [-o OUTPUT]
```

| Argument / option      | Description                                                                 |
|------------------------|-----------------------------------------------------------------------------|
| `FILE`                 | Path to the text file to render (must exist, must not be a directory).      |
| `-l`, `--label TEXT`   | Caption drawn centered above the window. Default: empty.                    |
| `-o`, `--output PATH`  | Save the image to this path (e.g. `out.png`). Without it, the image is opened in the system image viewer. |

### Examples

```bash
# Render the sample and save it
python textu.py example.txt -o example.png

# Add a caption
python textu.py example.txt -l "Sample text" -o example.png

# Just preview it on screen
python textu.py example.txt
```

## How it works

1. `text_size()` reads the file and estimates the text block size: height = number of lines × `FONT_SIZE`, width = length of the longest line × `FONT_SIZE`.
2. A white canvas is created (`width*2` × `height*4 + 100` px). The font is loaded at `FONT_SIZE * 3` (60 px by default).
3. `draw_window()` centers a rounded rectangle (radius 16, color `THEME["window"]`) on the canvas and shifts the text origin inside it.
4. The label, if any, is drawn centered above the window in `THEME["label"]` color.
5. For each line, `draw_text()` splits it into words and whitespace (`re.split(r"(\s+)", ...)`), looks each word up in `themes.KEYWORDS`, and draws it in the matching color. Words not found are drawn in `THEME["text"]`. Lines are spaced 60 px apart.
6. The result is saved (`-o`) or shown on screen.

## Customization

### Colors and window (`themes.py`)

`THEME` keys:

| Key          | Meaning                                              | Default   |
|--------------|------------------------------------------------------|-----------|
| `window`     | Window fill color                                    | `#1e1e2e` |
| `text`       | Color of words not found in `KEYWORDS`               | `#FFFFFF` |
| `label`      | Color of the caption above the window                | `#6c7086` |
| `background` | Reserved for the canvas background  | `#FFFFFF` |

`KEYWORDS` is a dictionary `"word": "#rrggbb"`. Current groups (Catppuccin Mocha palette):

| Group                              | Color     |
|------------------------------------|-----------|
| Pronouns; adverbs, negation, quantifiers (`not`, `very`, `all`, ...) | `#f38ba8` |
| Articles and prepositions          | `#6c7086` |
| Conjunctions                       | `#cba6f7` |
| Auxiliary and modal verbs          | `#89b4fa` |
| Frequent verbs                     | `#a6e3a1` |
| Frequent nouns                     | `#f9e2af` |
| Frequent adjectives                | `#fab387` |

To color a new word, add a line such as `"cat": "#f9e2af",`. Other languages can be supported by providing another dictionary.

### Layout (`textu.py`)

- `FONT`, `FONT_SIZE`: font file and base size (the actual rendered size is `FONT_SIZE * 3`).
- `text_x`, `text_y`: inner padding of the text inside the window.
- Window and canvas proportions are set in `main()` and `draw_window()`.

## Known limitations

- Matching is **exact and case-sensitive**: `The`, `She`, or `dog.` (with punctuation attached) will not match `the`, `she`, `dog`. Such tokens are drawn in the default text color.
- Image size is estimated from character counts, not measured, so very long lines or unusual fonts may be clipped or leave extra space.
- The script uses module-level global state, so it renders one file per process run.
- `FILE` has a default of `""`, so omitting it produces a "path does not exist" error.
- The file is opened with the system default encoding; non-ASCII text may need `encoding="utf-8"` in `text_size()`.
