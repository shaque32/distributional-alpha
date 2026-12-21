// Usage: node make_pdf.js in.html out.pdf
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
await p.pdf({path:process.argv[3],format:'Letter',margin:{top:'18mm',bottom:'18mm',left:'17mm',right:'17mm'},displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#666"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'});await b.close()})()
