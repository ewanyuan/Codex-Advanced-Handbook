import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const html=fs.readFileSync(process.argv[2],'utf8');
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
class El {
 constructor(tag='div'){this.tag=tag;this.children=[];this.value='';this.textContent='';this.className=''}
 append(...e){this.children.push(...e)}
 replaceChildren(){this.children=[]}
}
const ids=['name','owner','date','budget','status','rows','search','count','form','reset','save'];
const els=Object.fromEntries(ids.map(id=>[id,new El()]));
els.form.reset=()=>['name','owner','date','budget'].forEach(k=>els[k].value='');
vm.runInNewContext(source,{document:{getElementById:id=>els[id],createElement:t=>new El(t)}});
let check=()=>els.form.onsubmit({preventDefault(){}});
function input(name='门店商品展示改造',owner='张明',date='2027-01-15',budget='12000'){Object.assign(els.name,{value:name});Object.assign(els.owner,{value:owner});Object.assign(els.date,{value:date});Object.assign(els.budget,{value:budget})}
input();assert.equal(els.count.textContent,'0 条记录');console.log('预填不提交仍为0：PASS');
check();assert.equal(els.count.textContent,'1 条记录');assert.equal(els.status.textContent,'已保存测试记录');console.log('保存：PASS');
els.rows.children[0].children[4].children[0].onclick();els.budget.value='13000';check();assert.equal(els.rows.children[0].children[3].textContent,'13000');assert.equal(els.count.textContent,'1 条记录');console.log('编辑：PASS');
els.search.value='不存在的项目';els.search.oninput();assert.match(els.count.textContent,/未找到匹配记录/);console.log('搜索：PASS');
els.search.value='';els.search.oninput();els.rows.children[0].children[4].children[2].onclick();assert.equal(els.count.textContent,'0 条记录');console.log('删除：PASS');
input('门店商品展示改造','');check();assert.equal(els.status.className,'error');assert.equal(els.count.textContent,'0 条记录');console.log('必填字段：PASS');
console.log('注：Node执行实际网页JavaScript及表单事件（轻量模拟DOM），不等同真实浏览器截图或Codex操作。')
