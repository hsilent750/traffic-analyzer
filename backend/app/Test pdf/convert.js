const puppeteer = require('puppeteer');
const path = require('path');
(async () => {
  try {
    const browser = await puppeteer.launch({args: ['--no-sandbox','--disable-setuid-sandbox']});
    const page = await browser.newPage();
    const filePath = path.resolve(__dirname, 'Traffic_Analyzer_Test_Plan.html');
    const fileUrl = 'file://' + filePath;
    await page.goto(fileUrl, { waitUntil: 'networkidle0' });

    await page.pdf({
      path: path.resolve(__dirname, 'Traffic_Analyzer_Test_Plan.pdf'),
      format: 'A4',
      printBackground: true,
      margin: { top: '15mm', bottom: '15mm', left: '15mm', right: '15mm' }
    });

    await browser.close();
    console.log('PDF generated successfully');
  } catch (err) {
    console.error('Error generating PDF:', err);
    process.exit(1);
  }
})();
