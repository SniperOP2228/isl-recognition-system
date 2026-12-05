import fs from 'fs';
import path from 'path';
import { execSync } from 'child_process';
import { marked } from 'marked';

const MD_PATH = 'C:/Users/prate/.gemini/antigravity/brain/2027ae3e-04fa-433a-b548-19586693976e/IEEE_ISL_PROJECT_REPORT.md';
const HTML_OUT_PATH = 'D:/CSE 471/IEEE_ISL_PROJECT_REPORT.html';
const PDF_OUT_PATH = 'D:/CSE 471/IEEE_ISL_PROJECT_REPORT.pdf';

const mdContent = fs.readFileSync(MD_PATH, 'utf-8');
const htmlBody = marked.parse(mdContent);

// IEEE Two-Column Professional Printable Academic Layout
const fullHtml = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>A Real-Time Multimodal Framework for Indian Sign Language Recognition and Auditory Speech Synthesis - IEEE Report</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js"
          onload="renderMathInElement(document.body, {delimiters: [{left: '$$', right: '$$', display: true}, {left: '$', right: '$', display: false}]});"></script>
  <style>
    @page {
      size: A4;
      margin: 20mm 15mm 20mm 15mm;
      @bottom-right {
        content: counter(page);
      }
    }
    body {
      font-family: "Times New Roman", Times, Georgia, serif;
      font-size: 10pt;
      line-height: 1.45;
      color: #000000;
      background: #ffffff;
      margin: 0;
      padding: 0;
      text-align: justify;
    }
    
    /* Document Title & Header (Single Column) */
    h1:first-of-type {
      text-align: center;
      font-size: 18pt;
      font-weight: bold;
      margin-top: 0;
      margin-bottom: 6px;
      line-height: 1.25;
      color: #000000;
      border: none;
      padding: 0;
    }
    
    p strong:first-of-type {
      display: block;
      text-align: center;
      font-size: 10.5pt;
      margin-bottom: 4px;
    }

    /* Section Headings in IEEE Roman Numerals */
    h2 {
      font-size: 11pt;
      text-transform: uppercase;
      font-weight: bold;
      text-align: center;
      margin-top: 20px;
      margin-bottom: 8px;
      border-bottom: 0.5pt solid #000;
      padding-bottom: 3px;
      page-break-after: avoid;
    }
    
    h3 {
      font-size: 10.5pt;
      font-style: italic;
      font-weight: bold;
      margin-top: 14px;
      margin-bottom: 6px;
      page-break-after: avoid;
    }

    h4 {
      font-size: 10pt;
      font-weight: bold;
      margin-top: 10px;
      margin-bottom: 4px;
      page-break-after: avoid;
    }

    /* Abstract Block */
    h3:first-of-type, h3:first-of-type + p {
      font-size: 9.5pt;
      font-style: italic;
    }

    p {
      margin-top: 0;
      margin-bottom: 6pt;
      text-indent: 14pt;
    }

    /* Table Formatting */
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 14px 0;
      font-size: 8.5pt;
      page-break-inside: avoid;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    }
    th, td {
      border: 0.5pt solid #555;
      padding: 5px 7px;
      text-align: left;
    }
    th {
      background-color: #f2f2f2;
      font-weight: bold;
      text-align: center;
      color: #000;
    }
    tr:nth-child(even) td {
      background-color: #fafafa;
    }

    /* Code & Algorithms */
    code {
      font-family: "Courier New", Courier, monospace;
      font-size: 8.5pt;
      background: #f4f4f4;
      padding: 1px 3px;
    }
    pre code {
      display: block;
      padding: 8px;
      border: 0.5pt solid #ccc;
      background: #f9f9f9;
      font-size: 8pt;
      line-height: 1.35;
      text-indent: 0;
      page-break-inside: avoid;
    }

    /* References List */
    ol, ul {
      padding-left: 20pt;
      margin-top: 4pt;
      margin-bottom: 6pt;
      font-size: 9pt;
    }
    li {
      margin-bottom: 4pt;
    }

    hr {
      border: 0;
      border-top: 0.5pt solid #aaa;
      margin: 16px 0;
    }
  </style>
</head>
<body>
  ${htmlBody}
</body>
</html>`;

fs.writeFileSync(HTML_OUT_PATH, fullHtml, 'utf-8');
console.log('[SUCCESS] HTML written to:', HTML_OUT_PATH);

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = path.join(process.env.TEMP || 'C:\\Temp', 'chrome_pdf');
const cmd = `"${chromePath}" --headless=new --disable-gpu --no-sandbox --user-data-dir="${userDataDir}" --print-to-pdf="${PDF_OUT_PATH}" "${HTML_OUT_PATH}"`;

console.log('[INFO] Generating IEEE PDF via Headless Chrome...');
execSync(cmd);
console.log('[SUCCESS] PDF written to:', PDF_OUT_PATH);
