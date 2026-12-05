import{chromium}from'@playwright/test';import fs from'node:fs';import assert from'node:assert/strict';
const[url,out]=process.argv.slice(2);assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/?$/);if(!out)throw new Error('Output path required');
const browser=await chromium.launch({channel:'chrome',headless:true}),page=await browser.newPage({viewport:{width:1600,height:900}}),errors=[];
page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
const views=[];
try{
 await page.goto(url);await page.getByRole('heading',{name:'시장 변화',exact:true}).waitFor();assert.equal(await page.locator('nav button').count(),4);
 for(const name of['시장 변화','운임·통항 탐색','같은 상태 비교','예측 신뢰도']){await page.getByRole('navigation').getByRole('button',{name:new RegExp(name)}).click();await page.getByRole('heading',{name,exact:true}).waitFor();views.push(name);}
 assert.ok((await page.locator('.stat').first().innerText()).includes('14.349'));
 await page.goto(url+'/cross-review.html');await page.getByRole('heading',{name:'ABC·BC 교차분석 검토용 시안'}).waitFor();
 for(const name of['분기 비교','월별 비교','연간·정의','결론 구성안']){await page.getByRole('tab',{name}).click();views.push(name);}
 await page.getByRole('tab',{name:'연간·정의'}).click();assert.equal(await page.getByTestId('annual-cross-table').locator('tbody tr').count(),6);
 const d=await(await page.request.get(url+'/data/cross-analysis.json')).json();assert.deepEqual([d.datasets.quarterly.length,d.datasets.annual.length,d.datasets.monthly.length],[15,6,46]);assert.ok(d.sources.every(s=>!Object.hasOwn(s,'originalPath')));
 await page.waitForTimeout(150);assert.deepEqual(errors,[]);
 fs.writeFileSync(out,JSON.stringify({status:'PASS',url,views,annualRows:6,counts:'15/6/46',consoleErrors:errors,scope:'Extracted frozen build main4+review4 smoke; not full32-test suite'},null,2));console.log('Story extracted smoke PASS');
}finally{await browser.close();}
