import fs from 'fs';
import path from 'path';
import { execSync } from 'child_process';
import { marked } from 'marked';

const MD_PATH = 'C:/Users/prate/.gemini/antigravity/brain/2027ae3e-04fa-433a-b548-19586693976e/ISL_VIVA_PREPARATION_GUIDE.md';
const HTML_OUT_PATH = 'D:/CSE 471/ISL_VIVA_PREPARATION_GUIDE.html';
const PDF_OUT_PATH = 'D:/CSE 471/ISL_VIVA_PREPARATION_GUIDE.pdf';

const mdContent = fs.readFileSync(MD_PATH, 'utf-8');

// Convert markdown to HTML
const htmlBody = marked.parse(mdContent);

// Build complete standalone HTML document with KaTeX and print styling
const fullHtml = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>ISL Recognition & Speech System - Viva Defense Master Guide</title>
  <!-- KaTeX for math rendering -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js"
          onload="renderMathInElement(document.body, {delimiters: [{left: '$$', right: '$$', display: true}, {left: '$', right: '$', display: false}]});"></script>
  <style>
    @page {
      size: A4;
      margin: 18mm 16mm 18mm 16mm;
    }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 11pt;
      line-height: 1.6;
      color: #1e293b;
      background: #ffffff;
      margin: 0;
      padding: 0;
    }
    h1 {
      font-size: 22pt;
      color: #0f172a;
      border-bottom: 2px solid #0284c7;
      padding-bottom: 8px;
      margin-top: 0;
      margin-bottom: 12px;
      page-break-after: avoid;
    }
    h2 {
      font-size: 15pt;
      color: #0369a1;
      border-bottom: 1px solid #e2e8f0;
      padding-bottom: 6px;
      margin-top: 24px;
      margin-bottom: 10px;
      page-break-after: avoid;
    }
    h3 {
      font-size: 12pt;
      color: #0f172a;
      margin-top: 18px;
      margin-bottom: 6px;
      page-break-after: avoid;
    }
    h4 {
      font-size: 11pt;
      color: #334155;
      margin-top: 14px;
      margin-bottom: 4px;
      page-break-after: avoid;
    }
    p, li {
      color: #334155;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 16px 0;
      font-size: 9.5pt;
      page-break-inside: avoid;
    }
    th, td {
      border: 1px solid #cbd5e1;
      padding: 7px 10px;
      text-align: left;
    }
    th {
      background-color: #f1f5f9;
      color: #0f172a;
      font-weight: 700;
    }
    tr:nth-child(even) td {
      background-color: #f8fafc;
    }
    blockquote {
      border-left: 4px solid #0284c7;
      background: #f0f9ff;
      margin: 12px 0;
      padding: 10px 14px;
      border-radius: 0 8px 8px 0;
      color: #0c4a6e;
      page-break-inside: avoid;
    }
    blockquote p {
      margin: 4px 0;
      color: #0c4a6e;
    }
    code {
      font-family: Consolas, Monaco, "Courier New", Courier, monospace;
      font-size: 9pt;
      background: #f1f5f9;
      padding: 2px 5px;
      border-radius: 4px;
      color: #b91c1c;
      border: 1px solid #e2e8f0;
    }
    pre code {
      display: block;
      padding: 10px;
      overflow-x: auto;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      background: #f8fafc;
      color: #0f172a;
      font-size: 9pt;
      line-height: 1.45;
      page-break-inside: avoid;
    }
    ul, ol {
      padding-left: 22px;
      margin: 8px 0;
    }
    li {
      margin-bottom: 4px;
    }
    hr {
      border: 0;
      border-top: 1px solid #e2e8f0;
      margin: 20px 0;
    }
    .badge {
      display: inline-block;
      padding: 2px 8px;
      font-size: 9pt;
      font-weight: 600;
      border-radius: 12px;
      background: #e0f2fe;
      color: #0369a1;
      border: 1px solid #bae6fd;
    }
  </style>
</head>
<body>
  ${htmlBody}
</body>
</html>`;

fs.writeFileSync(HTML_OUT_PATH, fullHtml, 'utf-8');
console.log('[SUCCESS] HTML file written to:', HTML_OUT_PATH);

// Invoke Headless Chrome to generate pixel-perfect PDF
const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const cmd = `"${chromePath}" --headless --disable-gpu --print-to-pdf="${PDF_OUT_PATH}" --no-pdf-header-footer "${HTML_OUT_PATH}"`;

console.log('[INFO] Running Chrome headless PDF conversion...');
execSync(cmd);
console.log('[SUCCESS] PDF generated at:', PDF_OUT_PATH);
