# Implement `wrap`

Implement `wrap(text, width)` in `wrap.py`. It returns a list of lines, each at most `width` characters long. Don't use the `textwrap` module.

Rules:

- Words are separated by any whitespace. Lines join words with single spaces and have no leading or trailing spaces.
- Fill lines greedily: put as many words on a line as fit.
- A word longer than `width` starts on a new line and is cut into pieces of `width` characters. More words may follow its last piece on the same line if they fit.
- Paragraphs are separated by a blank line (two or more line breaks, possibly with spaces between). Put one empty string `""` between the lines of consecutive paragraphs.
- Text with no words gives `[]`.
- Raise `ValueError` if `width` is less than 1.

Keep the function name and signature.
