#!/usr/bin/env python3
"""
PDF Generator for Odoo Dashboard Documentation
This script converts the Markdown documentation to a professional PDF
"""

import markdown
import pdfkit
from pathlib import Path
import os

def generate_pdf():
    """Generate PDF from Markdown documentation"""
    
    # Read the markdown file
    md_file = Path("/home/admin1/odoo/Odoo_Dashboard_Development_Guide.md")
    
    if not md_file.exists():
        print("Markdown file not found!")
        return
    
    # Read markdown content
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Convert markdown to HTML
    html_content = markdown.markdown(
        md_content,
        extensions=[
            'markdown.extensions.codehilite',
            'markdown.extensions.toc',
            'markdown.extensions.tables',
            'markdown.extensions.fenced_code'
        ]
    )
    
    # Create a complete HTML document with styling
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Odoo Dashboard Development & Role-Based Login Redirects</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
            }}
            
            h1 {{
                color: #2c3e50;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
                margin-top: 30px;
                page-break-before: always;
            }}
            
            h1:first-child {{
                page-break-before: avoid;
                margin-top: 0;
            }}
            
            h2 {{
                color: #34495e;
                border-bottom: 2px solid #ecf0f1;
                padding-bottom: 5px;
                margin-top: 25px;
            }}
            
            h3 {{
                color: #34495e;
                margin-top: 20px;
            }}
            
            h4 {{
                color: #7f8c8d;
                margin-top: 15px;
            }}
            
            code {{
                background-color: #f8f9fa;
                padding: 2px 4px;
                border-radius: 3px;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                color: #e74c3c;
            }}
            
            pre {{
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 5px;
                padding: 15px;
                overflow-x: auto;
                margin: 15px 0;
                page-break-inside: avoid;
            }}
            
            pre code {{
                background-color: transparent;
                padding: 0;
                color: #333;
            }}
            
            table {{
                border-collapse: collapse;
                width: 100%;
                margin: 15px 0;
                font-size: 0.9em;
            }}
            
            table, th, td {{
                border: 1px solid #ddd;
            }}
            
            th, td {{
                padding: 8px 12px;
                text-align: left;
            }}
            
            th {{
                background-color: #f8f9fa;
                font-weight: 600;
                color: #2c3e50;
            }}
            
            tr:nth-child(even) {{
                background-color: #f9f9f9;
            }}
            
            blockquote {{
                border-left: 4px solid #3498db;
                padding-left: 20px;
                margin-left: 0;
                font-style: italic;
                color: #7f8c8d;
            }}
            
            ul, ol {{
                padding-left: 30px;
            }}
            
            li {{
                margin-bottom: 5px;
            }}
            
            a {{
                color: #3498db;
                text-decoration: none;
            }}
            
            a:hover {{
                text-decoration: underline;
            }}
            
            .toc {{
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 5px;
                padding: 20px;
                margin: 20px 0;
            }}
            
            .toc h2 {{
                margin-top: 0;
                color: #2c3e50;
            }}
            
            .page-break {{
                page-break-after: always;
            }}
            
            .no-break {{
                page-break-inside: avoid;
            }}
            
            @media print {{
                body {{
                    font-size: 12pt;
                }}
                
                h1 {{
                    font-size: 18pt;
                }}
                
                h2 {{
                    font-size: 16pt;
                }}
                
                h3 {{
                    font-size: 14pt;
                }}
                
                pre, code {{
                    font-size: 10pt;
                }}
            }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    
    # Save HTML file
    html_file = Path("/home/admin1/odoo/Odoo_Dashboard_Development_Guide.html")
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    # PDF options
    options = {
        'page-size': 'A4',
        'margin-top': '0.75in',
        'margin-right': '0.75in',
        'margin-bottom': '0.75in',
        'margin-left': '0.75in',
        'encoding': "UTF-8",
        'no-outline': None,
        'enable-local-file-access': None,
        'print-media-type': None,
        'disable-smart-shrinking': None,
    }
    
    # Generate PDF
    pdf_file = Path("/home/admin1/odoo/Odoo_Dashboard_Development_Guide.pdf")
    
    try:
        pdfkit.from_file(str(html_file), str(pdf_file), options=options)
        print(f"✅ PDF generated successfully: {pdf_file}")
        
        # Clean up HTML file
        html_file.unlink()
        print("✅ Temporary HTML file cleaned up")
        
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        print("Note: Make sure wkhtmltopdf is installed on your system")
        print("Install with: sudo apt-get install wkhtmltopdf")

if __name__ == "__main__":
    generate_pdf()