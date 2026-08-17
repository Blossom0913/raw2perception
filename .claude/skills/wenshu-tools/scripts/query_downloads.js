#!/usr/bin/env node
"use strict";var C=(e,r)=>()=>(r||e((r={exports:{}}).exports,r),r.exports);var L=C((Be,D)=>{"use strict";var Ee=require("https"),Se=require("net"),A=require("crypto"),{EventEmitter:xe}=require("events"),x=[17359,36892],B="127.0.0.1",G="/stable/",J="1100",M="10000",U=5e3,z=5e3,K=3e4;function Y(){return A.randomBytes(16).toString("base64")}function V(e){let r=[],t=0;for(;t<e.length&&!(t+2>e.length);){let s=e[t],c=e[t+1],n=s&15,o=(c&128)!==0,i=c&127,a=2;if(i===126){if(t+4>e.length)break;i=e.readUInt16BE(t+2),a=4}else if(i===127){if(t+10>e.length)break;i=e.readUInt32BE(t+6),a=10}if(o&&(a+=4),t+a+i>e.length)break;let f;if(o){let h=e.slice(t+a-4,t+a),m=e.slice(t+a,t+a+i);f=Buffer.alloc(i);for(let u=0;u<i;u++)f[u]=m[u]^h[u%4]}else f=e.slice(t+a,t+a+i);r.push({opcode:n,payload:f}),t+=a+i}return{frames:r,remaining:e.slice(t)}}function q(e,r){let t=Buffer.alloc(e.length);for(let s=0;s<e.length;s++)t[s]=e[s]^r[s%4];return t}function X(e){let r=Buffer.from(e,"utf8"),t=r.length,s=A.randomBytes(4),c=q(r,s),n;return t<126?(n=Buffer.alloc(2),n[0]=129,n[1]=128|t):t<65536?(n=Buffer.alloc(4),n[0]=129,n[1]=254,n.writeUInt16BE(t,2)):(n=Buffer.alloc(10),n[0]=129,n[1]=255,n.writeUInt32BE(0,2),n.writeUInt32BE(t,6)),Buffer.concat([n,s,c])}function Z(e){let r=e&&e.length>0?e:Buffer.alloc(0),t=r.length,s=A.randomBytes(4),c=q(r,s),n=Buffer.alloc(2);return n[0]=138,n[1]=128|t,Buffer.concat([n,s,c])}function Q(){let e=A.randomBytes(4);return Buffer.from([136,128,e[0],e[1],e[2],e[3]])}function ee(e,r={}){let{connectTimeoutMs:t=U}=r;return new Promise((s,c)=>{let n=require("tls"),o=Y(),i=!1,a=null,f=Buffer.alloc(0),h=!1,m=d=>{if(!i){i=!0,a&&clearTimeout(a);try{u.destroy()}catch{}c(d)}},u=n.connect({host:B,port:e,rejectUnauthorized:!1,servername:"127.0.0.1"},()=>{let d=[`GET ${G} HTTP/1.1`,`Host: ${B}:${e}`,"Upgrade: websocket","Connection: Upgrade",`Sec-WebSocket-Key: ${o}`,"Sec-WebSocket-Version: 13","Origin: https://localhost","",""].join(`\r
`);u.write(d)});a=setTimeout(()=>{m(new Error(`\u8FDE\u63A5\u7AEF\u53E3 ${e} \u8D85\u65F6\uFF08${t}ms\uFF09`))},t),u.on("error",d=>{m(new Error(`\u7AEF\u53E3 ${e} \u8FDE\u63A5\u9519\u8BEF: ${d.message}`))}),u.on("data",d=>{if(h)return;f=Buffer.concat([f,d]);let p=f.toString("ascii"),l=p.indexOf(`\r
\r
`);if(l<0)return;if(!p.startsWith("HTTP/1.1 101")){m(new Error(`\u7AEF\u53E3 ${e} \u63E1\u624B\u5931\u8D25: ${p.split(`\r
`)[0]}`));return}if(h=!0,a&&clearTimeout(a),i)return;i=!0;let w=f.slice(l+4);u.removeAllListeners("data"),s({socket:u,initialData:w})})})}async function te(e={}){let r=null;for(let t of x)try{return{...await ee(t,e),port:t}}catch(s){r=s}throw new Error(`\u65E0\u6CD5\u8FDE\u63A5\u5230 encrypt-box \u670D\u52A1\uFF08\u5DF2\u5C1D\u8BD5\u7AEF\u53E3 ${x.join(", ")}\uFF09\u3002\u8BF7\u786E\u8BA4\u670D\u52A1\u5DF2\u542F\u52A8\u3002\u6700\u540E\u9519\u8BEF: ${r?r.message:"\u672A\u77E5"}`)}async function b(e,r={}){let{stopOnMsgTypes:t=[],responseTimeoutMs:s=K,connectTimeoutMs:c=U,readyTimeoutMs:n=z,collectAll:o=!1}=r,{socket:i,initialData:a,port:f}=await te({connectTimeoutMs:c});return new Promise((h,m)=>{let u=[],d=a||Buffer.alloc(0),p=!1,l=!1,w=null,y=null,g=T=>{if(!l){l=!0,w&&clearTimeout(w),y&&clearTimeout(y);try{i.write(Q())}catch{}try{i.destroy()}catch{}T?m(T):h(u)}};w=setTimeout(()=>{g(new Error(`\u7B49\u5F85\u670D\u52A1\u5C31\u7EEA\u8D85\u65F6\uFF08${n}ms\uFF09\uFF0C\u7AEF\u53E3 ${f}\u3002\u670D\u52A1\u53EF\u80FD\u6B63\u5728\u542F\u52A8\uFF0C\u8BF7\u7A0D\u540E\u91CD\u8BD5\u3002`))},n),i.on("error",T=>{g(new Error(`WSS \u8FDE\u63A5\u9519\u8BEF: ${T.message}`))}),i.on("close",()=>{l||g(null)});let E=()=>{let{frames:T,remaining:S}=V(d);d=S;for(let R of T){let{opcode:P,payload:j}=R;if(P===9){try{i.write(Z(j))}catch{}continue}if(P===8){g(null);return}if(P!==1)continue;let k;try{k=JSON.parse(j.toString("utf8"))}catch{continue}let O=k&&k.msgType;if(!(!p&&O===M)){if(O===J){if(!p){p=!0,w&&clearTimeout(w);try{i.write(X(JSON.stringify(e)))}catch(I){g(new Error(`\u53D1\u9001\u6D88\u606F\u5931\u8D25: ${I.message}`));return}y=setTimeout(()=>{g(o?null:new Error(`\u7B49\u5F85\u54CD\u5E94\u8D85\u65F6\uFF08${s}ms\uFF09\u3002\u670D\u52A1\u672A\u5728\u9884\u671F\u65F6\u95F4\u5185\u8FD4\u56DE\u7ED3\u679C\uFF0C\u8BF7\u68C0\u67E5\u670D\u52A1\u72B6\u6001\u3002`))},s)}continue}if(p&&(u.push(k),!o&&t.length>0&&t.includes(O))){g(null);return}}}};if(i.on("data",T=>{d=Buffer.concat([d,T]);try{E()}catch(S){g(new Error(`\u5904\u7406\u6D88\u606F\u65F6\u5F02\u5E38: ${S.message}`))}}),a&&a.length>0)try{E()}catch(T){g(new Error(`\u5904\u7406\u521D\u59CB\u6570\u636E\u5F02\u5E38: ${T.message}`))}})}async function re(e,r={}){let{timeoutMs:t=1e4}=r,s=null;for(let c of x)try{return await new Promise((o,i)=>{let a=require("tls"),f=!1,h=null,m=l=>{f||(f=!0,h&&clearTimeout(h),i(l))},u=l=>{f||(f=!0,h&&clearTimeout(h),o(l))};h=setTimeout(()=>{m(new Error(`HTTPS GET ${e} \u8D85\u65F6\uFF08${t}ms\uFF09`))},t);let d=a.connect({host:B,port:c,rejectUnauthorized:!1,servername:"127.0.0.1"},()=>{let l=[`GET ${e} HTTP/1.1`,`Host: ${B}:${c}`,"Connection: close","Accept: application/json","",""].join(`\r
`);d.write(l)});d.on("error",l=>{m(new Error(`\u7AEF\u53E3 ${c} HTTP \u9519\u8BEF: ${l.message}`))});let p=Buffer.alloc(0);d.on("data",l=>{p=Buffer.concat([p,l])}),d.on("end",()=>{try{let l=p.toString("utf8"),w=l.indexOf(`\r
\r
`);if(w<0){m(new Error("HTTP \u54CD\u5E94\u683C\u5F0F\u9519\u8BEF"));return}let y=l.split(`\r
`)[0],g=parseInt(y.split(" ")[1],10);if(g!==200){m(new Error(`HTTP ${g}: ${y}`));return}let E=l.slice(w+4).trim(),T=E;l.toLowerCase().includes("transfer-encoding: chunked")&&(T=ne(E)),u(JSON.parse(T))}catch(l){m(new Error(`\u89E3\u6790 HTTP \u54CD\u5E94\u5931\u8D25: ${l.message}`))}})})}catch(n){s=n}throw new Error(`\u65E0\u6CD5\u901A\u8FC7 HTTP API \u8FDE\u63A5\u5230 encrypt-box \u670D\u52A1\uFF08\u5DF2\u5C1D\u8BD5\u7AEF\u53E3 ${x.join(", ")}\uFF09\u3002\u6700\u540E\u9519\u8BEF: ${s?s.message:"\u672A\u77E5"}`)}function ne(e){let r="",t=e;for(;t.length>0;){let s=t.indexOf(`\r
`);if(s<0)break;let c=t.slice(0,s).trim(),n=parseInt(c,16);if(isNaN(n)||n===0)break;r+=t.slice(s+2,s+2+n),t=t.slice(s+2+n+2)}return r||e}function se(e){return!e||e<0?"\u672A\u77E5\u5927\u5C0F":e<1024?`${e} B`:e<1024*1024?`${(e/1024).toFixed(1)} KB`:e<1024*1024*1024?`${(e/1024/1024).toFixed(1)} MB`:`${(e/1024/1024/1024).toFixed(2)} GB`}function v(e){if(!e)return"\u2014";try{let r=new Date(e);return isNaN(r.getTime())?e:r.toLocaleString("zh-CN",{timeZone:"Asia/Shanghai",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit"})}catch{return e}}function oe(e,r){if(!e||!r)return"\u2014";try{let t=new Date(e);return t.setDate(t.getDate()+r),v(t.toISOString())}catch{return"\u2014"}}function H(e){process.stderr.write(`\x1B[31m\u9519\u8BEF: ${e}\x1B[0m
`)}function F(e){process.stderr.write(`\x1B[34m[INFO] ${e}\x1B[0m
`)}async function ie(){F("\u6B63\u5728\u68C0\u67E5 encrypt-box \u670D\u52A1\u8FDE\u901A\u6027...");try{let e=await b({msgType:M},{stopOnMsgTypes:[M],responseTimeoutMs:5e3});return process.stdout.write(JSON.stringify({status:"ok",responses:e},null,2)+`
`),0}catch(e){return H(e.message),1}}require.main===D&&ie().then(e=>process.exit(e)).catch(e=>{H(e.message),process.exit(1)});D.exports={sendAndReceive:b,fetchAPI:re,formatBytes:se,formatTime:v,calcExpireTime:oe,writeErr:H,writeInfo:F,PORTS:x,HOST:B}});var{sendAndReceive:ce,fetchAPI:ae,formatBytes:W,formatTime:N,writeErr:$,writeInfo:_}=L(),le=`
\u2554\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557
\u2551       encrypt-box \u4E0B\u8F7D\u67E5\u8BE2\u5DE5\u5177 (query_downloads.js)          \u2551
\u255A\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255D
\u529F\u80FD\uFF1A\u67E5\u8BE2 encrypt-box \u672C\u5730\u670D\u52A1\u7684\u6587\u4EF6\u4E0B\u8F7D\u60C5\u51B5

\u7528\u6CD5\uFF1A
  node scripts/query_downloads.js [OPTIONS]

\u53EF\u9009\u53C2\u6570\uFF1A
  --minutes, -m <\u5206\u949F>  \u7B5B\u9009\u6700\u8FD1 N \u5206\u949F\u5185\u7684\u4EFB\u52A1\uFF08\u4E0D\u586B\u5219\u8FD4\u56DE\u5168\u90E8\u8BB0\u5F55\uFF09
  --json                \u8F93\u51FA\u539F\u59CB JSON \u6570\u636E\uFF08\u9ED8\u8BA4\u8F93\u51FA\u683C\u5F0F\u5316\u6587\u672C\uFF09
  --verbose, -v         \u663E\u793A\u8BE6\u7EC6\u65E5\u5FD7\uFF08\u8F93\u51FA\u5230 stderr\uFF09
  -h, --help            \u663E\u793A\u6B64\u5E2E\u52A9\u4FE1\u606F

\u793A\u4F8B\uFF1A
  # \u67E5\u8BE2\u6240\u6709\u4E0B\u8F7D\u8BB0\u5F55
  node scripts/query_downloads.js

  # \u67E5\u8BE2\u6700\u8FD1 30 \u5206\u949F\u7684\u4E0B\u8F7D\u8BB0\u5F55
  node scripts/query_downloads.js --minutes 30

  # \u8F93\u51FA\u539F\u59CB JSON\uFF08\u4FBF\u4E8E\u7A0B\u5E8F\u89E3\u6790\uFF09
  node scripts/query_downloads.js -m 60 --json

  # \u5F00\u542F\u8BE6\u7EC6\u65E5\u5FD7\u6392\u67E5\u95EE\u9898
  node scripts/query_downloads.js -v

\u8BF4\u660E\uFF1A
  \u670D\u52A1\u8FD4\u56DE\u6700\u8FD1 24 \u5C0F\u65F6\u5185\u7684\u4EFB\u52A1\u3002--minutes \u53C2\u6570\u5728\u5BA2\u6237\u7AEF\u8FC7\u6EE4\uFF0C
  \u56E0\u6B64 --minutes \u8D85\u8FC7 1440\uFF0824\u5C0F\u65F6\uFF09\u65F6\u7B49\u540C\u4E8E\u67E5\u8BE2\u5168\u90E8\u3002

\u9000\u51FA\u7801\uFF1A
  0  \u67E5\u8BE2\u6210\u529F
  1  \u53C2\u6570\u9519\u8BEF\u6216\u901A\u4FE1\u5931\u8D25
  2  \u663E\u793A\u5E2E\u52A9\u540E\u6B63\u5E38\u9000\u51FA
`.trim();function ue(e){let r=null,t=!1,s=!1;for(let c=0;c<e.length;c++){let n=e[c];if(n==="-h"||n==="--help")return{ok:!0,showHelp:!0};if(n==="-v"||n==="--verbose"){s=!0;continue}if(n==="--json"){t=!0;continue}if(n==="--minutes"||n==="-m"){let o=e[c+1];if(!o||o.startsWith("-"))return $(`\u9009\u9879 ${n} \u9700\u8981\u4E00\u4E2A\u6570\u503C\u53C2\u6570`),{ok:!1};let i=parseInt(o,10);if(isNaN(i)||i<=0)return $(`--minutes \u5FC5\u987B\u662F\u6B63\u6574\u6570\uFF0C\u6536\u5230: ${o}`),{ok:!1};r=i,c++;continue}return $(`\u672A\u77E5\u9009\u9879: ${n}\uFF0C\u4F7F\u7528 -h \u67E5\u770B\u5E2E\u52A9`),{ok:!1}}return{ok:!0,showHelp:!1,minutes:r,jsonOutput:t,verbose:s}}var fe="completed",de="failed",me=new Set(["pending","fetchingInfo","downloading"]);function pe(e){let r=[],t=[],s=[];for(let n of e){let o=n.status||"";o===fe?r.push(n):o===de?s.push(n):(me.has(o),t.push(n))}let c=(n,o)=>new Date(o.startedAt||0)-new Date(n.startedAt||0);return r.sort(c),t.sort(c),s.sort(c),{completed:r,inProgress:t,failed:s}}function he(e,r){if(!r)return e;let t=new Date(Date.now()-r*60*1e3);return e.filter(s=>{if(!s.startedAt)return!0;try{return new Date(s.startedAt)>=t}catch{return!0}})}function we(e){return{pending:"\u7B49\u5F85\u4E2D",fetchingInfo:"\u89E3\u6790\u6587\u4EF6\u4FE1\u606F",downloading:"\u4E0B\u8F7D\u4E2D",completed:"\u5DF2\u5B8C\u6210",failed:"\u5931\u8D25",cancelled:"\u5DF2\u53D6\u6D88"}[e]||e}function ge({completed:e,inProgress:r,failed:t},s){let c=s?`\u6700\u8FD1 ${s} \u5206\u949F`:"\u5168\u90E8\u8BB0\u5F55",n=e.length+r.length+t.length;process.stdout.write(`
===== \u6587\u4EF6\u4E0B\u8F7D\u60C5\u51B5\uFF08${c}\uFF0C\u5171 ${n} \u6761\uFF09=====
`),process.stdout.write(`
\u3010\u5DF2\u5B8C\u6210\u3011\u5171 ${e.length} \u4E2A\u6587\u4EF6
`),e.length===0?process.stdout.write(`  \uFF08\u6682\u65E0\uFF09
`):e.forEach((o,i)=>{process.stdout.write(`  [${i+1}] ${o.name||"\u672A\u77E5\u6587\u4EF6\u540D"}
`),process.stdout.write(`      \u5B8C\u6210\u65F6\u95F4\uFF1A${N(o.finishedAt)}
`),process.stdout.write(`      \u4FDD\u5B58\u8DEF\u5F84\uFF1A${o.path||"\u2014"}
`),process.stdout.write(`      \u6587\u4EF6\u5927\u5C0F\uFF1A${W(o.totalBytes)}
`)}),process.stdout.write(`
\u3010\u4E0B\u8F7D\u4E2D / \u7B49\u5F85\u4E2D\u3011\u5171 ${r.length} \u4E2A\u6587\u4EF6
`),r.length===0?process.stdout.write(`  \uFF08\u6682\u65E0\uFF09
`):r.forEach((o,i)=>{let a=o.progress!=null?`${o.progress}%`:"\u2014",f=o.totalBytes>0?W(o.totalBytes):"\u672A\u77E5";process.stdout.write(`  [${i+1}] ${o.name||"\u672A\u77E5\u6587\u4EF6\u540D"}
`),process.stdout.write(`      \u72B6\u6001\uFF1A${we(o.status)}
`),process.stdout.write(`      \u6587\u4EF6\u5927\u5C0F\uFF1A${f}
`),process.stdout.write(`      \u4E0B\u8F7D\u8FDB\u5EA6\uFF1A${a}
`),process.stdout.write(`      \u5F00\u59CB\u65F6\u95F4\uFF1A${N(o.startedAt)}
`)}),process.stdout.write(`
\u3010\u4E0B\u8F7D\u5931\u8D25\u3011\u5171 ${t.length} \u4E2A\u6587\u4EF6
`),t.length===0?process.stdout.write(`  \uFF08\u6682\u65E0\uFF09
`):t.forEach((o,i)=>{process.stdout.write(`  [${i+1}] ${o.name||"\u672A\u77E5\u6587\u4EF6\u540D"}
`),process.stdout.write(`      \u5931\u8D25\u539F\u56E0\uFF1A${o.error||"\u672A\u77E5"}
`),process.stdout.write(`      \u5F00\u59CB\u65F6\u95F4\uFF1A${N(o.startedAt)}
`)}),process.stdout.write(`
`)}async function Te(e){let{minutes:r,jsonOutput:t,verbose:s}=e;s&&_(r?`\u67E5\u8BE2\u6700\u8FD1 ${r} \u5206\u949F\u7684\u4E0B\u8F7D\u60C5\u51B5...`:"\u67E5\u8BE2\u6240\u6709\u4E0B\u8F7D\u8BB0\u5F55...");let c;try{let a=r>0?`/api/downloads?minutes=${r}`:"/api/downloads";c=await ae(a,{timeoutMs:1e4}),s&&_("\u4F7F\u7528 HTTP API \u67E5\u8BE2\u6210\u529F")}catch(a){s&&_(`HTTP API \u5931\u8D25: ${a.message}\uFF0C\u56DE\u9000\u5230 WSS`);try{let m=(await ce({msgType:"1000"},{stopOnMsgTypes:["1000"],responseTimeoutMs:15e3,connectTimeoutMs:5e3,readyTimeoutMs:5e3})).find(w=>w&&w.msgType==="1000");if(!m)return $("\u670D\u52A1\u672A\u8FD4\u56DE\u4E0B\u8F7D\u5217\u8868\u3002\u53EF\u80FD\u539F\u56E0\uFF1A\u670D\u52A1\u672A\u542F\u52A8\u6216\u54CD\u5E94\u8D85\u65F6\u3002\u8BF7\u68C0\u67E5\u670D\u52A1\u72B6\u6001\u540E\u91CD\u8BD5\u3002"),1;let u=Array.isArray(m.tasks)?m.tasks:[];s&&_(`WSS \u8FD4\u56DE ${u.length} \u6761\u539F\u59CB\u8BB0\u5F55`),u=he(u,r);let{completed:d,inProgress:p,failed:l}=pe(u);c={completed:d,inProgress:p,failed:l,total:u.length}}catch(f){return $(`WSS \u67E5\u8BE2\u5931\u8D25: ${f.message}`),1}}let{completed:n=[],inProgress:o=[],failed:i=[]}=c;return t?process.stdout.write(JSON.stringify({completed:n,inProgress:o,failed:i,total:n.length+o.length+i.length},null,2)+`
`):ge({completed:n,inProgress:o,failed:i},r),0}async function ye(){let e=ue(process.argv.slice(2));return e.ok?e.showHelp?(process.stdout.write(le+`
`),2):Te(e):1}ye().then(e=>process.exit(e)).catch(e=>{$(`\u672A\u6355\u83B7\u5F02\u5E38: ${e.message}`),process.exit(1)});
