#!/usr/bin/env python3
"""
Convert Markdown files to HTML.

Usage:
    python md_to_html.py <input.md> [output.html]
    python md_to_html.py <input.md> --output output.html
"""

import sys
import argparse
from pathlib import Path

try:
    import markdown
except ImportError:
    print("Error: 'markdown' package not found.")
    print("Install it with: pip install markdown")
    sys.exit(1)


def md_to_html(md_file: Path, output_file: Path = None, include_css: bool = True) -> str:
    """
    Convert a Markdown file to HTML.
    
    Args:
        md_file: Path to markdown file
        output_file: Optional path to save HTML output
        include_css: Whether to include basic CSS styling
    
    Returns:
        HTML string
    """
    if not md_file.exists():
        raise FileNotFoundError(f"Markdown file not found: {md_file}")
    
    # Read markdown
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Convert to HTML
    html_content = markdown.markdown(
        md_content,
        extensions=['tables', 'fenced_code', 'codehilite', 'toc', 'extra']
    )
    
    # Create full HTML document with optional CSS
    if include_css:
        css = """
<style>
    body {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
        line-height: 1.6;
        color: #333;
        max-width: 900px;
        margin: 0 auto;
        padding: 20px;
        background-color: #f9f9f9;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #2c3e50;
        margin-top: 24px;
        margin-bottom: 16px;
        font-weight: 600;
    }
    h1 { border-bottom: 2px solid #eee; padding-bottom: 10px; }
    h2 { border-bottom: 1px solid #eee; padding-bottom: 5px; }
    code {
        background-color: #f6f8fa;
        padding: 2px 6px;
        border-radius: 3px;
        font-family: 'Courier New', monospace;
        font-size: 0.9em;
    }
    pre {
        background-color: #f6f8fa;
        padding: 12px;
        border-radius: 6px;
        overflow-x: auto;
        border-left: 4px solid #0366d6;
    }
    pre code {
        background-color: transparent;
        padding: 0;
    }
    blockquote {
        border-left: 4px solid #ddd;
        margin: 0;
        padding-left: 16px;
        color: #666;
    }
    table {
        border-collapse: collapse;
        width: 100%;
        margin: 16px 0;
    }
    table th, table td {
        border: 1px solid #ddd;
        padding: 12px;
        text-align: left;
    }
    table th {
        background-color: #f6f8fa;
        font-weight: 600;
    }
    table tr:nth-child(even) {
        background-color: #f9f9f9;
    }
    a {
        color: #0366d6;
        text-decoration: none;
    }
    a:hover {
        text-decoration: underline;
    }
    img {
        max-width: 100%;
        height: auto;
        display: block;
        margin: 20px 0;
    }
    ul, ol {
        margin: 16px 0;
        padding-left: 2em;
    }
    li {
        margin: 8px 0;
    }
</style>
"""
    else:
        css = ""
    
    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{md_file.stem}</title>
    {css}
</head>
<body>
{html_content}
</body>
</html>
"""
    
    # Save to file if output path provided
    if output_file:
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(full_html)
        print(f"✓ Created: {output_file}")
    
    return full_html


def main():
    parser = argparse.ArgumentParser(
        description='Convert Markdown files to HTML',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Convert and save to same directory with .html extension
    python md_to_html.py BLOG_POST.md
    
    # Specify output file
    python md_to_html.py BLOG_POST.md output.html
    
    # Save to specific directory
    python md_to_html.py BLOG_POST.md --output ../html/blog.html
    
    # Convert without CSS styling
    python md_to_html.py BLOG_POST.md --no-css
        """
    )
    
    parser.add_argument('input', help='Input Markdown file')
    parser.add_argument(
        '-o', '--output',
        help='Output HTML file (default: replace .md with .html)'
    )
    parser.add_argument(
        '--no-css',
        action='store_true',
        help='Do not include CSS styling in HTML'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print HTML to console'
    )
    
    args = parser.parse_args()
    
    # Determine input and output paths
    input_path = Path(args.input)
    
    if args.output:
        output_path = Path(args.output)
    else:
        # Replace .md with .html
        output_path = input_path.with_suffix('.html')
    
    # Convert
    try:
        html = md_to_html(input_path, output_path, include_css=not args.no_css)
        
        if args.verbose:
            print("\n" + "="*60)
            print("Generated HTML:")
            print("="*60)
            print(html)
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
