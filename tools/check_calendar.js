// Test pure scheduling and download bindings in Node with a minimal DOM adapter.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync(__dirname+'/../follow/ride.html','utf8').split('<script>')[1].split('</script>')[0];
const storage=new Map();
const localStorage={getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)};
const clock=class extends Date{constructor(...a){super(...(a.length?a:[2027,0,5,12]))}};
function launch(){
 const els={},item=()=>({value:'',selectedIndex:0,style:{},children:[],append(x){this.children.push(x)},replaceChildren(){this.children=[]}});
 const document={getElementById:i=>els[i]??=item(),createElement:item};
 vm.runInNewContext(code,{Date:clock,document,localStorage});
 return els;
}
const e=launch();
e.goal.value='比赛变速';e.goal.selectedIndex=4;e.level.selectedIndex=2;e.start.value='2027-01-04';
e.level.onchange();assert.match(e.role.textContent,/波加查/);
e.confirm.onclick();assert.match(e.date.textContent,/2027-01-05/);
e.weeks.children[6].onclick();e.days.children[1].onclick();assert.match(e.name.textContent,/40\/20/);
assert.equal(e.downloads.children[0].download,'GY-plan-35-W07-D2.fit');
e.skip.onclick();assert.equal(e.downloads.children.length,0);
e.skip.onclick();e.done.onclick();assert.equal(e.done.textContent,'撤销完成');
e.today.onclick();assert.match(e.date.textContent,/2027-01-05/);
e.start.value='2027-01-05';e.confirm.onclick();assert.match(e.note.textContent,/请选择一个星期一/);
console.log('PASS calendar logic, selection, downloads and rest');
