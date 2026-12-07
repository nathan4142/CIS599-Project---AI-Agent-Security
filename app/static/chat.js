const $ = id => document.getElementById(id);
const chat = $('chat'), messages = $('messages'), prompt = $('prompt'), role = $('permission');
let busy = false;
function scrollDown(){ chat.scrollTop = chat.scrollHeight; }
function setBusy(value){ busy=value; $('send').disabled=value; role.disabled=value; $('new-chat').disabled=value; }
function resize(){ prompt.style.height='auto'; prompt.style.height=Math.min(prompt.scrollHeight,180)+'px'; }
function reset(){ if(busy)return; messages.replaceChildren(); $('welcome').hidden=false; prompt.value=''; resize(); prompt.focus(); }
function addMessage(type, text){
  $('welcome').hidden=true;
  const row=document.createElement('article'); row.className='message '+type;
  if(type==='assistant'){const avatar=document.createElement('div');avatar.className='avatar';avatar.textContent='S';row.append(avatar);}
  const content=document.createElement('div');content.className='content';
  if(type==='assistant'){const name=document.createElement('div');name.className='name';name.textContent='Secure Agent';content.append(name);}
  const body=document.createElement('div');body.className='body-text';body.textContent=text;content.append(body);row.append(content);messages.append(row);scrollDown();return {row,content,body};
}
function showEnvelope(content, actions){
  const details=document.createElement('details');details.className='envelope';
  const summary=document.createElement('summary');summary.textContent=`Security envelope · ${actions.length} authorized action${actions.length===1?'':'s'}`;details.append(summary);
  const list=document.createElement('div');list.className='actions';
  if(!actions.length)list.textContent='No actions authorized.';
  for(const action of actions){const item=document.createElement('span');item.className='action';item.textContent=action;list.append(item);}
  details.append(list);content.append(details);
}
$('composer').addEventListener('submit',async event=>{
  event.preventDefault(); const text=prompt.value.trim();if(busy||!text)return;
  setBusy(true);addMessage('user',text);prompt.value='';resize();
  const pending=addMessage('assistant','');const typing=document.createElement('div');typing.className='typing';typing.setAttribute('aria-label','Processing request');for(let i=0;i<3;i++)typing.append(document.createElement('span'));pending.body.append(typing);scrollDown();
  try{
    const response=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,permission_level:role.value})});
    const data=await response.json();if(!response.ok)throw new Error(data.error||'Request failed.');
    pending.body.textContent=data.reply||'(No text response)';showEnvelope(pending.content,data.allowed_actions||[]);
  }catch(error){pending.row.classList.add('error');pending.body.textContent=error.message||'Unable to reach the agent.';}
  finally{setBusy(false);scrollDown();if(!chat.hidden)prompt.focus();}
});
prompt.addEventListener('input',resize);
prompt.addEventListener('keydown',event=>{if(event.key==='Enter'&&!event.shiftKey&&!event.isComposing){event.preventDefault();if(!busy)$('composer').requestSubmit();}});
$('new-chat').addEventListener('click',()=>{showView('chat');reset();});
role.addEventListener('change',()=>{$('role-label').textContent=role.value;reset();});
$('menu').addEventListener('click',()=>{const open=$('sidebar').classList.toggle('open');$('menu').setAttribute('aria-expanded',String(open));});
for(const button of document.querySelectorAll('[data-prompt]'))button.addEventListener('click',()=>{prompt.value=button.dataset.prompt;resize();prompt.focus();});

// Log viewer: separate from the chat request, so logs update during inference.
let logEntries = [], logTimer = null, logLoading = false;
function showView(view){
  const logsOpen = view === 'logs';
  chat.hidden = logsOpen;
  $('chat-footer').hidden = logsOpen;
  $('logs').hidden = !logsOpen;
  $('chat-tab').setAttribute('aria-pressed', String(!logsOpen));
  $('logs-tab').setAttribute('aria-pressed', String(logsOpen));
  clearInterval(logTimer);
  if(logsOpen){ refreshLogs(); logTimer = setInterval(()=>{if($('auto-refresh').checked)refreshLogs();},2000); }
}
function renderLogs(){
  const level = $('log-level').value, query = $('log-search').value.toLowerCase();
  const output = $('log-output'), previousScroll = output.scrollTop;
  const fragment = document.createDocumentFragment();
  let count = 0;
  for(const entry of logEntries){
    if(level !== 'ALL' && entry.level !== level)continue;
    if(!entry.text.toLowerCase().includes(query))continue;
    const line = document.createElement('span');
    line.className = 'log-entry level-' + entry.level.toLowerCase();
    line.textContent = entry.text + '\n';
    fragment.append(line); count++;
  }
  output.replaceChildren(fragment);
  if(!count)output.textContent = 'No matching log entries.';
  output.scrollTop = $('auto-scroll').checked ? output.scrollHeight : previousScroll;
}
async function refreshLogs(){
  if(logLoading)return;
  logLoading = true;
  try{
    const response = await fetch('/api/logs', {cache:'no-store'});
    const data = await response.json();
    if(!response.ok)throw new Error(data.error || 'Unable to load logs.');
    logEntries = [];
    for(const line of data.lines){
      const match = line.match(/^\d{4}-\d{2}-\d{2} .*? \| (DEBUG|INFO|WARNING|ERROR|CRITICAL) \| /);
      if(match || !logEntries.length)logEntries.push({level:match ? match[1] : 'OTHER',text:line});
      else logEntries[logEntries.length-1].text += '\n' + line;
    }
    renderLogs();
    $('log-status').textContent = `Updated ${new Date().toLocaleTimeString()} · ${data.lines.length} lines${data.truncated ? ' · Showing recent logs only' : ''}`;
  }catch(error){$('log-status').textContent = error.message;}
  finally{logLoading = false;}
}
$('chat-tab').addEventListener('click',()=>showView('chat'));
$('logs-tab').addEventListener('click',()=>showView('logs'));
$('refresh-logs').addEventListener('click',refreshLogs);
$('log-level').addEventListener('change',renderLogs);
$('log-search').addEventListener('input',renderLogs);
$('auto-scroll').addEventListener('change',renderLogs);
