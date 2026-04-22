#!/usr/bin/env python3
"""
Markdown to HTML Converter for Basic Web Blog
Converts markdown files to HTML compatible with very old browsers.

Supported elements:
- Headings (# through ######)
- Paragraphs (blank line separated)
- Text formatting: **bold**, *italic*, ++underline++
- Links: [text](url)
- Lists: unordered (-) and ordered (1.)
- Code blocks: ``` or 4-space indent
- Horizontal rules: ---, ***, ___

Usage:
    python md_to_html.py input.md -o output.html -t "Page Title"
    python md_to_html.py input.md  # defaults to same name with .html extension
"""

import re
import sys
import argparse
from pathlib import Path


class MarkdownToHTML:
    """Convert markdown to HTML compatible with old browsers."""
    
    def __init__(self, title="Page Title", back_link="../index.html"):
        self.title = title
        self.back_link = back_link
        self.html_parts = []
    
    def escape_html(self, text):
        """Escape HTML special characters."""
        replacements = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#39;'
        }
        for char, escape in replacements.items():
            text = text.replace(char, escape)
        return text
    
    def parse_inline_formatting(self, text):
        """
        Handle inline formatting: **bold**, *italic*, ++underline++
        Must be done in correct order to avoid conflicts.
        """
        # Escape HTML in text first
        text = self.escape_html(text)
        
        # Bold: **text** or __text__
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'__(.+?)__', r'<b>\1</b>', text)
        
        # Italic: *text* or _text_
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
        text = re.sub(r'_(.+?)_', r'<i>\1</i>', text)
        
        # Underline: ++text++
        text = re.sub(r'\+\+(.+?)\+\+', r'<u>\1</u>', text)
        
        # Links: [text](url)
        text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)
        
        return text
    
    def parse_blocks(self, markdown):
        """Parse markdown into blocks (paragraphs, lists, etc)."""
        lines = markdown.split('\n')
        blocks = []
        current_block = []
        block_type = None
        
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # Skip empty lines between blocks
            if not stripped:
                if current_block:
                    blocks.append({
                        'type': block_type,
                        'content': current_block
                    })
                    current_block = []
                    block_type = None
                i += 1
                continue
            
            # Headings: # Title
            if stripped.startswith('#'):
                if current_block:
                    blocks.append({'type': block_type, 'content': current_block})
                    current_block = []
                
                level = len(stripped) - len(stripped.lstrip('#'))
                title = stripped[level:].strip()
                blocks.append({'type': f'h{level}', 'content': title})
                block_type = None
                i += 1
                continue
            
            # Preformatted: starts with 4 spaces or backticks
            if stripped.startswith('```'):
                if current_block:
                    blocks.append({'type': block_type, 'content': current_block})
                    current_block = []
                
                pre_lines = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    pre_lines.append(lines[i])
                    i += 1
                i += 1  # Skip closing backticks
                blocks.append({'type': 'pre', 'content': '\n'.join(pre_lines)})
                block_type = None
                continue
            
            if line.startswith('    '):
                if current_block and block_type != 'pre':
                    blocks.append({'type': block_type, 'content': current_block})
                    current_block = []
                
                pre_lines = []
                while i < len(lines) and (lines[i].startswith('    ') or not lines[i].strip()):
                    if lines[i].strip():
                        pre_lines.append(lines[i][4:])  # Remove 4-space indent
                    i += 1
                if pre_lines:
                    blocks.append({'type': 'pre', 'content': '\n'.join(pre_lines)})
                block_type = None
                continue
            
            # Horizontal rule: ---, ***, ___
            if re.match(r'^(\-{3,}|\*{3,}|_{3,})$', stripped):
                if current_block:
                    blocks.append({'type': block_type, 'content': current_block})
                    current_block = []
                blocks.append({'type': 'hr', 'content': ''})
                block_type = None
                i += 1
                continue
            
            # Unordered lists: - or *
            if stripped.startswith(('- ', '* ')):
                if block_type != 'ul':
                    if current_block:
                        blocks.append({'type': block_type, 'content': current_block})
                    current_block = []
                    block_type = 'ul'
                
                item = stripped[2:].strip()
                current_block.append(item)
                i += 1
                continue
            
            # Ordered lists: 1. 2. etc
            if re.match(r'^\d+\.\s', stripped):
                if block_type != 'ol':
                    if current_block:
                        blocks.append({'type': block_type, 'content': current_block})
                    current_block = []
                    block_type = 'ol'
                
                item = re.sub(r'^\d+\.\s', '', stripped)
                current_block.append(item)
                i += 1
                continue
            
            # Regular paragraph
            if block_type != 'p':
                if current_block:
                    blocks.append({'type': block_type, 'content': current_block})
                current_block = []
                block_type = 'p'
            
            current_block.append(line)
            i += 1
        
        # Add remaining block
        if current_block:
            blocks.append({'type': block_type, 'content': current_block})
        
        return blocks
    
    def convert_block(self, block):
        """Convert a single block to HTML."""
        block_type = block['type']
        content = block['content']
        
        # Headings
        if block_type.startswith('h'):
            level = block_type[1]
            text = self.parse_inline_formatting(content)
            return f'        <h{level}>{text}</h{level}>'
        
        # Paragraph
        if block_type == 'p':
            para_text = ' '.join(content).strip()
            text = self.parse_inline_formatting(para_text)
            return f'        <p>\n            {text}\n        </p>'
        
        # Preformatted
        if block_type == 'pre':
            pre_text = self.escape_html(content)
            return f'        <pre>\n{pre_text}\n        </pre>'
        
        # Unordered list
        if block_type == 'ul':
            items = '\n'.join([
                f'            <li>{self.parse_inline_formatting(item)}</li>'
                for item in content
            ])
            return f'        <ul>\n{items}\n        </ul>'
        
        # Ordered list
        if block_type == 'ol':
            items = '\n'.join([
                f'            <li>{self.parse_inline_formatting(item)}</li>'
                for item in content
            ])
            return f'        <ol>\n{items}\n        </ol>'
        
        # Horizontal rule
        if block_type == 'hr':
            return '        <p>&nbsp;</p>'
        
        return ''
    
    def convert(self, markdown):
        """Convert markdown to HTML."""
        blocks = self.parse_blocks(markdown)
        
        html_content = []
        for block in blocks:
            html = self.convert_block(block)
            if html:
                html_content.append(html)
        
        # Add spacing between blocks
        body_html = '\n        <p>&nbsp;</p>\n'.join(html_content)
        
        # Build full HTML
        html = f'''<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<head>
    <title>{self.escape_html(self.title)}</title>
    <style>
        body {{ background-color: #000000; color: #ffffff; font-family: monospace; }}
        a {{ color: #C0C0C0; }}
    </style>
</head>
<body bgcolor="#000000" text="#ffffff" link="#C0C0C0" vlink="#C0C0C0">
    <tt>
        <h1>{self.escape_html(self.title)}</h1>
        <p>&nbsp;</p>

{body_html}

        <p>&nbsp;</p>
        <p><a href="{self.back_link}"><- Back to Home</a></p>
    </tt>
</body>
</html>'''
        
        return html


def main():
    parser = argparse.ArgumentParser(
        description='Convert Markdown to HTML for blog'
    )
    parser.add_argument('input_file', help='Input markdown file')
    parser.add_argument('-o', '--output', help='Output HTML file (default: same name with .html)')
    parser.add_argument('-t', '--title', help='Page title (default: filename)')
    parser.add_argument('-b', '--back-link', default='../index.html', 
                        help='Back to home link (default: ../index.html)')
    
    args = parser.parse_args()
    
    input_path = Path(args.input_file)
    
    if not input_path.exists():
        print(f"Error: {input_path} not found")
        sys.exit(1)
    
    # Read markdown
    with open(input_path, 'r', encoding='utf-8') as f:
        markdown = f.read()
    
    # Determine title
    title = args.title or input_path.stem.replace('_', ' ').title()
    
    # Determine output path
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.with_suffix('.html')
    
    # Convert
    converter = MarkdownToHTML(title=title, back_link=args.back_link)
    html = converter.convert(markdown)
    
    # Write output
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✓ Converted {input_path} -> {output_path}")
    print(f"  Title: {title}")


if __name__ == '__main__':
    main()
