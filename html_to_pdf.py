#!/usr/bin/env python3
"""
Convert HTML to PDF using pyhtml2pdf or weasyprint
"""

import subprocess
import sys
import os

def install_package(package_name):
    """Install a package using pip"""
    print(f"Installing {package_name}...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package_name, '-q'])
        print(f"✓ {package_name} installed")
        return True
    except:
        return False

def convert_html_to_pdf():
    """Convert HTML to PDF using available tools"""
    
    html_file = "SCREENSHOTS_FOR_PDF.html"
    pdf_file = "Traffic_Analyzer_Screenshots.pdf"
    
    if not os.path.exists(html_file):
        print(f"Error: {html_file} not found")
        return False
    
    # Try weasyprint first (most reliable)
    try:
        print("\n1️⃣ Trying weasyprint...")
        install_package('weasyprint')
        from weasyprint import HTML
        HTML(html_file).write_pdf(pdf_file)
        print(f"✅ Successfully created {pdf_file} (weasyprint)")
        return True
    except Exception as e:
        print(f"❌ weasyprint failed: {e}")
    
    # Try pyhtml2pdf
    try:
        print("\n2️⃣ Trying pyhtml2pdf...")
        install_package('pyhtml2pdf')
        from pyhtml2pdf import converter
        converter.convert(f'file:///{os.path.abspath(html_file)}', pdf_file)
        print(f"✅ Successfully created {pdf_file} (pyhtml2pdf)")
        return True
    except Exception as e:
        print(f"❌ pyhtml2pdf failed: {e}")
    
    # Try using wkhtmltopdf via subprocess
    try:
        print("\n3️⃣ Trying wkhtmltopdf...")
        subprocess.run(['wkhtmltopdf', html_file, pdf_file], check=True, capture_output=True)
        print(f"✅ Successfully created {pdf_file} (wkhtmltopdf)")
        return True
    except:
        print("❌ wkhtmltopdf not available")
    
    print("\n⚠️ No conversion tools available, but HTML file is ready!")
    print(f"To convert to PDF manually:")
    print(f"1. Open: {html_file}")
    print(f"2. Press Ctrl+P in your browser")
    print(f"3. Select 'Save as PDF'")
    print(f"4. Save as: {pdf_file}")
    return False

if __name__ == "__main__":
    print("=" * 60)
    print("HTML to PDF Converter")
    print("=" * 60)
    
    if convert_html_to_pdf():
        print("\n✅ PDF created successfully!")
        sys.exit(0)
    else:
        print("\n⚠️ HTML created but PDF conversion needs manual step")
        sys.exit(0)
