# Markdown Format Guide

How to write Markdown that converts cleanly to HTML using `md_to_html.py`.

This converter uses HTML 4.01 tags for maximum browser compatibility, including very old browsers. No semantic tags—just clean, fail-safe HTML that works everywhere.

### Headings

Use `#` for headings (h1-h6):

```markdown
# Heading 1
## Heading 2
### Heading 3
#### Heading 4
##### Heading 5
###### Heading 6
```

Note: The script automatically uses your title as the h1, so start with h2 or h3 for content.

### Paragraphs

Separate paragraphs with blank lines:

```markdown
This is paragraph one.

This is paragraph two.

This is paragraph three.
```

### Text Formatting

Simple inline formatting:

```markdown
**bold text** or __bold text__

*italic text* or _italic text_

++underlined text++
```

### Links

```markdown
[Link text](https://example.com)

[Back to home](../index.html)
```

### Lists - Unordered

Use `-` or `*`:

```markdown
- First item
- Second item
- Third item

* Can also use asterisks
* Like this
```

### Lists - Ordered

Use numbers with period:

```markdown
1. First step
2. Second step
3. Third step
```

### Preformatted Text (Code Blocks)

Use triple backticks or indent with 4 spaces:

```markdown
```
This is code or preformatted text.
  It preserves spacing
    And indentation
```
```

Or indent with 4 spaces:

```markdown
    This is preformatted
    With 4 spaces indent
    Useful for ASCII art
```

Example ASCII art:

```markdown
    ~~~~~~~~~~~
    | My Box  |
    ~~~~~~~~~~~
```

### Horizontal Rules / Separators

Use three or more dashes, asterisks, or underscores on a line:

```markdown
---

***

___
```

These convert to spacing (`<p>&nbsp;</p>`) to fit the blog style.

## Complete Example

```markdown
## How to Code Better

This is an introduction paragraph with **bold** and *italic* text, plus ++underlined++ words.

### Key Principles

- Write clean code
- Test often
- Document your work
- Never ignore ++important++ warnings

### Step by Step Process

1. Plan your approach
2. Write the first draft
3. Refactor ruthlessly
4. Test edge cases

### Example Code

```
function doThing() {
    // Code goes here
    return result;
}
```

Here's a [link to documentation](https://example.com).

---

### Resources

- [Thing One](https://example.com/1)
- [Thing Two](https://example.com/2)
```

## Important Notes

### Special Characters

- Angle brackets `<` and `>` are automatically escaped
- Ampersands `&` are escaped to `&amp;`
- Other HTML entities are safe

### Formatting Conflicts

The parser handles formatting in this order:
1. **Bold** (`**text**`)
2. **Italic** (`*text*`)
3. **Underline** (`++text++`)
4. **Links** (`[text](url)`)

You can combine them: `**bold with *italic* inside**`

### Blank Lines Matter

- Blank lines separate different blocks
- Consecutive list items must not have blank lines between them
- Blank lines end lists/preformatted blocks

### File Organization

Recommended structure:
```
posts/
  blog_post_4.22.26.md     -> blog_post_4.22.26.html
  another_post_4.23.26.md  -> another_post_4.23.26.html
pages/
  about.md                 -> about.html
```

Use `-b "../../index.html"` for deeper nesting if needed.

## Adding New Elements (For Developers)

The converter is designed to be extensible. To add new markdown elements:

1. Add parsing logic in `parse_blocks()` method
2. Add conversion logic in `convert_block()` method
3. Document in this guide

Example: To add blockquotes:
```python
# In parse_blocks():
if stripped.startswith('> '):
    # Handle blockquote

# In convert_block():
if block_type == 'blockquote':
    # Convert to <blockquote>
```

## Troubleshooting

**Q: My formatting isn't working**
- Check for blank lines (they separate blocks)
- Make sure you're using matching delimiters (`**bold**`, not `**bold*`)

**Q: HTML entities showing up in output**
- Don't escape them yourself, the converter does it automatically
- Just write `<` and the converter handles it

**Q: Title not showing correctly**
- Use `-t "Your Title"` flag or rename your file
- Underscores/dashes in filenames become spaces in auto-titles

**Q: Back link wrong path**
- Use `-b` flag: `-b "../../index.html"` for nested paths
- Default is `../index.html` (one level up)
