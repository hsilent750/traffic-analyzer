#!/usr/bin/env python3
"""
Convert IMPLEMENTATION_PLAN.md to PDF
"""

import subprocess
import sys
import os
import re

def markdown_to_html(md_text):
    """Convert markdown to HTML with proper formatting"""
    
    html = md_text
    
    # Escape HTML special chars first (but preserve code blocks)
    html = html.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    html = html.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    
    # Headers (must be before emphasis to avoid conflicts)
    html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^#### (.*?)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
    html = re.sub(r'^##### (.*?)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
    
    # Code blocks (triple backticks)
    def code_block_replace(m):
        lang = m.group(1).strip() or 'text'
        code = m.group(2)
        # Escape HTML in code
        code = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return f'<pre><code class="language-{lang}">{code}</code></pre>'
    
    html = re.sub(r'```(.*?)\n(.*?)\n```', code_block_replace, html, flags=re.DOTALL)
    
    # Inline code (backticks)
    html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)
    
    # Bold (** or __)
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'__(.+?)__', r'<strong>\1</strong>', html)
    
    # Italic (* or _)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    html = re.sub(r'_(.+?)_', r'<em>\1</em>', html)
    
    # Links
    html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', html)
    
    # Horizontal rules
    html = re.sub(r'^---+$', '<hr>', html, flags=re.MULTILINE)
    html = re.sub(r'^\*\*\*+$', '<hr>', html, flags=re.MULTILINE)
    
    # Unordered lists
    html = re.sub(r'^\* (.+?)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    html = re.sub(r'^\- (.+?)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    html = re.sub(r'(<li>.*?</li>)', lambda m: '<ul>' + m.group(1) + '</ul>' if not m.group(1).startswith('<ul>') else m.group(1), html, flags=re.DOTALL)
    
    # Tables (simple version)
    def convert_table(match):
        rows = match.group(0).strip().split('\n')
        html_table = '<table>'
        for i, row in enumerate(rows):
            if i == 1:  # Skip separator row
                continue
            cells = row.split('|')[1:-1]  # Remove first and last empty cells
            if i == 0:
                html_table += '<thead><tr>'
                for cell in cells:
                    html_table += f'<th>{cell.strip()}</th>'
                html_table += '</tr></thead><tbody>'
            else:
                html_table += '<tr>'
                for cell in cells:
                    html_table += f'<td>{cell.strip()}</td>'
                html_table += '</tr>'
        html_table += '</tbody></table>'
        return html_table
    
    html = re.sub(r'^\|.*\|$\n(^\|.*\|$\n)+', convert_table, html, flags=re.MULTILINE)
    
    # Paragraphs (double newline)
    html = re.sub(r'\n\n+', '</p><p>', html)
    html = f'<p>{html}</p>'
    
    # Clean up empty paragraphs
    html = re.sub(r'<p>\s*</p>', '', html)
    html = re.sub(r'<p>(<h[1-6])', r'\1', html)
    html = re.sub(r'(</h[1-6]>)</p>', r'\1', html)
    html = re.sub(r'<p>(<pre>)', r'\1', html)
    html = re.sub(r'(</pre>)</p>', r'\1', html)
    html = re.sub(r'<p>(<ul>)', r'\1', html)
    html = re.sub(r'(</ul>)</p>', r'\1', html)
    html = re.sub(r'<p>(<table>)', r'\1', html)
    html = re.sub(r'(</table>)</p>', r'\1', html)
    html = re.sub(r'<p>(<hr)', r'\1', html)
    html = re.sub(r'(<hr>)</p>', r'\1', html)
    
    return html

def convert_to_pdf():
    """Convert IMPLEMENTATION_PLAN.md to PDF"""
    
    md_file = "IMPLEMENTATION_PLAN.md"
    html_file = "IMPLEMENTATION_PLAN.html"
    pdf_file = "IMPLEMENTATION_PLAN.pdf"
    
    if not os.path.exists(md_file):
        print(f"❌ Error: {md_file} not found!")
        return False
    
    print(f"📖 Reading {md_file}...")
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    print("🔄 Converting markdown to HTML...")
    html_body = markdown_to_html(md_content)
    
    print("✏️  Creating HTML file...")
    html_full = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Traffic Analyzer - Implementation Plan</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: white;
            padding: 40px 20px;
        }}
        
        @media print {{
            body {{
                padding: 20px;
            }}
        }}
        
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 15px;
            margin-bottom: 20px;
            font-size: 28px;
            page-break-after: avoid;
        }}
        
        h2 {{
            color: #34495e;
            border-left: 5px solid #3498db;
            padding-left: 15px;
            margin-top: 30px;
            margin-bottom: 15px;
            font-size: 22px;
            page-break-after: avoid;
        }}
        
        h3 {{
            color: #555;
            margin-top: 20px;
            margin-bottom: 10px;
            font-size: 18px;
            page-break-after: avoid;
        }}
        
        h4, h5 {{
            color: #666;
            margin-top: 15px;
            margin-bottom: 8px;
            page-break-after: avoid;
        }}
        
        p {{
            margin-bottom: 15px;
            text-align: justify;
        }}
        
        code {{
            background: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            color: #e74c3c;
            font-size: 0.9em;
        }}
        
        pre {{
            background: #2c3e50;
            color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            line-height: 1.4;
            font-family: 'Courier New', monospace;
            font-size: 11px;
            margin: 15px 0;
            page-break-inside: avoid;
        }}
        
        pre code {{
            background: none;
            color: inherit;
            padding: 0;
        }}
        
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
            page-break-inside: avoid;
        }}
        
        th {{
            background: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            border: 1px solid #ddd;
            padding: 10px;
        }}
        
        tr:nth-child(even) {{
            background: #f9f9f9;
        }}
        
        tr:hover {{
            background: #f0f0f0;
        }}
        
        ul, ol {{
            margin: 15px 0 15px 30px;
        }}
        
        li {{
            margin-bottom: 8px;
        }}
        
        li > ul, li > ol {{
            margin-top: 8px;
        }}
        
        hr {{
            border: none;
            border-top: 2px solid #ddd;
            margin: 30px 0;
            page-break-after: avoid;
        }}
        
        a {{
            color: #3498db;
            text-decoration: none;
        }}
        
        a:hover {{
            text-decoration: underline;
        }}
        
        blockquote {{
            border-left: 4px solid #3498db;
            padding-left: 15px;
            margin-left: 0;
            margin-bottom: 15px;
            color: #666;
            font-style: italic;
        }}
        
        strong {{
            color: #2c3e50;
            font-weight: 600;
        }}
        
        em {{
            font-style: italic;
            color: #555;
        }}
        
        .page-break {{
            page-break-after: always;
        }}
        
        /* Ensure code blocks don't break */
        pre {{
            page-break-inside: avoid;
        }}
        
        /* Table styling */
        table code {{
            background: none;
            color: #e74c3c;
            padding: 0;
        }}
        
        /* Diagram code blocks */
        .diagram {{
            background: #f5f5f5;
            border: 1px solid #ddd;
            padding: 15px;
            margin: 15px 0;
            font-family: 'Courier New', monospace;
            font-size: 11px;
            overflow-x: auto;
        }}
        
        @media print {{
            h1 {{
                page-break-before: always;
            }}
            
            h1:first-of-type {{
                page-break-before: avoid;
            }}
            
            pre {{
                background: #f5f5f5;
                color: #333;
                border: 1px solid #ddd;
            }}
            
            a {{
                color: #0066cc;
            }}
        }}
    </style>
</head>
<body>

{html_body}

<hr>
<p style="text-align: center; color: #999; font-size: 12px; margin-top: 40px;">
    Generated: February 24, 2026 | Traffic Analyzer - KCA FYP Project
</p>

</body>
</html>"""
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html_full)
    
    print(f"✅ Created {html_file}")
    
    # Try to convert to PDF
    try:
        print("📦 Installing weasyprint...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'weasyprint', '-q'], 
                      capture_output=True, timeout=60)
        
        print("🔄 Converting to PDF using weasyprint...")
        from weasyprint import HTML
        HTML(html_file).write_pdf(pdf_file)
        
        file_size = os.path.getsize(pdf_file) / 1024
        print(f"✅ Successfully created {pdf_file} ({file_size:.1f} KB)")
        return True
        
    except Exception as e:
        print(f"⚠️  Weasyprint conversion failed: {e}")
        print(f"\n📄 HTML file created: {html_file}")
        print("To convert to PDF manually:")
        print("1. Open the HTML file in your browser")
        print("2. Press Ctrl+P (Print)")
        print("3. Select 'Save as PDF'")
        print("4. Name it 'IMPLEMENTATION_PLAN.pdf'")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("📋 Convert IMPLEMENTATION_PLAN.md to PDF")
    print("=" * 60)
    print()
    
    if convert_to_pdf():
        print("\n✅ PDF conversion complete!")
        sys.exit(0)
    else:
        print("\n✅ HTML created. Manual PDF conversion available.")
        sys.exit(0)
