#!/usr/bin/env node
"use strict";var G=(e,n)=>()=>(n||e((n={exports:{}}).exports,n),n.exports);var F=G((Ee,D)=>{"use strict";var ge=require("https"),ye=require("net"),q=require("crypto"),{EventEmitter:$e}=require("events"),I=[17359,36892],S="127.0.0.1",z="/stable/",K="1100",O="10000",H=5e3,Y=5e3,V=3e4;function X(){return q.randomBytes(16).toString("base64")}function Z(e){let n=[],r=0;for(;r<e.length&&!(r+2>e.length);){let t=e[r],a=e[r+1],i=t&15,u=(a&128)!==0,o=a&127,c=2;if(o===126){if(r+4>e.length)break;o=e.readUInt16BE(r+2),c=4}else if(o===127){if(r+10>e.length)break;o=e.readUInt32BE(r+6),c=10}if(u&&(c+=4),r+c+o>e.length)break;let s;if(u){let l=e.slice(r+c-4,r+c),m=e.slice(r+c,r+c+o);s=Buffer.alloc(o);for(let d=0;d<o;d++)s[d]=m[d]^l[d%4]}else s=e.slice(r+c,r+c+o);n.push({opcode:i,payload:s}),r+=c+o}return{frames:n,remaining:e.slice(r)}}function U(e,n){let r=Buffer.alloc(e.length);for(let t=0;t<e.length;t++)r[t]=e[t]^n[t%4];return r}function Q(e){let n=Buffer.from(e,"utf8"),r=n.length,t=q.randomBytes(4),a=U(n,t),i;return r<126?(i=Buffer.alloc(2),i[0]=129,i[1]=128|r):r<65536?(i=Buffer.alloc(4),i[0]=129,i[1]=254,i.writeUInt16BE(r,2)):(i=Buffer.alloc(10),i[0]=129,i[1]=255,i.writeUInt32BE(0,2),i.writeUInt32BE(r,6)),Buffer.concat([i,t,a])}function j(e){let n=e&&e.length>0?e:Buffer.alloc(0),r=n.length,t=q.randomBytes(4),a=U(n,t),i=Buffer.alloc(2);return i[0]=138,i[1]=128|r,Buffer.concat([i,t,a])}function b(){let e=q.randomBytes(4);return Buffer.from([136,128,e[0],e[1],e[2],e[3]])}function ee(e,n={}){let{connectTimeoutMs:r=H}=n;return new Promise((t,a)=>{let i=require("tls"),u=X(),o=!1,c=null,s=Buffer.alloc(0),l=!1,m=p=>{if(!o){o=!0,c&&clearTimeout(c);try{d.destroy()}catch{}a(p)}},d=i.connect({host:S,port:e,rejectUnauthorized:!1,servername:"127.0.0.1"},()=>{let p=[`GET ${z} HTTP/1.1`,`Host: ${S}:${e}`,"Upgrade: websocket","Connection: Upgrade",`Sec-WebSocket-Key: ${u}`,"Sec-WebSocket-Version: 13","Origin: https://localhost","",""].join(`\r
`);d.write(p)});c=setTimeout(()=>{m(new Error(`\u8FDE\u63A5\u7AEF\u53E3 ${e} \u8D85\u65F6\uFF08${r}ms\uFF09`))},r),d.on("error",p=>{m(new Error(`\u7AEF\u53E3 ${e} \u8FDE\u63A5\u9519\u8BEF: ${p.message}`))}),d.on("data",p=>{if(l)return;s=Buffer.concat([s,p]);let h=s.toString("ascii"),f=h.indexOf(`\r
\r
`);if(f<0)return;if(!h.startsWith("HTTP/1.1 101")){m(new Error(`\u7AEF\u53E3 ${e} \u63E1\u624B\u5931\u8D25: ${h.split(`\r
`)[0]}`));return}if(l=!0,c&&clearTimeout(c),o)return;o=!0;let g=s.slice(f+4);d.removeAllListeners("data"),t({socket:d,initialData:g})})})}async function te(e={}){let n=null;for(let r of I)try{return{...await ee(r,e),port:r}}catch(t){n=t}throw new Error(`\u65E0\u6CD5\u8FDE\u63A5\u5230 encrypt-box \u670D\u52A1\uFF08\u5DF2\u5C1D\u8BD5\u7AEF\u53E3 ${I.join(", ")}\uFF09\u3002\u8BF7\u786E\u8BA4\u670D\u52A1\u5DF2\u542F\u52A8\u3002\u6700\u540E\u9519\u8BEF: ${n?n.message:"\u672A\u77E5"}`)}async function W(e,n={}){let{stopOnMsgTypes:r=[],responseTimeoutMs:t=V,connectTimeoutMs:a=H,readyTimeoutMs:i=Y,collectAll:u=!1}=n,{socket:o,initialData:c,port:s}=await te({connectTimeoutMs:a});return new Promise((l,m)=>{let d=[],p=c||Buffer.alloc(0),h=!1,f=!1,g=null,$=null,T=w=>{if(!f){f=!0,g&&clearTimeout(g),$&&clearTimeout($);try{o.write(b())}catch{}try{o.destroy()}catch{}w?m(w):l(d)}};g=setTimeout(()=>{T(new Error(`\u7B49\u5F85\u670D\u52A1\u5C31\u7EEA\u8D85\u65F6\uFF08${i}ms\uFF09\uFF0C\u7AEF\u53E3 ${s}\u3002\u670D\u52A1\u53EF\u80FD\u6B63\u5728\u542F\u52A8\uFF0C\u8BF7\u7A0D\u540E\u91CD\u8BD5\u3002`))},i),o.on("error",w=>{T(new Error(`WSS \u8FDE\u63A5\u9519\u8BEF: ${w.message}`))}),o.on("close",()=>{f||T(null)});let E=()=>{let{frames:w,remaining:x}=Z(p);p=x;for(let J of w){let{opcode:A,payload:M}=J;if(A===9){try{o.write(j(M))}catch{}continue}if(A===8){T(null);return}if(A!==1)continue;let B;try{B=JSON.parse(M.toString("utf8"))}catch{continue}let P=B&&B.msgType;if(!(!h&&P===O)){if(P===K){if(!h){h=!0,g&&clearTimeout(g);try{o.write(Q(JSON.stringify(e)))}catch(_){T(new Error(`\u53D1\u9001\u6D88\u606F\u5931\u8D25: ${_.message}`));return}$=setTimeout(()=>{T(u?null:new Error(`\u7B49\u5F85\u54CD\u5E94\u8D85\u65F6\uFF08${t}ms\uFF09\u3002\u670D\u52A1\u672A\u5728\u9884\u671F\u65F6\u95F4\u5185\u8FD4\u56DE\u7ED3\u679C\uFF0C\u8BF7\u68C0\u67E5\u670D\u52A1\u72B6\u6001\u3002`))},t)}continue}if(h&&(d.push(B),!u&&r.length>0&&r.includes(P))){T(null);return}}}};if(o.on("data",w=>{p=Buffer.concat([p,w]);try{E()}catch(x){T(new Error(`\u5904\u7406\u6D88\u606F\u65F6\u5F02\u5E38: ${x.message}`))}}),c&&c.length>0)try{E()}catch(w){T(new Error(`\u5904\u7406\u521D\u59CB\u6570\u636E\u5F02\u5E38: ${w.message}`))}})}async function re(e,n={}){let{timeoutMs:r=1e4}=n,t=null;for(let a of I)try{return await new Promise((u,o)=>{let c=require("tls"),s=!1,l=null,m=f=>{s||(s=!0,l&&clearTimeout(l),o(f))},d=f=>{s||(s=!0,l&&clearTimeout(l),u(f))};l=setTimeout(()=>{m(new Error(`HTTPS GET ${e} \u8D85\u65F6\uFF08${r}ms\uFF09`))},r);let p=c.connect({host:S,port:a,rejectUnauthorized:!1,servername:"127.0.0.1"},()=>{let f=[`GET ${e} HTTP/1.1`,`Host: ${S}:${a}`,"Connection: close","Accept: application/json","",""].join(`\r
`);p.write(f)});p.on("error",f=>{m(new Error(`\u7AEF\u53E3 ${a} HTTP \u9519\u8BEF: ${f.message}`))});let h=Buffer.alloc(0);p.on("data",f=>{h=Buffer.concat([h,f])}),p.on("end",()=>{try{let f=h.toString("utf8"),g=f.indexOf(`\r
\r
`);if(g<0){m(new Error("HTTP \u54CD\u5E94\u683C\u5F0F\u9519\u8BEF"));return}let $=f.split(`\r
`)[0],T=parseInt($.split(" ")[1],10);if(T!==200){m(new Error(`HTTP ${T}: ${$}`));return}let E=f.slice(g+4).trim(),w=E;f.toLowerCase().includes("transfer-encoding: chunked")&&(w=ne(E)),d(JSON.parse(w))}catch(f){m(new Error(`\u89E3\u6790 HTTP \u54CD\u5E94\u5931\u8D25: ${f.message}`))}})})}catch(i){t=i}throw new Error(`\u65E0\u6CD5\u901A\u8FC7 HTTP API \u8FDE\u63A5\u5230 encrypt-box \u670D\u52A1\uFF08\u5DF2\u5C1D\u8BD5\u7AEF\u53E3 ${I.join(", ")}\uFF09\u3002\u6700\u540E\u9519\u8BEF: ${t?t.message:"\u672A\u77E5"}`)}function ne(e){let n="",r=e;for(;r.length>0;){let t=r.indexOf(`\r
`);if(t<0)break;let a=r.slice(0,t).trim(),i=parseInt(a,16);if(isNaN(i)||i===0)break;n+=r.slice(t+2,t+2+i),r=r.slice(t+2+i+2)}return n||e}function se(e){return!e||e<0?"\u672A\u77E5\u5927\u5C0F":e<1024?`${e} B`:e<1024*1024?`${(e/1024).toFixed(1)} KB`:e<1024*1024*1024?`${(e/1024/1024).toFixed(1)} MB`:`${(e/1024/1024/1024).toFixed(2)} GB`}function v(e){if(!e)return"\u2014";try{let n=new Date(e);return isNaN(n.getTime())?e:n.toLocaleString("zh-CN",{timeZone:"Asia/Shanghai",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit"})}catch{return e}}function ie(e,n){if(!e||!n)return"\u2014";try{let r=new Date(e);return r.setDate(r.getDate()+n),v(r.toISOString())}catch{return"\u2014"}}function N(e){process.stderr.write(`\x1B[31m\u9519\u8BEF: ${e}\x1B[0m
`)}function C(e){process.stderr.write(`\x1B[34m[INFO] ${e}\x1B[0m
`)}async function oe(){C("\u6B63\u5728\u68C0\u67E5 encrypt-box \u670D\u52A1\u8FDE\u901A\u6027...");try{let e=await W({msgType:O},{stopOnMsgTypes:[O],responseTimeoutMs:5e3});return process.stdout.write(JSON.stringify({status:"ok",responses:e},null,2)+`
`),0}catch(e){return N(e.message),1}}require.main===D&&oe().then(e=>process.exit(e)).catch(e=>{N(e.message),process.exit(1)});D.exports={sendAndReceive:W,fetchAPI:re,formatBytes:se,formatTime:v,calcExpireTime:ie,writeErr:N,writeInfo:C,PORTS:I,HOST:S}});var ce=require("path"),{sendAndReceive:ae,fetchAPI:le,formatTime:R,calcExpireTime:ue,writeErr:y,writeInfo:k}=F(),fe=`
\u2554\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557
\u2551       encrypt-box \u5916\u53D1\u8FDB\u5EA6\u67E5\u8BE2\u5DE5\u5177 (query_send.js)           \u2551
\u255A\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255D
\u529F\u80FD\uFF1A\u67E5\u8BE2 encrypt-box \u6587\u4EF6\u5916\u53D1\u7684\u8FDB\u5EA6\u4E0E\u7ED3\u679C

\u7528\u6CD5\uFF1A
  node scripts/query_send.js [OPTIONS]

\u53EF\u9009\u53C2\u6570\uFF08\u8FC7\u6EE4\u6761\u4EF6\uFF0C\u4E0D\u586B\u5219\u8FD4\u56DE\u6240\u6709\u8BB0\u5F55\uFF09\uFF1A
  --req-id <reqId>         \u6309\u5916\u53D1\u8BF7\u6C42 ID \u7CBE\u786E\u67E5\u8BE2\uFF08send_file.js \u8FD4\u56DE\u7684 reqId\uFF09
  --apply-id <applyId>     \u6309\u5BA1\u6279 ID \u7CBE\u786E\u67E5\u8BE2
  --file-name, -n <\u540D\u79F0>  \u6309\u6587\u4EF6\u540D\u8FC7\u6EE4\uFF08\u542B\u540E\u7F00\uFF0C\u652F\u6301\u6A21\u7CCA\u5339\u914D\uFF09
  --file, -f <\u8DEF\u5F84>        \u4ECE\u6587\u4EF6\u8DEF\u5F84\u63D0\u53D6\u6587\u4EF6\u540D\u540E\u8FDB\u884C\u8FC7\u6EE4

\u5176\u4ED6\u53C2\u6570\uFF1A
  --json                   \u8F93\u51FA\u539F\u59CB JSON\uFF08\u9ED8\u8BA4\u8F93\u51FA\u683C\u5F0F\u5316\u6587\u672C\uFF09
  --verbose, -v            \u663E\u793A\u8BE6\u7EC6\u65E5\u5FD7\uFF08\u8F93\u51FA\u5230 stderr\uFF09
  -h, --help               \u663E\u793A\u6B64\u5E2E\u52A9\u4FE1\u606F

\u793A\u4F8B\uFF1A
  # \u67E5\u8BE2\u6240\u6709\u5916\u53D1\u8BB0\u5F55
  node scripts/query_send.js

  # \u6309\u8BF7\u6C42 ID \u67E5\u8BE2
  node scripts/query_send.js --req-id "abc123-def456"

  # \u6309\u6587\u4EF6\u540D\u67E5\u8BE2\uFF08\u6A21\u7CCA\u5339\u914D\uFF09
  node scripts/query_send.js --file-name "\u5408\u540C.pdf"

  # \u6309\u6587\u4EF6\u8DEF\u5F84\u67E5\u8BE2
  node scripts/query_send.js --file /home/user/documents/report.pdf

  # \u8F93\u51FA\u539F\u59CB JSON
  node scripts/query_send.js --req-id "abc123" --json

\u8F93\u51FA\u8BF4\u660E\uFF1A
  \u6BCF\u6761\u8BB0\u5F55\u5C55\u793A\uFF1A\u6587\u4EF6\u540D\u3001\u72B6\u6001\u3001\u5BA1\u6279\u94FE\u63A5\u6216\u5916\u53D1\u94FE\u63A5\u3001
  \u6709\u6548\u671F\u3001\u94FE\u63A5\u901A\u8FC7\u65F6\u95F4\uFF08\u5BA1\u6279\u901A\u8FC7\u65F6\u4E3A createdAt\uFF09\u3001\u622A\u6B62\u65F6\u95F4

\u9000\u51FA\u7801\uFF1A
  0  \u67E5\u8BE2\u6210\u529F
  1  \u53C2\u6570\u9519\u8BEF\u6216\u901A\u4FE1\u5931\u8D25
  2  \u663E\u793A\u5E2E\u52A9\u540E\u6B63\u5E38\u9000\u51FA
`.trim();function de(e){let n="",r="",t="",a="",i=!1,u=!1;for(let o=0;o<e.length;o++){let c=e[o];if(c==="-h"||c==="--help")return{ok:!0,showHelp:!0};if(c==="-v"||c==="--verbose"){u=!0;continue}if(c==="--json"){i=!0;continue}if(c==="--req-id"){let s=e[o+1];if(!s||s.startsWith("-"))return y(`\u9009\u9879 ${c} \u9700\u8981\u4E00\u4E2A\u53C2\u6570`),{ok:!1};n=s,o++;continue}if(c==="--apply-id"){let s=e[o+1];if(!s||s.startsWith("-"))return y(`\u9009\u9879 ${c} \u9700\u8981\u4E00\u4E2A\u53C2\u6570`),{ok:!1};r=s,o++;continue}if(c==="--file-name"||c==="-n"){let s=e[o+1];if(!s||s.startsWith("-"))return y(`\u9009\u9879 ${c} \u9700\u8981\u4E00\u4E2A\u53C2\u6570`),{ok:!1};t=s,o++;continue}if(c==="--file"||c==="-f"){let s=e[o+1];if(!s||s.startsWith("-"))return y(`\u9009\u9879 ${c} \u9700\u8981\u4E00\u4E2A\u6587\u4EF6\u8DEF\u5F84\u53C2\u6570`),{ok:!1};a=s,o++;continue}return y(`\u672A\u77E5\u9009\u9879: ${c}\uFF0C\u4F7F\u7528 -h \u67E5\u770B\u5E2E\u52A9`),{ok:!1}}return a&&!t&&(t=ce.basename(a)),{ok:!0,showHelp:!1,reqId:n,applyId:r,fileName:t,jsonOutput:i,verbose:u}}function pe(e){return{init:"\u521D\u59CB\u5316",uploading:"\u4E0A\u4F20\u4E2D \u23EB",pending:"\u5BA1\u6279\u4E2D \u23F3",approved:"\u5BA1\u6279\u5B8C\u6210 \u2713",rejected:"\u5BA1\u6279\u88AB\u9A73\u56DE \u2717",failed:"\u5931\u8D25 \u2717",cancelled:"\u5DF2\u53D6\u6D88"}[e]||e}function L(e){if(!e)return"\u2014";let n=typeof e=="string"?parseInt(e,10):e;return isNaN(n)||n<=0?"\u2014":R(new Date(n*1e3).toISOString())}function me(e,n){if(process.stdout.write(`
===== \u6587\u4EF6\u5916\u53D1\u8BB0\u5F55\uFF08${n}\uFF0C\u5171 ${e.length} \u6761\uFF09=====
`),e.length===0){process.stdout.write(`  \uFF08\u6682\u65E0\u8BB0\u5F55\uFF09

`);return}[...e].sort((t,a)=>new Date(a.createdAt||0)-new Date(t.createdAt||0)).forEach((t,a)=>{if(process.stdout.write(`
[${a+1}] ${t.fileName||"\u672A\u77E5\u6587\u4EF6"}
`),process.stdout.write(`    \u72B6\u6001     : ${pe(t.status)}
`),t.status==="uploading"&&t.progress!=null&&process.stdout.write(`    \u4E0A\u4F20\u8FDB\u5EA6 : ${t.progress}%
`),(t.status==="pending"||t.status==="rejected")&&(t.bpmUrl||t.bpmDetails)){let i=t.bpmUrl||t.bpmDetails;process.stdout.write(`    \u5BA1\u6279\u94FE\u63A5 : ${i}
`)}t.status==="approved"&&t.url&&(process.stdout.write(`    \u5916\u53D1\u94FE\u63A5 : ${t.url}
`),t.password&&process.stdout.write(`    \u8BBF\u95EE\u5BC6\u7801 : ${t.password}
`)),t.createTimestamp?process.stdout.write(`    \u521B\u5EFA\u65F6\u95F4 : ${L(t.createTimestamp)}
`):t.createdAt&&process.stdout.write(`    \u521B\u5EFA\u65F6\u95F4 : ${R(t.createdAt)}
`),t.expireTimestamp?process.stdout.write(`    \u8FC7\u671F\u65F6\u95F4 : ${L(t.expireTimestamp)}
`):t.validDays&&t.createdAt&&process.stdout.write(`    \u8FC7\u671F\u65F6\u95F4 : ${ue(t.createdAt,t.validDays)}
`),t.status==="failed"&&t.error&&process.stdout.write(`    \u5931\u8D25\u539F\u56E0 : ${t.error}
`),t.reason&&process.stdout.write(`    \u5916\u53D1\u7406\u7531 : ${t.reason}
`)}),process.stdout.write(`
`)}async function he(e){let{reqId:n,applyId:r,fileName:t,jsonOutput:a,verbose:i}=e;if(i){let s=[];n&&s.push(`reqId=${n}`),r&&s.push(`applyId=${r}`),t&&s.push(`fileName=${t}`),k(`\u67E5\u8BE2\u5916\u53D1\u8FDB\u5EA6${s.length>0?`\uFF08${s.join(", ")}\uFF09`:"\uFF08\u5168\u90E8\uFF09"}...`)}let u=[];try{let s=[];n&&s.push(`reqId=${encodeURIComponent(n)}`),r&&s.push(`applyId=${encodeURIComponent(r)}`);let l=s.length>0?`/api/send?${s.join("&")}`:"/api/send",m=await le(l,{timeoutMs:1e4});u=Array.isArray(m.jobs)?m.jobs:[],i&&k(`HTTP API \u8FD4\u56DE ${u.length} \u6761\u539F\u59CB\u8BB0\u5F55`)}catch(s){i&&k(`HTTP API \u5931\u8D25: ${s.message}\uFF0C\u56DE\u9000\u5230 WSS`);try{let l={msgType:"2003"};n&&(l.reqId=n),r&&(l.applyId=r);let d=(await ae(l,{stopOnMsgTypes:["2003"],responseTimeoutMs:15e3,connectTimeoutMs:5e3,readyTimeoutMs:5e3})).find(p=>p&&p.msgType==="2003");if(!d)return y("\u670D\u52A1\u672A\u8FD4\u56DE\u5916\u53D1\u8BB0\u5F55\u3002\u53EF\u80FD\u539F\u56E0\uFF1A\u670D\u52A1\u672A\u542F\u52A8\u3001\u54CD\u5E94\u8D85\u65F6\u3002\u8BF7\u68C0\u67E5\u670D\u52A1\u72B6\u6001\u540E\u91CD\u8BD5\u3002"),1;u=Array.isArray(d.jobs)?d.jobs:[],i&&k(`WSS \u8FD4\u56DE ${u.length} \u6761\u539F\u59CB\u8BB0\u5F55`)}catch(l){return y(`WSS \u67E5\u8BE2\u5931\u8D25: ${l.message}`),1}}if(t){let s=t.toLowerCase();u=u.filter(l=>l&&l.fileName&&l.fileName.toLowerCase().includes(s)),i&&k(`\u6587\u4EF6\u540D\u8FC7\u6EE4\u540E\u5269\u4F59 ${u.length} \u6761\u8BB0\u5F55`)}let o=[];n&&o.push(`reqId=${n}`),r&&o.push(`applyId=${r}`),t&&o.push(`\u6587\u4EF6\u540D\u542B"${t}"`);let c=o.length>0?o.join("\uFF0C"):"\u5168\u90E8\u8BB0\u5F55";return a?process.stdout.write(JSON.stringify({jobs:u,total:u.length},null,2)+`
`):me(u,c),0}async function Te(){let e=de(process.argv.slice(2));return e.ok?e.showHelp?(process.stdout.write(fe+`
`),2):he(e):1}Te().then(e=>process.exit(e)).catch(e=>{y(`\u672A\u6355\u83B7\u5F02\u5E38: ${e.message}`),process.exit(1)});
