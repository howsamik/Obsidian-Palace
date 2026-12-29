/* The page's side of MCP Apps: it says hello to the app, takes the card that the tool returned, draws it, and gives the person's answer to the chat. */
(function(){
var host=window.parent, last=0, open={}, root=document.getElementById("root"), size="";
function post(m){ m.jsonrpc="2.0"; host.postMessage(m,"*"); }
function ask(method,params){ return new Promise(function(yes,no){ var id=++last; open[id]=[yes,no]; post({id:id,method:method,params:params}); }); }
function tell(method,params){ post({method:method,params:params||{}}); }
function look(c){ if(c&&c.theme) document.documentElement.style.colorScheme=c.theme; }
function measure(){ var r=root.getBoundingClientRect(),k=Math.ceil(r.width)+"x"+Math.ceil(r.height); if(k!==size&&r.height){ size=k; tell("ui/notifications/size-changed",{width:Math.ceil(r.width),height:Math.ceil(r.height)}); } }
function show(r){ var h=r&&r.structuredContent&&r.structuredContent.html; if(!h||typeof h!=="string"){ root.textContent=((r&&r.content)||[]).map(function(c){ return c.text||""; }).join("\n"); root.style.cssText="white-space:pre-wrap;font:14px/1.5 system-ui,sans-serif;padding:8px"; return measure(); }
  root.innerHTML=h; var s=document.createElement("script"); s.textContent=document.getElementById("art").textContent; document.body.append(s); measure(); }
addEventListener("message",function(e){ var m=e.data; if(e.source!==host||!m||m.jsonrpc!=="2.0") return;
  if(m.method){ if(m.method==="ui/notifications/tool-result") show(m.params); else if(m.method==="ui/notifications/host-context-changed") look(m.params); if(m.id!==undefined) post({id:m.id,result:{}}); return; }
  var w=open[m.id]; if(w){ delete open[m.id]; m.error?w[1](m.error):w[0](m.result||{}); } });
/* what a button says goes to the chat as the person's message; where the app refuses it, the page offers it for copying */
window.palaceSend=function(s,hand){ ask("ui/message",{role:"user",content:[{type:"text",text:s}]}).then(function(r){ if(r.isError) hand(); },hand); };
addEventListener("click",function(e){ var a=e.composedPath().find(function(x){ return x.tagName==="A"&&/^https:/.test(x.href||""); }); if(a){ e.preventDefault(); ask("ui/open-link",{url:a.href}).catch(function(){}); } });
new ResizeObserver(measure).observe(root);
ask("ui/initialize",{protocolVersion:"2026-01-26",appInfo:{name:"Obsidian Palace",version:window.palaceVersion},appCapabilities:{}}).then(function(r){ look(r.hostContext); tell("ui/notifications/initialized"); measure(); },function(){});
})();
