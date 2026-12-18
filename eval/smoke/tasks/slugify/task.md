# Fix `slugify`

`slugify()` in `textutils.py` is supposed to turn a title into a URL slug, but it produces broken output:

```python
>>> slugify("Hello,  World!")
'hello,--world!'
```

Expected `'hello-world'`.

A slug must:

- be lowercase
- contain only ASCII letters, digits and single hyphens between words
- treat every other character (spaces, punctuation, underscores) as a word separator
- have no leading or trailing hyphens
- turn accented letters into their plain form, e.g. `"Café Crème"` → `"cafe-creme"`

A title with no letters or digits gives an empty string. Keep the function name and signature.
