#!/usr/bin/env python3
"""
Convert SCREENSHOTS_FOR_PDF.md to PDF using built-in libraries
"""

import os
import subprocess
import sys

def convert_with_chrome():
    """Convert markdown to PDF using Chrome headless"""
    input_file = "SCREENSHOTS_FOR_PDF.md"
    output_file = "Traffic_Analyzer_Screenshots.pdf"
    
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found!")
        return False
    
    try:
        # First, create an HTML version
        html_file = "SCREENSHOTS_FOR_PDF.html"
        
        # Read markdown
        with open(input_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Create HTML with basic styling
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Traffic Analyzer - Screenshots & Code</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background: white;
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            color: #2c3e50;
            margin-top: 20px;
            margin-bottom: 10px;
        }}
        
        h1 {{
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            font-size: 28px;
        }}
        
        h2 {{
            border-left: 5px solid #3498db;
            padding-left: 10px;
            font-size: 22px;
        }}
        
        h3 {{
            font-size: 18px;
            color: #34495e;
        }}
        
        code {{
            background: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            color: #e74c3c;
        }}
        
        pre {{
            background: #2c3e50;
            color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            line-height: 1.4;
            font-family: 'Courier New', monospace;
            font-size: 12px;
        }}
        
        pre code {{
            background: none;
            color: inherit;
            padding: 0;
        }}
        
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
        }}
        
        th, td {{
            border: 1px solid #ddd;
            padding: 10px;
            text-align: left;
        }}
        
        th {{
            background: #3498db;
            color: white;
        }}
        
        tr:nth-child(even) {{
            background: #f9f9f9;
        }}
        
        blockquote {{
            border-left: 4px solid #3498db;
            padding-left: 15px;
            margin-left: 0;
            color: #666;
            font-style: italic;
        }}
        
        strong {{
            color: #2c3e50;
            font-weight: 600;
        }}
        
        a {{
            color: #3498db;
            text-decoration: none;
        }}
        
        a:hover {{
            text-decoration: underline;
        }}
        
        ul, ol {{
            margin: 10px 0;
            padding-left: 30px;
        }}
        
        li {{
            margin: 5px 0;
        }}
        
        .page-break {{
            page-break-after: always;
        }}
        
        @media print {{
            body {{
                padding: 0;
                margin: 0;
            }}
            h1 {{
                page-break-after: avoid;
            }}
            h2 {{
                page-break-after: avoid;
            }}
            pre {{
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
<h1>📸 Traffic Analyzer - Screenshots & Code Reference</h1>
<p><em>Complete implementation guide with code snippets and UI documentation</em></p>
<p><strong>Created:</strong> February 24, 2026</p>

{convert_markdown_to_html(md_content)}

</body>
</html>"""
        
        # Write HTML file
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✓ Created {html_file}")
        
        # Use Chrome to print to PDF
        try:
            cmd = [
                "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                "--headless",
                "--disable-gpu",
                f"--print-to-pdf={output_file}",
                html_file
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✓ Successfully created {output_file} using Chrome!")
            return True
        except FileNotFoundError:
            print("Chrome not found, trying alternative method...")
            return False
        except subprocess.CalledProcessError as e:
            print(f"Chrome conversion failed: {e}")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

def convert_markdown_to_html(md_text):
    """Simple markdown to HTML converter"""
    import re
    
    html = md_text
    
    # Headers
    html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^#### (.*?)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
    
    # Code blocks
    html = re.sub(r'```(.*?)\n(.*?)\n```', lambda m: f'<pre><code class="language-{m.group(1)}">{m.group(2)}</code></pre>', 
                  html, flags=re.DOTALL)
    html = re.sub(r'```\n(.*?)\n```', r'<pre><code>\1</code></pre>', html, flags=re.DOTALL)
    
    # Inline code
    html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)
    
    # Bold
    html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'__(.*?)__', r'<strong>\1</strong>', html)
    
    # Italic
    html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
    html = re.sub(r'_(.*?)_', r'<em>\1</em>', html)
    
    # Links
    html = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', html)
    
    # Line breaks
    html = re.sub(r'\n\n+', '</p><p>', html)
    html = f'<p>{html}</p>'
    
    return html

def simple_html_to_pdf():
    """Fallback: create a simple HTML and save as printable"""
    print("\nCreating printable HTML version...")
    
    try:
        with open("SCREENSHOTS_FOR_PDF.md", 'r', encoding='utf-8') as f:
            content = f.read()
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Traffic Analyzer Screenshots</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        pre {{ background: #f5f5f5; padding: 15px; overflow-x: auto; }}
        code {{ background: #f5f5f5; padding: 2px 5px; }}
    </style>
</head>
<body>
<h1>Traffic Analyzer - Screenshots & Code Guide</h1>
<p><em>Complete implementation documentation with code examples</em></p>
{content}
</body>
</html>"""
        
        with open("Traffic_Analyzer_Screenshots.html", 'w', encoding='utf-8') as f:
            f.write(html)
        
        print("✓ Created Traffic_Analyzer_Screenshots.html")
        print("\nTo convert to PDF:")
        print("1. Open the HTML file in Chrome")
        print("2. Press Ctrl+P")
        print("3. Click 'Save as PDF'")
        print("4. Save as 'Traffic_Analyzer_Screenshots.pdf'")
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Traffic Analyzer - PDF Converter")
    print("=" * 60)
    
    # Try Chrome first
    if convert_with_chrome():
        print("\n✅ PDF conversion successful!")
        sys.exit(0)
    
    # Fallback to HTML
    print("\nChrome method failed, creating HTML version...")
    if simple_html_to_pdf():
        print("\n✅ HTML file created for manual PDF conversion!")
        sys.exit(0)
    else:
        print("\n❌ Conversion failed")
        sys.exit(1)
