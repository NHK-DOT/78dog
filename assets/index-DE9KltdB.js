var Fm=Object.defineProperty;var Im=(r,e,t)=>e in r?Fm(r,e,{enumerable:!0,configurable:!0,writable:!0,value:t}):r[e]=t;var xn=(r,e,t)=>Im(r,typeof e!="symbol"?e+"":e,t);(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))n(a);new MutationObserver(a=>{for(const o of a)if(o.type==="childList")for(const u of o.addedNodes)u.tagName==="LINK"&&u.rel==="modulepreload"&&n(u)}).observe(document,{childList:!0,subtree:!0});function t(a){const o={};return a.integrity&&(o.integrity=a.integrity),a.referrerPolicy&&(o.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?o.credentials="include":a.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function n(a){if(a.ep)return;a.ep=!0;const o=t(a);fetch(a.href,o)}})();const Um="modulepreload",Nm=function(r,e){return new URL(r,e).href},Ol={},Om=function(e,t,n){let a=Promise.resolve();if(t&&t.length>0){let u=function(g){return Promise.all(g.map(v=>Promise.resolve(v).then(x=>({status:"fulfilled",value:x}),x=>({status:"rejected",reason:x}))))};const h=document.getElementsByTagName("link"),p=document.querySelector("meta[property=csp-nonce]"),f=(p==null?void 0:p.nonce)||(p==null?void 0:p.getAttribute("nonce"));a=u(t.map(g=>{if(g=Nm(g,n),g in Ol)return;Ol[g]=!0;const v=g.endsWith(".css"),x=v?'[rel="stylesheet"]':"";if(!!n)for(let C=h.length-1;C>=0;C--){const E=h[C];if(E.href===g&&(!v||E.rel==="stylesheet"))return}else if(document.querySelector(`link[href="${g}"]${x}`))return;const R=document.createElement("link");if(R.rel=v?"stylesheet":Um,v||(R.as="script"),R.crossOrigin="",R.href=g,f&&R.setAttribute("nonce",f),document.head.appendChild(R),v)return new Promise((C,E)=>{R.addEventListener("load",C),R.addEventListener("error",()=>E(new Error(`Unable to preload CSS for ${g}`)))})}))}function o(u){const h=new Event("vite:preloadError",{cancelable:!0});if(h.payload=u,window.dispatchEvent(h),!h.defaultPrevented)throw u}return a.then(u=>{for(const h of u||[])h.status==="rejected"&&o(h.reason);return e().catch(o)})};var km=(async function(r={}){var Fl,Il,Ul;var e,t=r,n=typeof window=="object",a=typeof WorkerGlobalScope<"u",o=typeof process=="object"&&((Fl=process.versions)==null?void 0:Fl.node)&&process.type!="renderer",u=!n&&!o&&!a;if(o){const{createRequire:i}=await Om(async()=>{const{createRequire:s}=await Promise.resolve().then(()=>NS);return{createRequire:s}},void 0,import.meta.url);var h=i(import.meta.url)}var p="./this.program",f=(i,s)=>{throw s},g=import.meta.url,v="";function x(i){return t.locateFile?t.locateFile(i,v):v+i}var y,R;if(o){if(!(typeof process=="object"&&((Il=process.versions)==null?void 0:Il.node)&&process.type!="renderer"))throw new Error("not compiled for this environment (did you build to HTML and try to run it not on the web, or set ENVIRONMENT to something - like node - and run it someplace else - like on the web?)");var C=process.versions.node,E=C.split(".").slice(0,3);if(E=E[0]*1e4+E[1]*100+E[2].split("-")[0]*1,E<16e4)throw new Error("This emscripten-generated code requires node v16.0.0 (detected v"+C+")");var m=h("fs");g.startsWith("file:")&&(v=h("path").dirname(h("url").fileURLToPath(g))+"/"),R=s=>{s=H(s)?new URL(s):s;var l=m.readFileSync(s);return D(Buffer.isBuffer(l)),l},y=async(s,l=!0)=>{s=H(s)?new URL(s):s;var c=m.readFileSync(s,l?void 0:"utf8");return D(l?Buffer.isBuffer(c):typeof c=="string"),c},process.argv.length>1&&(p=process.argv[1].replace(/\\/g,"/")),process.argv.slice(2),f=(s,l)=>{throw process.exitCode=s,l}}else if(u){if(typeof process=="object"&&((Ul=process.versions)==null?void 0:Ul.node)&&process.type!="renderer"||typeof window=="object"||typeof WorkerGlobalScope<"u")throw new Error("not compiled for this environment (did you build to HTML and try to run it not on the web, or set ENVIRONMENT to something - like node - and run it someplace else - like on the web?)")}else if(n||a){try{v=new URL(".",g).href}catch{}if(!(typeof window=="object"||typeof WorkerGlobalScope<"u"))throw new Error("not compiled for this environment (did you build to HTML and try to run it not on the web, or set ENVIRONMENT to something - like node - and run it someplace else - like on the web?)");a&&(R=i=>{var s=new XMLHttpRequest;return s.open("GET",i,!1),s.responseType="arraybuffer",s.send(null),new Uint8Array(s.response)}),y=async i=>{if(H(i))return new Promise((l,c)=>{var d=new XMLHttpRequest;d.open("GET",i,!0),d.responseType="arraybuffer",d.onload=()=>{if(d.status==200||d.status==0&&d.response){l(d.response);return}c(d.status)},d.onerror=c,d.send(null)});var s=await fetch(i,{credentials:"same-origin"});if(s.ok)return s.arrayBuffer();throw new Error(s.status+" : "+s.url)}}else throw new Error("environment detection error");var O=console.log.bind(console),U=console.error.bind(console);D(!u,"shell environment detected but not enabled at build time.  Add `shell` to `-sENVIRONMENT` to enable.");var L;typeof WebAssembly!="object"&&U("no native wasm support detected");var B=!1;function D(i,s){i||$("Assertion failed"+(s?": "+s:""))}var H=i=>i.startsWith("file://");function q(){var i=ra();D((i&3)==0),i==0&&(i+=4),ye[i>>2]=34821223,ye[i+4>>2]=2310721022,ye[0]=1668509029}function P(){if(!B){var i=ra();i==0&&(i+=4);var s=ye[i>>2],l=ye[i+4>>2];(s!=34821223||l!=2310721022)&&$(`Stack overflow! Stack cookie has been overwritten at ${Le(i)}, expected hex dwords 0x89BACDFE and 0x2135467, but received ${Le(l)} ${Le(s)}`),ye[0]!=1668509029&&$("Runtime error: The application has corrupted its heap memory area (address zero)!")}}class T extends Error{}class z extends T{}class K extends T{constructor(s){super(s),this.excPtr=s;const l=xl(s);this.name=l[0],this.message=l[1]}}(()=>{var i=new Int16Array(1),s=new Int8Array(i.buffer);if(i[0]=25459,s[0]!==115||s[1]!==99)throw"Runtime error: expected the system to be little-endian! (Run with -sSUPPORT_BIG_ENDIAN to bypass)"})();function te(i){Object.getOwnPropertyDescriptor(t,i)||Object.defineProperty(t,i,{configurable:!0,set(){$(`Attempt to set \`Module.${i}\` after it has already been processed.  This can happen, for example, when code is injected via '--post-js' rather than '--pre-js'`)}})}function Q(i){return()=>D(!1,`call to '${i}' via reference taken before Wasm module initialization`)}function ue(i){Object.getOwnPropertyDescriptor(t,i)&&$(`\`Module.${i}\` was supplied but \`${i}\` not included in INCOMING_MODULE_JS_API`)}function se(i){return i==="FS_createPath"||i==="FS_createDataFile"||i==="FS_createPreloadedFile"||i==="FS_unlink"||i==="addRunDependency"||i==="FS_createLazyFile"||i==="FS_createDevice"||i==="removeRunDependency"}function ve(i,s){typeof globalThis<"u"&&!Object.getOwnPropertyDescriptor(globalThis,i)&&Object.defineProperty(globalThis,i,{configurable:!0,get(){s()}})}function ne(i,s){ve(i,()=>{De(`\`${i}\` is not longer defined by emscripten. ${s}`)})}ne("buffer","Please use HEAP8.buffer or wasmMemory.buffer"),ne("asm","Please use wasmExports instead");function we(i){ve(i,()=>{var s=`\`${i}\` is a library symbol and not included by default; add it to your library.js __deps or to DEFAULT_LIBRARY_FUNCS_TO_INCLUDE on the command line`,l=i;l.startsWith("_")||(l="$"+i),s+=` (e.g. -sDEFAULT_LIBRARY_FUNCS_TO_INCLUDE='${l}')`,se(i)&&(s+=". Alternatively, forcing filesystem support (-sFORCE_FILESYSTEM) can export this for you"),De(s)}),Pe(i)}function Pe(i){Object.getOwnPropertyDescriptor(t,i)||Object.defineProperty(t,i,{configurable:!0,get(){var s=`'${i}' was not exported. add it to EXPORTED_RUNTIME_METHODS (see the Emscripten FAQ)`;se(i)&&(s+=". Alternatively, forcing filesystem support (-sFORCE_FILESYSTEM) can export this for you"),$(s)}})}var Be,Ze,_t,tt,Qe,ce,he,oe,ye,He,ot,bt,N,xt=!1;function Je(){var i=_t.buffer;tt=new Int8Array(i),ce=new Int16Array(i),Qe=new Uint8Array(i),he=new Uint16Array(i),oe=new Int32Array(i),ye=new Uint32Array(i),He=new Float32Array(i),ot=new Float64Array(i),bt=new BigInt64Array(i),N=new BigUint64Array(i)}D(typeof Int32Array<"u"&&typeof Float64Array<"u"&&Int32Array.prototype.subarray!=null&&Int32Array.prototype.set!=null,"JS engine does not provide full typed array support");function qe(){if(t.preRun)for(typeof t.preRun=="function"&&(t.preRun=[t.preRun]);t.preRun.length;)Se(t.preRun.shift());te("preRun"),ke(V)}function Ne(){D(!xt),xt=!0,P(),!t.noFSInit&&!S.initialized&&S.init(),vi.__wasm_call_ctors(),S.ignorePermissions=!1}function Rt(){if(P(),t.postRun)for(typeof t.postRun=="function"&&(t.postRun=[t.postRun]);t.postRun.length;)et(t.postRun.shift());te("postRun"),ke(be)}var Fe=0,Ye=null,Pt={},St=null;function I(i){var s;Fe++,(s=t.monitorRunDependencies)==null||s.call(t,Fe),i?(D(!Pt[i]),Pt[i]=1,St===null&&typeof setInterval<"u"&&(St=setInterval(()=>{if(B){clearInterval(St),St=null;return}var l=!1;for(var c in Pt)l||(l=!0,U("still waiting on run dependencies:")),U(`dependency: ${c}`);l&&U("(end of list)")},1e4))):U("warning: run dependency added without ID")}function b(i){var l;if(Fe--,(l=t.monitorRunDependencies)==null||l.call(t,Fe),i?(D(Pt[i]),delete Pt[i]):U("warning: run dependency removed without ID"),Fe==0&&(St!==null&&(clearInterval(St),St=null),Ye)){var s=Ye;Ye=null,s()}}function $(i){var l;(l=t.onAbort)==null||l.call(t,i),i="Aborted("+i+")",U(i),B=!0;var s=new WebAssembly.RuntimeError(i);throw Ze==null||Ze(s),s}function ie(i,s){return(...l)=>{D(xt,`native function \`${i}\` called before runtime initialization`);var c=vi[i];return D(c,`exported native function \`${i}\` not found`),D(l.length<=s,`native function \`${i}\` called with ${l.length} args but expects ${s}`),c(...l)}}var fe;function ae(){return t.locateFile?x("mujoco.wasm"):new URL(""+new URL("mujoco-Mp9KyG2b.wasm",import.meta.url).href,import.meta.url).href}function Ve(i){if(i==fe&&L)return new Uint8Array(L);if(R)return R(i);throw"both async and sync fetching of the wasm failed"}async function Me(i){if(!L)try{var s=await y(i);return new Uint8Array(s)}catch{}return Ve(i)}async function Oe(i,s){try{var l=await Me(i),c=await WebAssembly.instantiate(l,s);return c}catch(d){U(`failed to asynchronously prepare wasm: ${d}`),H(fe)&&U(`warning: Loading from a file URI (${fe}) is not supported in most browsers. See https://emscripten.org/docs/getting_started/FAQ.html#how-do-i-run-a-local-webserver-for-testing-why-does-my-program-stall-in-downloading-or-preparing`),$(d)}}async function ze(i,s,l){if(!i&&typeof WebAssembly.instantiateStreaming=="function"&&!H(s)&&!o)try{var c=fetch(s,{credentials:"same-origin"}),d=await WebAssembly.instantiateStreaming(c,l);return d}catch(_){U(`wasm streaming compile failed: ${_}`),U("falling back to ArrayBuffer instantiation")}return Oe(s,l)}function Ee(){return{env:Dl,wasi_snapshot_preview1:Dl}}async function Ce(){function i(M,w){return vi=M.exports,_t=vi.memory,D(_t,"memory not found in wasm exports"),Je(),$r=vi.__indirect_function_table,D($r,"table not found in wasm exports"),Od(vi),b("wasm-instantiate"),vi}I("wasm-instantiate");var s=t;function l(M){return D(t===s,"the Module object should not be replaced during async compilation - perhaps the order of HTML elements is wrong?"),s=null,i(M.instance)}var c=Ee();if(t.instantiateWasm)return new Promise((M,w)=>{try{t.instantiateWasm(c,(F,W)=>{M(i(F,W))})}catch(F){U(`Module.instantiateWasm callback failed with error: ${F}`),w(F)}});fe??(fe=ae());var d=await ze(L,fe,c),_=l(d);return _}class $e{constructor(s){xn(this,"name","ExitStatus");this.message=`Program terminated with exit(${s})`,this.status=s}}var ke=i=>{for(;i.length>0;)i.shift()(t)},be=[],et=i=>be.push(i),V=[],Se=i=>V.push(i),Te=!0,Le=i=>(D(typeof i=="number"),i>>>=0,"0x"+i.toString(16).padStart(8,"0")),G=i=>wl(i),k=()=>Al(),De=i=>{De.shown||(De.shown={}),De.shown[i]||(De.shown[i]=1,o&&(i="warning: "+i),U(i))},Ke=typeof TextDecoder<"u"?new TextDecoder:void 0,pt=(i,s=0,l=NaN)=>{for(var c=s+l,d=s;i[d]&&!(d>=c);)++d;if(d-s>16&&i.buffer&&Ke)return Ke.decode(i.subarray(s,d));for(var _="";s<d;){var M=i[s++];if(!(M&128)){_+=String.fromCharCode(M);continue}var w=i[s++]&63;if((M&224)==192){_+=String.fromCharCode((M&31)<<6|w);continue}var F=i[s++]&63;if((M&240)==224?M=(M&15)<<12|w<<6|F:((M&248)!=240&&De("Invalid UTF-8 leading byte "+Le(M)+" encountered when deserializing a UTF-8 string in wasm memory to a JS string!"),M=(M&7)<<18|w<<12|F<<6|i[s++]&63),M<65536)_+=String.fromCharCode(M);else{var W=M-65536;_+=String.fromCharCode(55296|W>>10,56320|W&1023)}}return _},rt=(i,s)=>(D(typeof i=="number",`UTF8ToString expects a number (got ${typeof i})`),i?pt(Qe,i,s):""),gn=(i,s,l,c)=>$(`Assertion failed: ${rt(i)}, at: `+[s?rt(s):"unknown filename",l,c?rt(c):"unknown function"]),Nt=[],di=0,On=i=>{var s=new kn(i);return s.get_caught()||(s.set_caught(!0),di--),s.set_rethrown(!1),Nt.push(s),Qr(i),Pl(i)},lr=()=>{if(!Nt.length)return 0;var i=Nt[Nt.length-1];return Qr(i.excPtr),i.excPtr},an=0,Ir=()=>{ge(0,0),D(Nt.length>0);var i=Nt.pop();sa(i.excPtr),an=0};class kn{constructor(s){this.excPtr=s,this.ptr=s-24}set_type(s){ye[this.ptr+4>>2]=s}get_type(){return ye[this.ptr+4>>2]}set_destructor(s){ye[this.ptr+8>>2]=s}get_destructor(){return ye[this.ptr+8>>2]}set_caught(s){s=s?1:0,tt[this.ptr+12]=s}get_caught(){return tt[this.ptr+12]!=0}set_rethrown(s){s=s?1:0,tt[this.ptr+13]=s}get_rethrown(){return tt[this.ptr+13]!=0}init(s,l){this.set_adjusted_ptr(0),this.set_type(s),this.set_destructor(l)}set_adjusted_ptr(s){ye[this.ptr+16>>2]=s}get_adjusted_ptr(){return ye[this.ptr+16>>2]}}var fi=i=>Ml(i),Kn=i=>{var s=an==null?void 0:an.excPtr;if(!s)return fi(0),0;var l=new kn(s);l.set_adjusted_ptr(s);var c=l.get_type();if(!c)return fi(0),s;for(var d of i){if(d===0||d===c)break;var _=l.ptr+16;if(Cl(d,c,_))return fi(d),s}return fi(c),s},Ur=()=>Kn([]),Nr=i=>Kn([i]),Vs=(i,s)=>Kn([i,s]),Or=()=>{var i=Nt.pop();i||$("no exception to throw");var s=i.excPtr;throw i.get_rethrown()||(Nt.push(i),i.set_rethrown(!0),i.set_caught(!1),di++),an=new K(s),an},Gs=i=>{if(i){var s=new kn(i);Nt.push(s),s.set_rethrown(!0),Or()}},Ws=(i,s,l)=>{var c=new kn(i);throw c.init(s,l),an=new K(i),di++,an},Xs=()=>di,$s=i=>{throw an||(an=new K(i)),an},A={isAbs:i=>i.charAt(0)==="/",splitPath:i=>{var s=/^(\/?|)([\s\S]*?)((?:\.{1,2}|[^\/]+?|)(\.[^.\/]*|))(?:[\/]*)$/;return s.exec(i).slice(1)},normalizeArray:(i,s)=>{for(var l=0,c=i.length-1;c>=0;c--){var d=i[c];d==="."?i.splice(c,1):d===".."?(i.splice(c,1),l++):l&&(i.splice(c,1),l--)}if(s)for(;l;l--)i.unshift("..");return i},normalize:i=>{var s=A.isAbs(i),l=i.slice(-1)==="/";return i=A.normalizeArray(i.split("/").filter(c=>!!c),!s).join("/"),!i&&!s&&(i="."),i&&l&&(i+="/"),(s?"/":"")+i},dirname:i=>{var s=A.splitPath(i),l=s[0],c=s[1];return!l&&!c?".":(c&&(c=c.slice(0,-1)),l+c)},basename:i=>i&&i.match(/([^\/]+|\/)\/*$/)[1],join:(...i)=>A.normalize(i.join("/")),join2:(i,s)=>A.normalize(i+"/"+s)},X=()=>{if(o){var i=h("crypto");return s=>i.randomFillSync(s)}return s=>crypto.getRandomValues(s)},ee=i=>{(ee=X())(i)},J={resolve:(...i)=>{for(var s="",l=!1,c=i.length-1;c>=-1&&!l;c--){var d=c>=0?i[c]:S.cwd();if(typeof d!="string")throw new TypeError("Arguments to path.resolve must be strings");if(!d)return"";s=d+"/"+s,l=A.isAbs(d)}return s=A.normalizeArray(s.split("/").filter(_=>!!_),!l).join("/"),(l?"/":"")+s||"."},relative:(i,s)=>{i=J.resolve(i).slice(1),s=J.resolve(s).slice(1);function l(W){for(var Z=0;Z<W.length&&W[Z]==="";Z++);for(var le=W.length-1;le>=0&&W[le]==="";le--);return Z>le?[]:W.slice(Z,le-Z+1)}for(var c=l(i.split("/")),d=l(s.split("/")),_=Math.min(c.length,d.length),M=_,w=0;w<_;w++)if(c[w]!==d[w]){M=w;break}for(var F=[],w=M;w<c.length;w++)F.push("..");return F=F.concat(d.slice(M)),F.join("/")}},j=[],me=i=>{for(var s=0,l=0;l<i.length;++l){var c=i.charCodeAt(l);c<=127?s++:c<=2047?s+=2:c>=55296&&c<=57343?(s+=4,++l):s+=3}return s},Ae=(i,s,l,c)=>{if(D(typeof i=="string",`stringToUTF8Array expects a string (got ${typeof i})`),!(c>0))return 0;for(var d=l,_=l+c-1,M=0;M<i.length;++M){var w=i.codePointAt(M);if(w<=127){if(l>=_)break;s[l++]=w}else if(w<=2047){if(l+1>=_)break;s[l++]=192|w>>6,s[l++]=128|w&63}else if(w<=65535){if(l+2>=_)break;s[l++]=224|w>>12,s[l++]=128|w>>6&63,s[l++]=128|w&63}else{if(l+3>=_)break;w>1114111&&De("Invalid Unicode code point "+Le(w)+" encountered when serializing a JS string to a UTF-8 string in wasm memory! (Valid unicode code points should be in range 0-0x10FFFF)."),s[l++]=240|w>>18,s[l++]=128|w>>12&63,s[l++]=128|w>>6&63,s[l++]=128|w&63,M++}}return s[l]=0,l-d},Ue=(i,s,l)=>{var c=me(i)+1,d=new Array(c),_=Ae(i,d,0,d.length);return d.length=_,d},Ie=()=>{if(!j.length){var i=null;if(o){var s=256,l=Buffer.alloc(s),c=0,d=process.stdin.fd;try{c=m.readSync(d,l,0,s)}catch(_){if(_.toString().includes("EOF"))c=0;else throw _}c>0&&(i=l.slice(0,c).toString("utf-8"))}else typeof window<"u"&&typeof window.prompt=="function"&&(i=window.prompt("Input: "),i!==null&&(i+=`
`));if(!i)return null;j=Ue(i)}return j.shift()},Ge={ttys:[],init(){},shutdown(){},register(i,s){Ge.ttys[i]={input:[],output:[],ops:s},S.registerDevice(i,Ge.stream_ops)},stream_ops:{open(i){var s=Ge.ttys[i.node.rdev];if(!s)throw new S.ErrnoError(43);i.tty=s,i.seekable=!1},close(i){i.tty.ops.fsync(i.tty)},fsync(i){i.tty.ops.fsync(i.tty)},read(i,s,l,c,d){if(!i.tty||!i.tty.ops.get_char)throw new S.ErrnoError(60);for(var _=0,M=0;M<c;M++){var w;try{w=i.tty.ops.get_char(i.tty)}catch{throw new S.ErrnoError(29)}if(w===void 0&&_===0)throw new S.ErrnoError(6);if(w==null)break;_++,s[l+M]=w}return _&&(i.node.atime=Date.now()),_},write(i,s,l,c,d){if(!i.tty||!i.tty.ops.put_char)throw new S.ErrnoError(60);try{for(var _=0;_<c;_++)i.tty.ops.put_char(i.tty,s[l+_])}catch{throw new S.ErrnoError(29)}return c&&(i.node.mtime=i.node.ctime=Date.now()),_}},default_tty_ops:{get_char(i){return Ie()},put_char(i,s){s===null||s===10?(O(pt(i.output)),i.output=[]):s!=0&&i.output.push(s)},fsync(i){var s;((s=i.output)==null?void 0:s.length)>0&&(O(pt(i.output)),i.output=[])},ioctl_tcgets(i){return{c_iflag:25856,c_oflag:5,c_cflag:191,c_lflag:35387,c_cc:[3,28,127,21,4,0,1,0,17,19,26,0,18,15,23,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]}},ioctl_tcsets(i,s,l){return 0},ioctl_tiocgwinsz(i){return[24,80]}},default_tty1_ops:{put_char(i,s){s===null||s===10?(U(pt(i.output)),i.output=[]):s!=0&&i.output.push(s)},fsync(i){var s;((s=i.output)==null?void 0:s.length)>0&&(U(pt(i.output)),i.output=[])}}},je=i=>{$("internal error: mmapAlloc called but `emscripten_builtin_memalign` native symbol not exported")},_e={ops_table:null,mount(i){return _e.createNode(null,"/",16895,0)},createNode(i,s,l,c){if(S.isBlkdev(l)||S.isFIFO(l))throw new S.ErrnoError(63);_e.ops_table||(_e.ops_table={dir:{node:{getattr:_e.node_ops.getattr,setattr:_e.node_ops.setattr,lookup:_e.node_ops.lookup,mknod:_e.node_ops.mknod,rename:_e.node_ops.rename,unlink:_e.node_ops.unlink,rmdir:_e.node_ops.rmdir,readdir:_e.node_ops.readdir,symlink:_e.node_ops.symlink},stream:{llseek:_e.stream_ops.llseek}},file:{node:{getattr:_e.node_ops.getattr,setattr:_e.node_ops.setattr},stream:{llseek:_e.stream_ops.llseek,read:_e.stream_ops.read,write:_e.stream_ops.write,mmap:_e.stream_ops.mmap,msync:_e.stream_ops.msync}},link:{node:{getattr:_e.node_ops.getattr,setattr:_e.node_ops.setattr,readlink:_e.node_ops.readlink},stream:{}},chrdev:{node:{getattr:_e.node_ops.getattr,setattr:_e.node_ops.setattr},stream:S.chrdev_stream_ops}});var d=S.createNode(i,s,l,c);return S.isDir(d.mode)?(d.node_ops=_e.ops_table.dir.node,d.stream_ops=_e.ops_table.dir.stream,d.contents={}):S.isFile(d.mode)?(d.node_ops=_e.ops_table.file.node,d.stream_ops=_e.ops_table.file.stream,d.usedBytes=0,d.contents=null):S.isLink(d.mode)?(d.node_ops=_e.ops_table.link.node,d.stream_ops=_e.ops_table.link.stream):S.isChrdev(d.mode)&&(d.node_ops=_e.ops_table.chrdev.node,d.stream_ops=_e.ops_table.chrdev.stream),d.atime=d.mtime=d.ctime=Date.now(),i&&(i.contents[s]=d,i.atime=i.mtime=i.ctime=d.atime),d},getFileDataAsTypedArray(i){return i.contents?i.contents.subarray?i.contents.subarray(0,i.usedBytes):new Uint8Array(i.contents):new Uint8Array(0)},expandFileStorage(i,s){var l=i.contents?i.contents.length:0;if(!(l>=s)){var c=1024*1024;s=Math.max(s,l*(l<c?2:1.125)>>>0),l!=0&&(s=Math.max(s,256));var d=i.contents;i.contents=new Uint8Array(s),i.usedBytes>0&&i.contents.set(d.subarray(0,i.usedBytes),0)}},resizeFileStorage(i,s){if(i.usedBytes!=s)if(s==0)i.contents=null,i.usedBytes=0;else{var l=i.contents;i.contents=new Uint8Array(s),l&&i.contents.set(l.subarray(0,Math.min(s,i.usedBytes))),i.usedBytes=s}},node_ops:{getattr(i){var s={};return s.dev=S.isChrdev(i.mode)?i.id:1,s.ino=i.id,s.mode=i.mode,s.nlink=1,s.uid=0,s.gid=0,s.rdev=i.rdev,S.isDir(i.mode)?s.size=4096:S.isFile(i.mode)?s.size=i.usedBytes:S.isLink(i.mode)?s.size=i.link.length:s.size=0,s.atime=new Date(i.atime),s.mtime=new Date(i.mtime),s.ctime=new Date(i.ctime),s.blksize=4096,s.blocks=Math.ceil(s.size/s.blksize),s},setattr(i,s){for(const l of["mode","atime","mtime","ctime"])s[l]!=null&&(i[l]=s[l]);s.size!==void 0&&_e.resizeFileStorage(i,s.size)},lookup(i,s){throw new S.ErrnoError(44)},mknod(i,s,l,c){return _e.createNode(i,s,l,c)},rename(i,s,l){var c;try{c=S.lookupNode(s,l)}catch{}if(c){if(S.isDir(i.mode))for(var d in c.contents)throw new S.ErrnoError(55);S.hashRemoveNode(c)}delete i.parent.contents[i.name],s.contents[l]=i,i.name=l,s.ctime=s.mtime=i.parent.ctime=i.parent.mtime=Date.now()},unlink(i,s){delete i.contents[s],i.ctime=i.mtime=Date.now()},rmdir(i,s){var l=S.lookupNode(i,s);for(var c in l.contents)throw new S.ErrnoError(55);delete i.contents[s],i.ctime=i.mtime=Date.now()},readdir(i){return[".","..",...Object.keys(i.contents)]},symlink(i,s,l){var c=_e.createNode(i,s,41471,0);return c.link=l,c},readlink(i){if(!S.isLink(i.mode))throw new S.ErrnoError(28);return i.link}},stream_ops:{read(i,s,l,c,d){var _=i.node.contents;if(d>=i.node.usedBytes)return 0;var M=Math.min(i.node.usedBytes-d,c);if(D(M>=0),M>8&&_.subarray)s.set(_.subarray(d,d+M),l);else for(var w=0;w<M;w++)s[l+w]=_[d+w];return M},write(i,s,l,c,d,_){if(D(!(s instanceof ArrayBuffer)),s.buffer===tt.buffer&&(_=!1),!c)return 0;var M=i.node;if(M.mtime=M.ctime=Date.now(),s.subarray&&(!M.contents||M.contents.subarray)){if(_)return D(d===0,"canOwn must imply no weird position inside the file"),M.contents=s.subarray(l,l+c),M.usedBytes=c,c;if(M.usedBytes===0&&d===0)return M.contents=s.slice(l,l+c),M.usedBytes=c,c;if(d+c<=M.usedBytes)return M.contents.set(s.subarray(l,l+c),d),c}if(_e.expandFileStorage(M,d+c),M.contents.subarray&&s.subarray)M.contents.set(s.subarray(l,l+c),d);else for(var w=0;w<c;w++)M.contents[d+w]=s[l+w];return M.usedBytes=Math.max(M.usedBytes,d+c),c},llseek(i,s,l){var c=s;if(l===1?c+=i.position:l===2&&S.isFile(i.node.mode)&&(c+=i.node.usedBytes),c<0)throw new S.ErrnoError(28);return c},mmap(i,s,l,c,d){if(!S.isFile(i.node.mode))throw new S.ErrnoError(43);var _,M,w=i.node.contents;if(!(d&2)&&w&&w.buffer===tt.buffer)M=!1,_=w.byteOffset;else{if(M=!0,_=je(),!_)throw new S.ErrnoError(48);w&&((l>0||l+s<w.length)&&(w.subarray?w=w.subarray(l,l+s):w=Array.prototype.slice.call(w,l,l+s)),tt.set(w,_))}return{ptr:_,allocated:M}},msync(i,s,l,c,d){return _e.stream_ops.write(i,s,0,c,l,!1),0}}},lt=async i=>{var s=await y(i);return D(s,`Loading data file "${i}" failed (no arrayBuffer).`),new Uint8Array(s)},vt=(...i)=>S.createDataFile(...i),Ft=i=>{for(var s=i;;){if(!Pt[i])return i;i=s+Math.random()}},Mt=[],yt=(i,s,l,c)=>{typeof Browser<"u"&&Browser.init();var d=!1;return Mt.forEach(_=>{d||_.canHandle(s)&&(_.handle(i,s,l,c),d=!0)}),d},Xe=(i,s,l,c,d,_,M,w,F,W)=>{var Z=s?J.resolve(A.join2(i,s)):i,le=Ft(`cp ${Z}`);function de(re){function pe(We){W==null||W(),w||vt(i,s,We,c,d,F),_==null||_(),b(le)}yt(re,Z,pe,()=>{M==null||M(),b(le)})||pe(re)}I(le),typeof l=="string"?lt(l).then(de,M):de(l)},Dt=i=>{var s={r:0,"r+":2,w:577,"w+":578,a:1089,"a+":1090},l=s[i];if(typeof l>"u")throw new Error(`Unknown file open mode: ${i}`);return l},ht=(i,s)=>{var l=0;return i&&(l|=365),s&&(l|=146),l},tn=i=>rt(yl(i)),Bn={EPERM:63,ENOENT:44,ESRCH:71,EINTR:27,EIO:29,ENXIO:60,E2BIG:1,ENOEXEC:45,EBADF:8,ECHILD:12,EAGAIN:6,EWOULDBLOCK:6,ENOMEM:48,EACCES:2,EFAULT:21,ENOTBLK:105,EBUSY:10,EEXIST:20,EXDEV:75,ENODEV:43,ENOTDIR:54,EISDIR:31,EINVAL:28,ENFILE:41,EMFILE:33,ENOTTY:59,ETXTBSY:74,EFBIG:22,ENOSPC:51,ESPIPE:70,EROFS:69,EMLINK:34,EPIPE:64,EDOM:18,ERANGE:68,ENOMSG:49,EIDRM:24,ECHRNG:106,EL2NSYNC:156,EL3HLT:107,EL3RST:108,ELNRNG:109,EUNATCH:110,ENOCSI:111,EL2HLT:112,EDEADLK:16,ENOLCK:46,EBADE:113,EBADR:114,EXFULL:115,ENOANO:104,EBADRQC:103,EBADSLT:102,EDEADLOCK:16,EBFONT:101,ENOSTR:100,ENODATA:116,ETIME:117,ENOSR:118,ENONET:119,ENOPKG:120,EREMOTE:121,ENOLINK:47,EADV:122,ESRMNT:123,ECOMM:124,EPROTO:65,EMULTIHOP:36,EDOTDOT:125,EBADMSG:9,ENOTUNIQ:126,EBADFD:127,EREMCHG:128,ELIBACC:129,ELIBBAD:130,ELIBSCN:131,ELIBMAX:132,ELIBEXEC:133,ENOSYS:52,ENOTEMPTY:55,ENAMETOOLONG:37,ELOOP:32,EOPNOTSUPP:138,EPFNOSUPPORT:139,ECONNRESET:15,ENOBUFS:42,EAFNOSUPPORT:5,EPROTOTYPE:67,ENOTSOCK:57,ENOPROTOOPT:50,ESHUTDOWN:140,ECONNREFUSED:14,EADDRINUSE:3,ECONNABORTED:13,ENETUNREACH:40,ENETDOWN:38,ETIMEDOUT:73,EHOSTDOWN:142,EHOSTUNREACH:23,EINPROGRESS:26,EALREADY:7,EDESTADDRREQ:17,EMSGSIZE:35,EPROTONOSUPPORT:66,ESOCKTNOSUPPORT:137,EADDRNOTAVAIL:4,ENETRESET:39,EISCONN:30,ENOTCONN:53,ETOOMANYREFS:141,EUSERS:136,EDQUOT:19,ESTALE:72,ENOTSUP:138,ENOMEDIUM:148,EILSEQ:25,EOVERFLOW:61,ECANCELED:11,ENOTRECOVERABLE:56,EOWNERDEAD:62,ESTRPIPE:135},S={root:null,mounts:[],devices:{},streams:[],nextInode:1,nameTable:null,currentPath:"/",initialized:!1,ignorePermissions:!0,filesystems:null,syncFSRequests:0,readFiles:{},ErrnoError:class extends Error{constructor(s){super(xt?tn(s):"");xn(this,"name","ErrnoError");this.errno=s;for(var l in Bn)if(Bn[l]===s){this.code=l;break}}},FSStream:class{constructor(){xn(this,"shared",{})}get object(){return this.node}set object(i){this.node=i}get isRead(){return(this.flags&2097155)!==1}get isWrite(){return(this.flags&2097155)!==0}get isAppend(){return this.flags&1024}get flags(){return this.shared.flags}set flags(i){this.shared.flags=i}get position(){return this.shared.position}set position(i){this.shared.position=i}},FSNode:class{constructor(i,s,l,c){xn(this,"node_ops",{});xn(this,"stream_ops",{});xn(this,"readMode",365);xn(this,"writeMode",146);xn(this,"mounted",null);i||(i=this),this.parent=i,this.mount=i.mount,this.id=S.nextInode++,this.name=s,this.mode=l,this.rdev=c,this.atime=this.mtime=this.ctime=Date.now()}get read(){return(this.mode&this.readMode)===this.readMode}set read(i){i?this.mode|=this.readMode:this.mode&=~this.readMode}get write(){return(this.mode&this.writeMode)===this.writeMode}set write(i){i?this.mode|=this.writeMode:this.mode&=~this.writeMode}get isFolder(){return S.isDir(this.mode)}get isDevice(){return S.isChrdev(this.mode)}},lookupPath(i,s={}){if(!i)throw new S.ErrnoError(44);s.follow_mount??(s.follow_mount=!0),A.isAbs(i)||(i=S.cwd()+"/"+i);e:for(var l=0;l<40;l++){for(var c=i.split("/").filter(W=>!!W),d=S.root,_="/",M=0;M<c.length;M++){var w=M===c.length-1;if(w&&s.parent)break;if(c[M]!=="."){if(c[M]===".."){if(_=A.dirname(_),S.isRoot(d)){i=_+"/"+c.slice(M+1).join("/");continue e}else d=d.parent;continue}_=A.join2(_,c[M]);try{d=S.lookupNode(d,c[M])}catch(W){if((W==null?void 0:W.errno)===44&&w&&s.noent_okay)return{path:_};throw W}if(S.isMountpoint(d)&&(!w||s.follow_mount)&&(d=d.mounted.root),S.isLink(d.mode)&&(!w||s.follow)){if(!d.node_ops.readlink)throw new S.ErrnoError(52);var F=d.node_ops.readlink(d);A.isAbs(F)||(F=A.dirname(_)+"/"+F),i=F+"/"+c.slice(M+1).join("/");continue e}}}return{path:_,node:d}}throw new S.ErrnoError(32)},getPath(i){for(var s;;){if(S.isRoot(i)){var l=i.mount.mountpoint;return s?l[l.length-1]!=="/"?`${l}/${s}`:l+s:l}s=s?`${i.name}/${s}`:i.name,i=i.parent}},hashName(i,s){for(var l=0,c=0;c<s.length;c++)l=(l<<5)-l+s.charCodeAt(c)|0;return(i+l>>>0)%S.nameTable.length},hashAddNode(i){var s=S.hashName(i.parent.id,i.name);i.name_next=S.nameTable[s],S.nameTable[s]=i},hashRemoveNode(i){var s=S.hashName(i.parent.id,i.name);if(S.nameTable[s]===i)S.nameTable[s]=i.name_next;else for(var l=S.nameTable[s];l;){if(l.name_next===i){l.name_next=i.name_next;break}l=l.name_next}},lookupNode(i,s){var l=S.mayLookup(i);if(l)throw new S.ErrnoError(l);for(var c=S.hashName(i.id,s),d=S.nameTable[c];d;d=d.name_next){var _=d.name;if(d.parent.id===i.id&&_===s)return d}return S.lookup(i,s)},createNode(i,s,l,c){D(typeof i=="object");var d=new S.FSNode(i,s,l,c);return S.hashAddNode(d),d},destroyNode(i){S.hashRemoveNode(i)},isRoot(i){return i===i.parent},isMountpoint(i){return!!i.mounted},isFile(i){return(i&61440)===32768},isDir(i){return(i&61440)===16384},isLink(i){return(i&61440)===40960},isChrdev(i){return(i&61440)===8192},isBlkdev(i){return(i&61440)===24576},isFIFO(i){return(i&61440)===4096},isSocket(i){return(i&49152)===49152},flagsToPermissionString(i){var s=["r","w","rw"][i&3];return i&512&&(s+="w"),s},nodePermissions(i,s){return S.ignorePermissions?0:s.includes("r")&&!(i.mode&292)||s.includes("w")&&!(i.mode&146)||s.includes("x")&&!(i.mode&73)?2:0},mayLookup(i){if(!S.isDir(i.mode))return 54;var s=S.nodePermissions(i,"x");return s||(i.node_ops.lookup?0:2)},mayCreate(i,s){if(!S.isDir(i.mode))return 54;try{var l=S.lookupNode(i,s);return 20}catch{}return S.nodePermissions(i,"wx")},mayDelete(i,s,l){var c;try{c=S.lookupNode(i,s)}catch(_){return _.errno}var d=S.nodePermissions(i,"wx");if(d)return d;if(l){if(!S.isDir(c.mode))return 54;if(S.isRoot(c)||S.getPath(c)===S.cwd())return 10}else if(S.isDir(c.mode))return 31;return 0},mayOpen(i,s){return i?S.isLink(i.mode)?32:S.isDir(i.mode)&&(S.flagsToPermissionString(s)!=="r"||s&576)?31:S.nodePermissions(i,S.flagsToPermissionString(s)):44},checkOpExists(i,s){if(!i)throw new S.ErrnoError(s);return i},MAX_OPEN_FDS:4096,nextfd(){for(var i=0;i<=S.MAX_OPEN_FDS;i++)if(!S.streams[i])return i;throw new S.ErrnoError(33)},getStreamChecked(i){var s=S.getStream(i);if(!s)throw new S.ErrnoError(8);return s},getStream:i=>S.streams[i],createStream(i,s=-1){return D(s>=-1),i=Object.assign(new S.FSStream,i),s==-1&&(s=S.nextfd()),i.fd=s,S.streams[s]=i,i},closeStream(i){S.streams[i]=null},dupStream(i,s=-1){var c,d;var l=S.createStream(i,s);return(d=(c=l.stream_ops)==null?void 0:c.dup)==null||d.call(c,l),l},doSetAttr(i,s,l){var c=i==null?void 0:i.stream_ops.setattr,d=c?i:s;c??(c=s.node_ops.setattr),S.checkOpExists(c,63),c(d,l)},chrdev_stream_ops:{open(i){var l,c;var s=S.getDevice(i.node.rdev);i.stream_ops=s.stream_ops,(c=(l=i.stream_ops).open)==null||c.call(l,i)},llseek(){throw new S.ErrnoError(70)}},major:i=>i>>8,minor:i=>i&255,makedev:(i,s)=>i<<8|s,registerDevice(i,s){S.devices[i]={stream_ops:s}},getDevice:i=>S.devices[i],getMounts(i){for(var s=[],l=[i];l.length;){var c=l.pop();s.push(c),l.push(...c.mounts)}return s},syncfs(i,s){typeof i=="function"&&(s=i,i=!1),S.syncFSRequests++,S.syncFSRequests>1&&U(`warning: ${S.syncFSRequests} FS.syncfs operations in flight at once, probably just doing extra work`);var l=S.getMounts(S.root.mount),c=0;function d(M){return D(S.syncFSRequests>0),S.syncFSRequests--,s(M)}function _(M){if(M)return _.errored?void 0:(_.errored=!0,d(M));++c>=l.length&&d(null)}l.forEach(M=>{if(!M.type.syncfs)return _(null);M.type.syncfs(M,i,_)})},mount(i,s,l){if(typeof i=="string")throw i;var c=l==="/",d=!l,_;if(c&&S.root)throw new S.ErrnoError(10);if(!c&&!d){var M=S.lookupPath(l,{follow_mount:!1});if(l=M.path,_=M.node,S.isMountpoint(_))throw new S.ErrnoError(10);if(!S.isDir(_.mode))throw new S.ErrnoError(54)}var w={type:i,opts:s,mountpoint:l,mounts:[]},F=i.mount(w);return F.mount=w,w.root=F,c?S.root=F:_&&(_.mounted=w,_.mount&&_.mount.mounts.push(w)),F},unmount(i){var s=S.lookupPath(i,{follow_mount:!1});if(!S.isMountpoint(s.node))throw new S.ErrnoError(28);var l=s.node,c=l.mounted,d=S.getMounts(c);Object.keys(S.nameTable).forEach(M=>{for(var w=S.nameTable[M];w;){var F=w.name_next;d.includes(w.mount)&&S.destroyNode(w),w=F}}),l.mounted=null;var _=l.mount.mounts.indexOf(c);D(_!==-1),l.mount.mounts.splice(_,1)},lookup(i,s){return i.node_ops.lookup(i,s)},mknod(i,s,l){var c=S.lookupPath(i,{parent:!0}),d=c.node,_=A.basename(i);if(!_)throw new S.ErrnoError(28);if(_==="."||_==="..")throw new S.ErrnoError(20);var M=S.mayCreate(d,_);if(M)throw new S.ErrnoError(M);if(!d.node_ops.mknod)throw new S.ErrnoError(63);return d.node_ops.mknod(d,_,s,l)},statfs(i){return S.statfsNode(S.lookupPath(i,{follow:!0}).node)},statfsStream(i){return S.statfsNode(i.node)},statfsNode(i){var s={bsize:4096,frsize:4096,blocks:1e6,bfree:5e5,bavail:5e5,files:S.nextInode,ffree:S.nextInode-1,fsid:42,flags:2,namelen:255};return i.node_ops.statfs&&Object.assign(s,i.node_ops.statfs(i.mount.opts.root)),s},create(i,s=438){return s&=4095,s|=32768,S.mknod(i,s,0)},mkdir(i,s=511){return s&=1023,s|=16384,S.mknod(i,s,0)},mkdirTree(i,s){var l=i.split("/"),c="";for(var d of l)if(d){(c||A.isAbs(i))&&(c+="/"),c+=d;try{S.mkdir(c,s)}catch(_){if(_.errno!=20)throw _}}},mkdev(i,s,l){return typeof l>"u"&&(l=s,s=438),s|=8192,S.mknod(i,s,l)},symlink(i,s){if(!J.resolve(i))throw new S.ErrnoError(44);var l=S.lookupPath(s,{parent:!0}),c=l.node;if(!c)throw new S.ErrnoError(44);var d=A.basename(s),_=S.mayCreate(c,d);if(_)throw new S.ErrnoError(_);if(!c.node_ops.symlink)throw new S.ErrnoError(63);return c.node_ops.symlink(c,d,i)},rename(i,s){var l=A.dirname(i),c=A.dirname(s),d=A.basename(i),_=A.basename(s),M,w,F;if(M=S.lookupPath(i,{parent:!0}),w=M.node,M=S.lookupPath(s,{parent:!0}),F=M.node,!w||!F)throw new S.ErrnoError(44);if(w.mount!==F.mount)throw new S.ErrnoError(75);var W=S.lookupNode(w,d),Z=J.relative(i,c);if(Z.charAt(0)!==".")throw new S.ErrnoError(28);if(Z=J.relative(s,l),Z.charAt(0)!==".")throw new S.ErrnoError(55);var le;try{le=S.lookupNode(F,_)}catch{}if(W!==le){var de=S.isDir(W.mode),re=S.mayDelete(w,d,de);if(re)throw new S.ErrnoError(re);if(re=le?S.mayDelete(F,_,de):S.mayCreate(F,_),re)throw new S.ErrnoError(re);if(!w.node_ops.rename)throw new S.ErrnoError(63);if(S.isMountpoint(W)||le&&S.isMountpoint(le))throw new S.ErrnoError(10);if(F!==w&&(re=S.nodePermissions(w,"w"),re))throw new S.ErrnoError(re);S.hashRemoveNode(W);try{w.node_ops.rename(W,F,_),W.parent=F}catch(pe){throw pe}finally{S.hashAddNode(W)}}},rmdir(i){var s=S.lookupPath(i,{parent:!0}),l=s.node,c=A.basename(i),d=S.lookupNode(l,c),_=S.mayDelete(l,c,!0);if(_)throw new S.ErrnoError(_);if(!l.node_ops.rmdir)throw new S.ErrnoError(63);if(S.isMountpoint(d))throw new S.ErrnoError(10);l.node_ops.rmdir(l,c),S.destroyNode(d)},readdir(i){var s=S.lookupPath(i,{follow:!0}),l=s.node,c=S.checkOpExists(l.node_ops.readdir,54);return c(l)},unlink(i){var s=S.lookupPath(i,{parent:!0}),l=s.node;if(!l)throw new S.ErrnoError(44);var c=A.basename(i),d=S.lookupNode(l,c),_=S.mayDelete(l,c,!1);if(_)throw new S.ErrnoError(_);if(!l.node_ops.unlink)throw new S.ErrnoError(63);if(S.isMountpoint(d))throw new S.ErrnoError(10);l.node_ops.unlink(l,c),S.destroyNode(d)},readlink(i){var s=S.lookupPath(i),l=s.node;if(!l)throw new S.ErrnoError(44);if(!l.node_ops.readlink)throw new S.ErrnoError(28);return l.node_ops.readlink(l)},stat(i,s){var l=S.lookupPath(i,{follow:!s}),c=l.node,d=S.checkOpExists(c.node_ops.getattr,63);return d(c)},fstat(i){var s=S.getStreamChecked(i),l=s.node,c=s.stream_ops.getattr,d=c?s:l;return c??(c=l.node_ops.getattr),S.checkOpExists(c,63),c(d)},lstat(i){return S.stat(i,!0)},doChmod(i,s,l,c){S.doSetAttr(i,s,{mode:l&4095|s.mode&-4096,ctime:Date.now(),dontFollow:c})},chmod(i,s,l){var c;if(typeof i=="string"){var d=S.lookupPath(i,{follow:!l});c=d.node}else c=i;S.doChmod(null,c,s,l)},lchmod(i,s){S.chmod(i,s,!0)},fchmod(i,s){var l=S.getStreamChecked(i);S.doChmod(l,l.node,s,!1)},doChown(i,s,l){S.doSetAttr(i,s,{timestamp:Date.now(),dontFollow:l})},chown(i,s,l,c){var d;if(typeof i=="string"){var _=S.lookupPath(i,{follow:!c});d=_.node}else d=i;S.doChown(null,d,c)},lchown(i,s,l){S.chown(i,s,l,!0)},fchown(i,s,l){var c=S.getStreamChecked(i);S.doChown(c,c.node,!1)},doTruncate(i,s,l){if(S.isDir(s.mode))throw new S.ErrnoError(31);if(!S.isFile(s.mode))throw new S.ErrnoError(28);var c=S.nodePermissions(s,"w");if(c)throw new S.ErrnoError(c);S.doSetAttr(i,s,{size:l,timestamp:Date.now()})},truncate(i,s){if(s<0)throw new S.ErrnoError(28);var l;if(typeof i=="string"){var c=S.lookupPath(i,{follow:!0});l=c.node}else l=i;S.doTruncate(null,l,s)},ftruncate(i,s){var l=S.getStreamChecked(i);if(s<0||(l.flags&2097155)===0)throw new S.ErrnoError(28);S.doTruncate(l,l.node,s)},utime(i,s,l){var c=S.lookupPath(i,{follow:!0}),d=c.node,_=S.checkOpExists(d.node_ops.setattr,63);_(d,{atime:s,mtime:l})},open(i,s,l=438){if(i==="")throw new S.ErrnoError(44);s=typeof s=="string"?Dt(s):s,s&64?l=l&4095|32768:l=0;var c,d;if(typeof i=="object")c=i;else{d=i.endsWith("/");var _=S.lookupPath(i,{follow:!(s&131072),noent_okay:!0});c=_.node,i=_.path}var M=!1;if(s&64)if(c){if(s&128)throw new S.ErrnoError(20)}else{if(d)throw new S.ErrnoError(31);c=S.mknod(i,l|511,0),M=!0}if(!c)throw new S.ErrnoError(44);if(S.isChrdev(c.mode)&&(s&=-513),s&65536&&!S.isDir(c.mode))throw new S.ErrnoError(54);if(!M){var w=S.mayOpen(c,s);if(w)throw new S.ErrnoError(w)}s&512&&!M&&S.truncate(c,0),s&=-131713;var F=S.createStream({node:c,path:S.getPath(c),flags:s,seekable:!0,position:0,stream_ops:c.stream_ops,ungotten:[],error:!1});return F.stream_ops.open&&F.stream_ops.open(F),M&&S.chmod(c,l&511),t.logReadFiles&&!(s&1)&&(i in S.readFiles||(S.readFiles[i]=1)),F},close(i){if(S.isClosed(i))throw new S.ErrnoError(8);i.getdents&&(i.getdents=null);try{i.stream_ops.close&&i.stream_ops.close(i)}catch(s){throw s}finally{S.closeStream(i.fd)}i.fd=null},isClosed(i){return i.fd===null},llseek(i,s,l){if(S.isClosed(i))throw new S.ErrnoError(8);if(!i.seekable||!i.stream_ops.llseek)throw new S.ErrnoError(70);if(l!=0&&l!=1&&l!=2)throw new S.ErrnoError(28);return i.position=i.stream_ops.llseek(i,s,l),i.ungotten=[],i.position},read(i,s,l,c,d){if(D(l>=0),c<0||d<0)throw new S.ErrnoError(28);if(S.isClosed(i))throw new S.ErrnoError(8);if((i.flags&2097155)===1)throw new S.ErrnoError(8);if(S.isDir(i.node.mode))throw new S.ErrnoError(31);if(!i.stream_ops.read)throw new S.ErrnoError(28);var _=typeof d<"u";if(!_)d=i.position;else if(!i.seekable)throw new S.ErrnoError(70);var M=i.stream_ops.read(i,s,l,c,d);return _||(i.position+=M),M},write(i,s,l,c,d,_){if(D(l>=0),c<0||d<0)throw new S.ErrnoError(28);if(S.isClosed(i))throw new S.ErrnoError(8);if((i.flags&2097155)===0)throw new S.ErrnoError(8);if(S.isDir(i.node.mode))throw new S.ErrnoError(31);if(!i.stream_ops.write)throw new S.ErrnoError(28);i.seekable&&i.flags&1024&&S.llseek(i,0,2);var M=typeof d<"u";if(!M)d=i.position;else if(!i.seekable)throw new S.ErrnoError(70);var w=i.stream_ops.write(i,s,l,c,d,_);return M||(i.position+=w),w},mmap(i,s,l,c,d){if((c&2)!==0&&(d&2)===0&&(i.flags&2097155)!==2)throw new S.ErrnoError(2);if((i.flags&2097155)===1)throw new S.ErrnoError(2);if(!i.stream_ops.mmap)throw new S.ErrnoError(43);if(!s)throw new S.ErrnoError(28);return i.stream_ops.mmap(i,s,l,c,d)},msync(i,s,l,c,d){return D(l>=0),i.stream_ops.msync?i.stream_ops.msync(i,s,l,c,d):0},ioctl(i,s,l){if(!i.stream_ops.ioctl)throw new S.ErrnoError(59);return i.stream_ops.ioctl(i,s,l)},readFile(i,s={}){if(s.flags=s.flags||0,s.encoding=s.encoding||"binary",s.encoding!=="utf8"&&s.encoding!=="binary")throw new Error(`Invalid encoding type "${s.encoding}"`);var l=S.open(i,s.flags),c=S.stat(i),d=c.size,_=new Uint8Array(d);return S.read(l,_,0,d,0),s.encoding==="utf8"&&(_=pt(_)),S.close(l),_},writeFile(i,s,l={}){l.flags=l.flags||577;var c=S.open(i,l.flags,l.mode);if(typeof s=="string"&&(s=new Uint8Array(Ue(s))),ArrayBuffer.isView(s))S.write(c,s,0,s.byteLength,void 0,l.canOwn);else throw new Error("Unsupported data type");S.close(c)},cwd:()=>S.currentPath,chdir(i){var s=S.lookupPath(i,{follow:!0});if(s.node===null)throw new S.ErrnoError(44);if(!S.isDir(s.node.mode))throw new S.ErrnoError(54);var l=S.nodePermissions(s.node,"x");if(l)throw new S.ErrnoError(l);S.currentPath=s.path},createDefaultDirectories(){S.mkdir("/tmp"),S.mkdir("/home"),S.mkdir("/home/web_user")},createDefaultDevices(){S.mkdir("/dev"),S.registerDevice(S.makedev(1,3),{read:()=>0,write:(c,d,_,M,w)=>M,llseek:()=>0}),S.mkdev("/dev/null",S.makedev(1,3)),Ge.register(S.makedev(5,0),Ge.default_tty_ops),Ge.register(S.makedev(6,0),Ge.default_tty1_ops),S.mkdev("/dev/tty",S.makedev(5,0)),S.mkdev("/dev/tty1",S.makedev(6,0));var i=new Uint8Array(1024),s=0,l=()=>(s===0&&(ee(i),s=i.byteLength),i[--s]);S.createDevice("/dev","random",l),S.createDevice("/dev","urandom",l),S.mkdir("/dev/shm"),S.mkdir("/dev/shm/tmp")},createSpecialDirectories(){S.mkdir("/proc");var i=S.mkdir("/proc/self");S.mkdir("/proc/self/fd"),S.mount({mount(){var s=S.createNode(i,"fd",16895,73);return s.stream_ops={llseek:_e.stream_ops.llseek},s.node_ops={lookup(l,c){var d=+c,_=S.getStreamChecked(d),M={parent:null,mount:{mountpoint:"fake"},node_ops:{readlink:()=>_.path},id:d+1};return M.parent=M,M},readdir(){return Array.from(S.streams.entries()).filter(([l,c])=>c).map(([l,c])=>l.toString())}},s}},{},"/proc/self/fd")},createStandardStreams(i,s,l){i?S.createDevice("/dev","stdin",i):S.symlink("/dev/tty","/dev/stdin"),s?S.createDevice("/dev","stdout",null,s):S.symlink("/dev/tty","/dev/stdout"),l?S.createDevice("/dev","stderr",null,l):S.symlink("/dev/tty1","/dev/stderr");var c=S.open("/dev/stdin",0),d=S.open("/dev/stdout",1),_=S.open("/dev/stderr",1);D(c.fd===0,`invalid handle for stdin (${c.fd})`),D(d.fd===1,`invalid handle for stdout (${d.fd})`),D(_.fd===2,`invalid handle for stderr (${_.fd})`)},staticInit(){S.nameTable=new Array(4096),S.mount(_e,{},"/"),S.createDefaultDirectories(),S.createDefaultDevices(),S.createSpecialDirectories(),S.filesystems={MEMFS:_e}},init(i,s,l){D(!S.initialized,"FS.init was previously called. If you want to initialize later with custom parameters, remove any earlier calls (note that one is automatically added to the generated code)"),S.initialized=!0,i??(i=t.stdin),s??(s=t.stdout),l??(l=t.stderr),S.createStandardStreams(i,s,l)},quit(){S.initialized=!1,ia(0);for(var i of S.streams)i&&S.close(i)},findObject(i,s){var l=S.analyzePath(i,s);return l.exists?l.object:null},analyzePath(i,s){try{var l=S.lookupPath(i,{follow:!s});i=l.path}catch{}var c={isRoot:!1,exists:!1,error:0,name:null,path:null,object:null,parentExists:!1,parentPath:null,parentObject:null};try{var l=S.lookupPath(i,{parent:!0});c.parentExists=!0,c.parentPath=l.path,c.parentObject=l.node,c.name=A.basename(i),l=S.lookupPath(i,{follow:!s}),c.exists=!0,c.path=l.path,c.object=l.node,c.name=l.node.name,c.isRoot=l.path==="/"}catch(d){c.error=d.errno}return c},createPath(i,s,l,c){i=typeof i=="string"?i:S.getPath(i);for(var d=s.split("/").reverse();d.length;){var _=d.pop();if(_){var M=A.join2(i,_);try{S.mkdir(M)}catch(w){if(w.errno!=20)throw w}i=M}}return M},createFile(i,s,l,c,d){var _=A.join2(typeof i=="string"?i:S.getPath(i),s),M=ht(c,d);return S.create(_,M)},createDataFile(i,s,l,c,d,_){var M=s;i&&(i=typeof i=="string"?i:S.getPath(i),M=s?A.join2(i,s):i);var w=ht(c,d),F=S.create(M,w);if(l){if(typeof l=="string"){for(var W=new Array(l.length),Z=0,le=l.length;Z<le;++Z)W[Z]=l.charCodeAt(Z);l=W}S.chmod(F,w|146);var de=S.open(F,577);S.write(de,l,0,l.length,0,_),S.close(de),S.chmod(F,w)}},createDevice(i,s,l,c){var w;var d=A.join2(typeof i=="string"?i:S.getPath(i),s),_=ht(!!l,!!c);(w=S.createDevice).major??(w.major=64);var M=S.makedev(S.createDevice.major++,0);return S.registerDevice(M,{open(F){F.seekable=!1},close(F){var W;(W=c==null?void 0:c.buffer)!=null&&W.length&&c(10)},read(F,W,Z,le,de){for(var re=0,pe=0;pe<le;pe++){var We;try{We=l()}catch{throw new S.ErrnoError(29)}if(We===void 0&&re===0)throw new S.ErrnoError(6);if(We==null)break;re++,W[Z+pe]=We}return re&&(F.node.atime=Date.now()),re},write(F,W,Z,le,de){for(var re=0;re<le;re++)try{c(W[Z+re])}catch{throw new S.ErrnoError(29)}return le&&(F.node.mtime=F.node.ctime=Date.now()),re}}),S.mkdev(d,_,M)},forceLoadFile(i){if(i.isDevice||i.isFolder||i.link||i.contents)return!0;if(typeof XMLHttpRequest<"u")throw new Error("Lazy loading should have been performed (contents set) in createLazyFile, but it was not. Lazy loading only works in web workers. Use --embed-file or --preload-file in emcc on the main thread.");try{i.contents=R(i.url),i.usedBytes=i.contents.length}catch{throw new S.ErrnoError(29)}},createLazyFile(i,s,l,c,d){class _{constructor(){xn(this,"lengthKnown",!1);xn(this,"chunks",[])}get(re){if(!(re>this.length-1||re<0)){var pe=re%this.chunkSize,We=re/this.chunkSize|0;return this.getter(We)[pe]}}setDataGetter(re){this.getter=re}cacheLength(){var re=new XMLHttpRequest;if(re.open("HEAD",l,!1),re.send(null),!(re.status>=200&&re.status<300||re.status===304))throw new Error("Couldn't load "+l+". Status: "+re.status);var pe=Number(re.getResponseHeader("Content-length")),We,ct=(We=re.getResponseHeader("Accept-Ranges"))&&We==="bytes",st=(We=re.getResponseHeader("Content-Encoding"))&&We==="gzip",Ct=1024*1024;ct||(Ct=pe);var mt=(Vt,nn)=>{if(Vt>nn)throw new Error("invalid range ("+Vt+", "+nn+") or no bytes requested!");if(nn>pe-1)throw new Error("only "+pe+" bytes available! programmer error!");var At=new XMLHttpRequest;if(At.open("GET",l,!1),pe!==Ct&&At.setRequestHeader("Range","bytes="+Vt+"-"+nn),At.responseType="arraybuffer",At.overrideMimeType&&At.overrideMimeType("text/plain; charset=x-user-defined"),At.send(null),!(At.status>=200&&At.status<300||At.status===304))throw new Error("Couldn't load "+l+". Status: "+At.status);return At.response!==void 0?new Uint8Array(At.response||[]):Ue(At.responseText||"")},Zt=this;Zt.setDataGetter(Vt=>{var nn=Vt*Ct,At=(Vt+1)*Ct-1;if(At=Math.min(At,pe-1),typeof Zt.chunks[Vt]>"u"&&(Zt.chunks[Vt]=mt(nn,At)),typeof Zt.chunks[Vt]>"u")throw new Error("doXHR failed!");return Zt.chunks[Vt]}),(st||!pe)&&(Ct=pe=1,pe=this.getter(0).length,Ct=pe,O("LazyFiles on gzip forces download of the whole file when length is accessed")),this._length=pe,this._chunkSize=Ct,this.lengthKnown=!0}get length(){return this.lengthKnown||this.cacheLength(),this._length}get chunkSize(){return this.lengthKnown||this.cacheLength(),this._chunkSize}}if(typeof XMLHttpRequest<"u"){if(!a)throw"Cannot do synchronous binary XHRs outside webworkers in modern browsers. Use --embed-file or --preload-file in emcc";var M=new _,w={isDevice:!1,contents:M}}else var w={isDevice:!1,url:l};var F=S.createFile(i,s,w,c,d);w.contents?F.contents=w.contents:w.url&&(F.contents=null,F.url=w.url),Object.defineProperties(F,{usedBytes:{get:function(){return this.contents.length}}});var W={},Z=Object.keys(F.stream_ops);Z.forEach(de=>{var re=F.stream_ops[de];W[de]=(...pe)=>(S.forceLoadFile(F),re(...pe))});function le(de,re,pe,We,ct){var st=de.node.contents;if(ct>=st.length)return 0;var Ct=Math.min(st.length-ct,We);if(D(Ct>=0),st.slice)for(var mt=0;mt<Ct;mt++)re[pe+mt]=st[ct+mt];else for(var mt=0;mt<Ct;mt++)re[pe+mt]=st.get(ct+mt);return Ct}return W.read=(de,re,pe,We,ct)=>(S.forceLoadFile(F),le(de,re,pe,We,ct)),W.mmap=(de,re,pe,We,ct)=>{S.forceLoadFile(F);var st=je();if(!st)throw new S.ErrnoError(48);return le(de,tt,st,re,pe),{ptr:st,allocated:!0}},F.stream_ops=W,F},absolutePath(){$("FS.absolutePath has been removed; use PATH_FS.resolve instead")},createFolder(){$("FS.createFolder has been removed; use FS.mkdir instead")},createLink(){$("FS.createLink has been removed; use FS.symlink instead")},joinPath(){$("FS.joinPath has been removed; use PATH.join instead")},mmapAlloc(){$("FS.mmapAlloc has been replaced by the top level function mmapAlloc")},standardizePath(){$("FS.standardizePath has been removed; use PATH.normalize instead")}},Et={DEFAULT_POLLMASK:5,calculateAt(i,s,l){if(A.isAbs(s))return s;var c;if(i===-100)c=S.cwd();else{var d=Et.getStreamFromFD(i);c=d.path}if(s.length==0){if(!l)throw new S.ErrnoError(44);return c}return c+"/"+s},writeStat(i,s){oe[i>>2]=s.dev,oe[i+4>>2]=s.mode,ye[i+8>>2]=s.nlink,oe[i+12>>2]=s.uid,oe[i+16>>2]=s.gid,oe[i+20>>2]=s.rdev,bt[i+24>>3]=BigInt(s.size),oe[i+32>>2]=4096,oe[i+36>>2]=s.blocks;var l=s.atime.getTime(),c=s.mtime.getTime(),d=s.ctime.getTime();return bt[i+40>>3]=BigInt(Math.floor(l/1e3)),ye[i+48>>2]=l%1e3*1e3*1e3,bt[i+56>>3]=BigInt(Math.floor(c/1e3)),ye[i+64>>2]=c%1e3*1e3*1e3,bt[i+72>>3]=BigInt(Math.floor(d/1e3)),ye[i+80>>2]=d%1e3*1e3*1e3,bt[i+88>>3]=BigInt(s.ino),0},writeStatFs(i,s){oe[i+4>>2]=s.bsize,oe[i+40>>2]=s.bsize,oe[i+8>>2]=s.blocks,oe[i+12>>2]=s.bfree,oe[i+16>>2]=s.bavail,oe[i+20>>2]=s.files,oe[i+24>>2]=s.ffree,oe[i+28>>2]=s.fsid,oe[i+44>>2]=s.flags,oe[i+36>>2]=s.namelen},doMsync(i,s,l,c,d){if(!S.isFile(s.node.mode))throw new S.ErrnoError(43);if(c&2)return 0;var _=Qe.slice(i,i+l);S.msync(s,_,d,l,c)},getStreamFromFD(i){var s=S.getStreamChecked(i);return s},varargs:void 0,getStr(i){var s=rt(i);return s}};function Lt(i,s,l){try{var c=Et.getStreamFromFD(i);if(D(!l),c.fd===s)return-28;if(s<0||s>=S.MAX_OPEN_FDS)return-8;var d=S.getStream(s);return d&&S.close(d),S.dupStream(c,s).fd}catch(_){if(typeof S>"u"||_.name!=="ErrnoError")throw _;return-_.errno}}var jt=()=>{D(Et.varargs!=null);var i=oe[+Et.varargs>>2];return Et.varargs+=4,i},Bt=jt;function qt(i,s,l){Et.varargs=l;try{var c=Et.getStreamFromFD(i);switch(s){case 0:{var d=jt();if(d<0)return-28;for(;S.streams[d];)d++;var _;return _=S.dupStream(c,d),_.fd}case 1:case 2:return 0;case 3:return c.flags;case 4:{var d=jt();return c.flags|=d,0}case 12:{var d=Bt(),M=0;return ce[d+M>>1]=2,0}case 13:case 14:return 0}return-28}catch(w){if(typeof S>"u"||w.name!=="ErrnoError")throw w;return-w.errno}}function Kt(i,s){try{return Et.writeStat(s,S.fstat(i))}catch(l){if(typeof S>"u"||l.name!=="ErrnoError")throw l;return-l.errno}}function cr(i,s,l){Et.varargs=l;try{var c=Et.getStreamFromFD(i);switch(s){case 21509:return c.tty?0:-59;case 21505:{if(!c.tty)return-59;if(c.tty.ops.ioctl_tcgets){var d=c.tty.ops.ioctl_tcgets(c),_=Bt();oe[_>>2]=d.c_iflag||0,oe[_+4>>2]=d.c_oflag||0,oe[_+8>>2]=d.c_cflag||0,oe[_+12>>2]=d.c_lflag||0;for(var M=0;M<32;M++)tt[_+M+17]=d.c_cc[M]||0;return 0}return 0}case 21510:case 21511:case 21512:return c.tty?0:-59;case 21506:case 21507:case 21508:{if(!c.tty)return-59;if(c.tty.ops.ioctl_tcsets){for(var _=Bt(),w=oe[_>>2],F=oe[_+4>>2],W=oe[_+8>>2],Z=oe[_+12>>2],le=[],M=0;M<32;M++)le.push(tt[_+M+17]);return c.tty.ops.ioctl_tcsets(c.tty,s,{c_iflag:w,c_oflag:F,c_cflag:W,c_lflag:Z,c_cc:le})}return 0}case 21519:{if(!c.tty)return-59;var _=Bt();return oe[_>>2]=0,0}case 21520:return c.tty?-28:-59;case 21531:{var _=Bt();return S.ioctl(c,s,_)}case 21523:{if(!c.tty)return-59;if(c.tty.ops.ioctl_tiocgwinsz){var de=c.tty.ops.ioctl_tiocgwinsz(c.tty),_=Bt();ce[_>>1]=de[0],ce[_+2>>1]=de[1]}return 0}case 21524:return c.tty?0:-59;case 21515:return c.tty?0:-59;default:return-28}}catch(re){if(typeof S>"u"||re.name!=="ErrnoError")throw re;return-re.errno}}function zn(i,s){try{return i=Et.getStr(i),Et.writeStat(s,S.lstat(i))}catch(l){if(typeof S>"u"||l.name!=="ErrnoError")throw l;return-l.errno}}function Du(i,s,l,c){try{s=Et.getStr(s);var d=c&256,_=c&4096;return c=c&-6401,D(!c,`unknown flags in __syscall_newfstatat: ${c}`),s=Et.calculateAt(i,s,_),Et.writeStat(l,d?S.lstat(s):S.stat(s))}catch(M){if(typeof S>"u"||M.name!=="ErrnoError")throw M;return-M.errno}}function Lu(i,s,l,c){Et.varargs=c;try{s=Et.getStr(s),s=Et.calculateAt(i,s);var d=c?jt():0;return S.open(s,l,d).fd}catch(_){if(typeof S>"u"||_.name!=="ErrnoError")throw _;return-_.errno}}function Fu(i,s){try{return i=Et.getStr(i),Et.writeStat(s,S.stat(i))}catch(l){if(typeof S>"u"||l.name!=="ErrnoError")throw l;return-l.errno}}var Iu=()=>$("native code called abort()"),zt=i=>{for(var s="";;){var l=Qe[i++];if(!l)return s;s+=String.fromCharCode(l)}},Ii={},pi={},kr={},ur=class extends Error{constructor(s){super(s),this.name="BindingError"}},dt=i=>{throw new ur(i)};function Uu(i,s,l={}){var c=s.name;if(i||dt(`type "${c}" must have a positive integer typeid pointer`),pi.hasOwnProperty(i)){if(l.ignoreDuplicateRegistrations)return;dt(`Cannot register type '${c}' twice`)}if(pi[i]=s,delete kr[i],Ii.hasOwnProperty(i)){var d=Ii[i];delete Ii[i],d.forEach(_=>_())}}function fn(i,s,l={}){if(s.argPackAdvance===void 0)throw new TypeError("registerType registeredInstance requires argPackAdvance");return Uu(i,s,l)}var jo=(i,s,l)=>{switch(s){case 1:return l?c=>tt[c]:c=>Qe[c];case 2:return l?c=>ce[c>>1]:c=>he[c>>1];case 4:return l?c=>oe[c>>2]:c=>ye[c>>2];case 8:return l?c=>bt[c>>3]:c=>N[c>>3];default:throw new TypeError(`invalid integer width (${s}): ${i}`)}},mi=i=>{if(i===null)return"null";var s=typeof i;return s==="object"||s==="array"||s==="function"?i.toString():""+i},qo=(i,s,l,c)=>{if(s<l||s>c)throw new TypeError(`Passing a number "${mi(s)}" from JS side to C/C++ side to an argument of type "${i}", which is outside the valid range [${l}, ${c}]!`)},Nu=(i,s,l,c,d)=>{s=zt(s);const _=c===0n;let M=w=>w;if(_){const w=l*8;M=F=>BigInt.asUintN(w,F),d=M(d)}fn(i,{name:s,fromWireType:M,toWireType:(w,F)=>{if(typeof F=="number")F=BigInt(F);else if(typeof F!="bigint")throw new TypeError(`Cannot convert "${mi(F)}" to ${this.name}`);return qo(s,F,c,d),F},argPackAdvance:An,readValueFromPointer:jo(s,l,!_),destructorFunction:null})},An=8,Ou=(i,s,l,c)=>{s=zt(s),fn(i,{name:s,fromWireType:function(d){return!!d},toWireType:function(d,_){return _?l:c},argPackAdvance:An,readValueFromPointer:function(d){return this.fromWireType(Qe[d])},destructorFunction:null})},ku=i=>({count:i.count,deleteScheduled:i.deleteScheduled,preservePointerOnDelete:i.preservePointerOnDelete,ptr:i.ptr,ptrType:i.ptrType,smartPtr:i.smartPtr,smartPtrType:i.smartPtrType}),js=i=>{function s(l){return l.$$.ptrType.registeredClass.name}dt(s(i)+" instance already deleted")},qs=!1,Yo=i=>{},Bu=i=>{i.smartPtr?i.smartPtrType.rawDestructor(i.smartPtr):i.ptrType.registeredClass.rawDestructor(i.ptr)},Ko=i=>{i.count.value-=1;var s=i.count.value===0;s&&Bu(i)},Zo=(i,s,l)=>{if(s===l)return i;if(l.baseClass===void 0)return null;var c=Zo(i,s,l.baseClass);return c===null?null:l.downcast(c)},Jo={},zu={},Hu=(i,s)=>{for(s===void 0&&dt("ptr should not be undefined");i.baseClass;)s=i.upcast(s),i=i.baseClass;return s},Vu=(i,s)=>(s=Hu(i,s),zu[s]),Gu=class extends Error{constructor(s){super(s),this.name="InternalError"}},Br=i=>{throw new Gu(i)},zr=(i,s)=>{(!s.ptrType||!s.ptr)&&Br("makeClassHandle requires ptr and ptrType");var l=!!s.smartPtrType,c=!!s.smartPtr;return l!==c&&Br("Both smartPtrType and smartPtr must be specified"),s.count={value:1},hr(Object.create(i,{$$:{value:s,writable:!0}}))};function Qo(i){var s=this.getPointee(i);if(!s)return this.destructor(i),null;var l=Vu(this.registeredClass,s);if(l!==void 0){if(l.$$.count.value===0)return l.$$.ptr=s,l.$$.smartPtr=i,l.clone();var c=l.clone();return this.destructor(i),c}function d(){return this.isSmartPointer?zr(this.registeredClass.instancePrototype,{ptrType:this.pointeeType,ptr:s,smartPtrType:this,smartPtr:i}):zr(this.registeredClass.instancePrototype,{ptrType:this,ptr:i})}var _=this.registeredClass.getActualType(s),M=Jo[_];if(!M)return d.call(this);var w;this.isConst?w=M.constPointerType:w=M.pointerType;var F=Zo(s,this.registeredClass,w.registeredClass);return F===null?d.call(this):this.isSmartPointer?zr(w.registeredClass.instancePrototype,{ptrType:w,ptr:F,smartPtrType:this,smartPtr:i}):zr(w.registeredClass.instancePrototype,{ptrType:w,ptr:F})}var hr=i=>typeof FinalizationRegistry>"u"?(hr=s=>s,i):(qs=new FinalizationRegistry(s=>{console.warn(s.leakWarning),Ko(s.$$)}),hr=s=>{var l=s.$$,c=!!l.smartPtr;if(c){var d={$$:l},_=l.ptrType.registeredClass,M=new Error(`Embind found a leaked C++ instance ${_.name} <${Le(l.ptr)}>.
We'll free it automatically in this case, but this functionality is not reliable across various environments.
Make sure to invoke .delete() manually once you're done with the instance instead.
Originally allocated`);"captureStackTrace"in Error&&Error.captureStackTrace(M,Qo),d.leakWarning=M.stack.replace(/^Error: /,""),qs.register(s,d,s)}return s},Yo=s=>qs.unregister(s),hr(i)),Wu=()=>{let i=Hr.prototype;Object.assign(i,{isAliasOf(l){if(!(this instanceof Hr)||!(l instanceof Hr))return!1;var c=this.$$.ptrType.registeredClass,d=this.$$.ptr;l.$$=l.$$;for(var _=l.$$.ptrType.registeredClass,M=l.$$.ptr;c.baseClass;)d=c.upcast(d),c=c.baseClass;for(;_.baseClass;)M=_.upcast(M),_=_.baseClass;return c===_&&d===M},clone(){if(this.$$.ptr||js(this),this.$$.preservePointerOnDelete)return this.$$.count.value+=1,this;var l=hr(Object.create(Object.getPrototypeOf(this),{$$:{value:ku(this.$$)}}));return l.$$.count.value+=1,l.$$.deleteScheduled=!1,l},delete(){this.$$.ptr||js(this),this.$$.deleteScheduled&&!this.$$.preservePointerOnDelete&&dt("Object already scheduled for deletion"),Yo(this),Ko(this.$$),this.$$.preservePointerOnDelete||(this.$$.smartPtr=void 0,this.$$.ptr=void 0)},isDeleted(){return!this.$$.ptr},deleteLater(){return this.$$.ptr||js(this),this.$$.deleteScheduled&&!this.$$.preservePointerOnDelete&&dt("Object already scheduled for deletion"),this.$$.deleteScheduled=!0,this}});const s=Symbol.dispose;s&&(i[s]=i.delete)};function Hr(){}var Vr=(i,s)=>Object.defineProperty(s,"name",{value:i}),Ys=(i,s,l)=>{if(i[s].overloadTable===void 0){var c=i[s];i[s]=function(...d){return i[s].overloadTable.hasOwnProperty(d.length)||dt(`Function '${l}' called with an invalid number of arguments (${d.length}) - expects one of (${i[s].overloadTable})!`),i[s].overloadTable[d.length].apply(this,d)},i[s].overloadTable=[],i[s].overloadTable[c.argCount]=c}},Ks=(i,s,l)=>{t.hasOwnProperty(i)?((l===void 0||t[i].overloadTable!==void 0&&t[i].overloadTable[l]!==void 0)&&dt(`Cannot register public name '${i}' twice`),Ys(t,i,i),t[i].overloadTable.hasOwnProperty(l)&&dt(`Cannot register multiple overloads of a function with the same number of arguments (${l})!`),t[i].overloadTable[l]=s):(t[i]=s,t[i].argCount=l)},Xu=48,$u=57,ju=i=>{D(typeof i=="string"),i=i.replace(/[^a-zA-Z0-9_]/g,"$");var s=i.charCodeAt(0);return s>=Xu&&s<=$u?`_${i}`:i};function qu(i,s,l,c,d,_,M,w){this.name=i,this.constructor=s,this.instancePrototype=l,this.rawDestructor=c,this.baseClass=d,this.getActualType=_,this.upcast=M,this.downcast=w,this.pureVirtualFunctions=[]}var Gr=(i,s,l)=>{for(;s!==l;)s.upcast||dt(`Expected null or instance of ${l.name}, got an instance of ${s.name}`),i=s.upcast(i),s=s.baseClass;return i};function Yu(i,s){if(s===null)return this.isReference&&dt(`null is not a valid ${this.name}`),0;s.$$||dt(`Cannot pass "${mi(s)}" as a ${this.name}`),s.$$.ptr||dt(`Cannot pass deleted object as a pointer of type ${this.name}`);var l=s.$$.ptrType.registeredClass,c=Gr(s.$$.ptr,l,this.registeredClass);return c}function Ku(i,s){var l;if(s===null)return this.isReference&&dt(`null is not a valid ${this.name}`),this.isSmartPointer?(l=this.rawConstructor(),i!==null&&i.push(this.rawDestructor,l),l):0;(!s||!s.$$)&&dt(`Cannot pass "${mi(s)}" as a ${this.name}`),s.$$.ptr||dt(`Cannot pass deleted object as a pointer of type ${this.name}`),!this.isConst&&s.$$.ptrType.isConst&&dt(`Cannot convert argument of type ${s.$$.smartPtrType?s.$$.smartPtrType.name:s.$$.ptrType.name} to parameter type ${this.name}`);var c=s.$$.ptrType.registeredClass;if(l=Gr(s.$$.ptr,c,this.registeredClass),this.isSmartPointer)switch(s.$$.smartPtr===void 0&&dt("Passing raw pointer to smart pointer is illegal"),this.sharingPolicy){case 0:s.$$.smartPtrType===this?l=s.$$.smartPtr:dt(`Cannot convert argument of type ${s.$$.smartPtrType?s.$$.smartPtrType.name:s.$$.ptrType.name} to parameter type ${this.name}`);break;case 1:l=s.$$.smartPtr;break;case 2:if(s.$$.smartPtrType===this)l=s.$$.smartPtr;else{var d=s.clone();l=this.rawShare(l,Ht.toHandle(()=>d.delete())),i!==null&&i.push(this.rawDestructor,l)}break;default:dt("Unsupporting sharing policy")}return l}function Zu(i,s){if(s===null)return this.isReference&&dt(`null is not a valid ${this.name}`),0;s.$$||dt(`Cannot pass "${mi(s)}" as a ${this.name}`),s.$$.ptr||dt(`Cannot pass deleted object as a pointer of type ${this.name}`),s.$$.ptrType.isConst&&dt(`Cannot convert argument of type ${s.$$.ptrType.name} to parameter type ${this.name}`);var l=s.$$.ptrType.registeredClass,c=Gr(s.$$.ptr,l,this.registeredClass);return c}function Wr(i){return this.fromWireType(ye[i>>2])}var Ju=()=>{Object.assign(Xr.prototype,{getPointee(i){return this.rawGetPointee&&(i=this.rawGetPointee(i)),i},destructor(i){var s;(s=this.rawDestructor)==null||s.call(this,i)},argPackAdvance:An,readValueFromPointer:Wr,fromWireType:Qo})};function Xr(i,s,l,c,d,_,M,w,F,W,Z){this.name=i,this.registeredClass=s,this.isReference=l,this.isConst=c,this.isSmartPointer=d,this.pointeeType=_,this.sharingPolicy=M,this.rawGetPointee=w,this.rawConstructor=F,this.rawShare=W,this.rawDestructor=Z,!d&&s.baseClass===void 0?c?(this.toWireType=Yu,this.destructorFunction=null):(this.toWireType=Zu,this.destructorFunction=null):this.toWireType=Ku}var el=(i,s,l)=>{t.hasOwnProperty(i)||Br("Replacing nonexistent public symbol"),t[i].overloadTable!==void 0&&l!==void 0?t[i].overloadTable[l]=s:(t[i]=s,t[i].argCount=l)},tl=[],$r,xe=i=>{var s=tl[i];return s||(tl[i]=s=$r.get(i)),D($r.get(i)==s,"JavaScript-side Wasm function table mirror is out of date!"),s},Rn=(i,s,l=!1)=>{D(!l,"Async bindings are only supported with JSPI."),i=zt(i);function c(){var _=xe(s);return _}var d=c();return typeof d!="function"&&dt(`unknown function pointer with signature ${i}: ${s}`),d};class Qu extends Error{}var nl=i=>{var s=Sl(i),l=zt(s);return Pn(s),l},_i=(i,s)=>{var l=[],c={};function d(_){if(!c[_]&&!pi[_]){if(kr[_]){kr[_].forEach(d);return}l.push(_),c[_]=!0}}throw s.forEach(d),new Qu(`${i}: `+l.map(nl).join([", "]))},vn=(i,s,l)=>{i.forEach(w=>kr[w]=s);function c(w){var F=l(w);F.length!==i.length&&Br("Mismatched type converter count");for(var W=0;W<i.length;++W)fn(i[W],F[W])}var d=new Array(s.length),_=[],M=0;s.forEach((w,F)=>{pi.hasOwnProperty(w)?d[F]=pi[w]:(_.push(w),Ii.hasOwnProperty(w)||(Ii[w]=[]),Ii[w].push(()=>{d[F]=pi[w],++M,M===_.length&&c(d)}))}),_.length===0&&c(d)},eh=(i,s,l,c,d,_,M,w,F,W,Z,le,de)=>{Z=zt(Z),_=Rn(d,_),w&&(w=Rn(M,w)),W&&(W=Rn(F,W)),de=Rn(le,de);var re=ju(Z);Ks(re,function(){_i(`Cannot construct ${Z} due to unbound types`,[c])}),vn([i,s,l],c?[c]:[],pe=>{var At;pe=pe[0];var We,ct;c?(We=pe.registeredClass,ct=We.instancePrototype):ct=Hr.prototype;var st=Vr(Z,function(...Zn){if(Object.getPrototypeOf(this)!==Ct)throw new ur(`Use 'new' to construct ${Z}`);if(mt.constructor_body===void 0)throw new ur(`${Z} has no accessible constructor`);var es=mt.constructor_body[Zn.length];if(es===void 0)throw new ur(`Tried to invoke ctor of ${Z} with invalid number of parameters (${Zn.length}) - expected (${Object.keys(mt.constructor_body).toString()}) parameters instead!`);return es.apply(this,Zn)}),Ct=Object.create(ct,{constructor:{value:st}});st.prototype=Ct;var mt=new qu(Z,st,Ct,de,We,_,w,W);mt.baseClass&&((At=mt.baseClass).__derivedClasses??(At.__derivedClasses=[]),mt.baseClass.__derivedClasses.push(mt));var Zt=new Xr(Z,mt,!0,!1,!1),Vt=new Xr(Z+"*",mt,!1,!1,!1),nn=new Xr(Z+" const*",mt,!1,!0,!1);return Jo[i]={pointerType:Vt,constPointerType:nn},el(re,st),[Zt,Vt,nn]})},Zs=i=>{for(;i.length;){var s=i.pop(),l=i.pop();l(s)}};function il(i){for(var s=1;s<i.length;++s)if(i[s]!==null&&i[s].destructorFunction===void 0)return!0;return!1}function th(i,s,l,c,d){if(i<s||i>l){var _=s==l?s:`${s} to ${l}`;d(`function ${c} called with ${i} arguments, expected ${_}`)}}function nh(i,s,l,c){var d=il(i),_=i.length-2,M=[],w=["fn"];s&&w.push("thisWired");for(var F=0;F<_;++F)M.push(`arg${F}`),w.push(`arg${F}Wired`);M=M.join(","),w=w.join(",");var W=`return function (${M}) {
`;W+=`checkArgCount(arguments.length, minArgs, maxArgs, humanName, throwBindingError);
`,d&&(W+=`var destructors = [];
`);var Z=d?"destructors":"null",le=["humanName","throwBindingError","invoker","fn","runDestructors","retType","classParam"];s&&(W+=`var thisWired = classParam['toWireType'](${Z}, this);
`);for(var F=0;F<_;++F)W+=`var arg${F}Wired = argType${F}['toWireType'](${Z}, arg${F});
`,le.push(`argType${F}`);if(W+=(l||c?"var rv = ":"")+`invoker(${w});
`,d)W+=`runDestructors(destructors);
`;else for(var F=s?1:2;F<i.length;++F){var de=F===1?"thisWired":"arg"+(F-2)+"Wired";i[F].destructorFunction!==null&&(W+=`${de}_dtor(${de});
`,le.push(`${de}_dtor`))}return l&&(W+=`var ret = retType['fromWireType'](rv);
return ret;
`),W+=`}
`,le.push("checkArgCount","minArgs","maxArgs"),W=`if (arguments.length !== ${le.length}){ throw new Error(humanName + "Expected ${le.length} closure arguments " + arguments.length + " given."); }
${W}`,[le,W]}function ih(i){for(var s=i.length-2,l=i.length-1;l>=2&&i[l].optional;--l)s--;return s}function jr(i,s,l,c,d,_){var M=s.length;M<2&&dt("argTypes array size mismatch! Must at least get return value and 'this' types!"),D(!_,"Async bindings are only supported with JSPI.");for(var w=s[1]!==null&&l!==null,F=il(s),W=s[0].name!=="void",Z=M-2,le=ih(s),de=[i,dt,c,d,Zs,s[0],s[1]],re=0;re<M-2;++re)de.push(s[re+2]);if(!F)for(var re=w?1:2;re<s.length;++re)s[re].destructorFunction!==null&&de.push(s[re].destructorFunction);de.push(th,le,Z);let[pe,We]=nh(s,w,W,_);var ct=new Function(...pe,We)(...de);return Vr(i,ct)}var qr=(i,s)=>{for(var l=[],c=0;c<i;c++)l.push(ye[s+c*4>>2]);return l},Js=i=>{i=i.trim();const s=i.indexOf("(");return s===-1?i:(D(i.endsWith(")"),"Parentheses for argument names should match."),i.slice(0,s))},rh=(i,s,l,c,d,_,M,w,F)=>{var W=qr(l,c);s=zt(s),s=Js(s),_=Rn(d,_,w),vn([],[i],Z=>{Z=Z[0];var le=`${Z.name}.${s}`;function de(){_i(`Cannot call ${le} due to unbound types`,W)}s.startsWith("@@")&&(s=Symbol[s.substring(2)]);var re=Z.registeredClass.constructor;return re[s]===void 0?(de.argCount=l-1,re[s]=de):(Ys(re,s,le),re[s].overloadTable[l-1]=de),vn([],W,pe=>{var We=[pe[0],null].concat(pe.slice(1)),ct=jr(le,We,null,_,M,w);if(re[s].overloadTable===void 0?(ct.argCount=l-1,re[s]=ct):re[s].overloadTable[l-1]=ct,Z.registeredClass.__derivedClasses)for(const st of Z.registeredClass.__derivedClasses)st.constructor.hasOwnProperty(s)||(st.constructor[s]=ct);return[]}),[]})},sh=(i,s,l,c,d,_)=>{D(s>0);var M=qr(s,l);d=Rn(c,d),vn([],[i],w=>{w=w[0];var F=`constructor ${w.name}`;if(w.registeredClass.constructor_body===void 0&&(w.registeredClass.constructor_body=[]),w.registeredClass.constructor_body[s-1]!==void 0)throw new ur(`Cannot register multiple constructors with identical number of parameters (${s-1}) for class '${w.name}'! Overload resolution is currently only performed using the parameter count, not actual type info!`);return w.registeredClass.constructor_body[s-1]=()=>{_i(`Cannot construct ${w.name} due to unbound types`,M)},vn([],M,W=>(W.splice(1,0,null),w.registeredClass.constructor_body[s-1]=jr(F,W,null,d,_),[])),[]})},ah=(i,s,l,c,d,_,M,w,F,W)=>{var Z=qr(l,c);s=zt(s),s=Js(s),_=Rn(d,_,F),vn([],[i],le=>{le=le[0];var de=`${le.name}.${s}`;s.startsWith("@@")&&(s=Symbol[s.substring(2)]),w&&le.registeredClass.pureVirtualFunctions.push(s);function re(){_i(`Cannot call ${de} due to unbound types`,Z)}var pe=le.registeredClass.instancePrototype,We=pe[s];return We===void 0||We.overloadTable===void 0&&We.className!==le.name&&We.argCount===l-2?(re.argCount=l-2,re.className=le.name,pe[s]=re):(Ys(pe,s,de),pe[s].overloadTable[l-2]=re),vn([],Z,ct=>{var st=jr(de,ct,le,_,M,F);return pe[s].overloadTable===void 0?(st.argCount=l-2,pe[s]=st):pe[s].overloadTable[l-2]=st,[]}),[]})},rl=(i,s,l)=>(i instanceof Object||dt(`${l} with invalid "this": ${i}`),i instanceof s.registeredClass.constructor||dt(`${l} incompatible with "this" of type ${i.constructor.name}`),i.$$.ptr||dt(`cannot call emscripten binding method ${l} on deleted object`),Gr(i.$$.ptr,i.$$.ptrType.registeredClass,s.registeredClass)),oh=(i,s,l,c,d,_,M,w,F,W)=>{s=zt(s),d=Rn(c,d),vn([],[i],Z=>{Z=Z[0];var le=`${Z.name}.${s}`,de={get(){_i(`Cannot access ${le} due to unbound types`,[l,M])},enumerable:!0,configurable:!0};return F?de.set=()=>_i(`Cannot access ${le} due to unbound types`,[l,M]):de.set=re=>dt(le+" is a read-only property"),Object.defineProperty(Z.registeredClass.instancePrototype,s,de),vn([],F?[l,M]:[l],re=>{var pe=re[0],We={get(){var st=rl(this,Z,le+" getter");return pe.fromWireType(d(_,st))},enumerable:!0};if(F){F=Rn(w,F);var ct=re[1];We.set=function(st){var Ct=rl(this,Z,le+" setter"),mt=[];F(W,Ct,ct.toWireType(mt,st)),Zs(mt)}}return Object.defineProperty(Z.registeredClass.instancePrototype,s,We),[]}),[]})},lh=(i,s,l)=>{i=zt(i),vn([],[s],c=>(c=c[0],t[i]=c.fromWireType(l),[]))},sl=[],Cn=[0,1,,1,null,1,!0,1,!1,1],Qs=i=>{i>9&&--Cn[i+1]===0&&(D(Cn[i]!==void 0,"Decref for unallocated handle."),Cn[i]=void 0,sl.push(i))},Ht={toValue:i=>(i||dt(`Cannot use deleted val. handle = ${i}`),D(i===2||Cn[i]!==void 0&&i%2===0,`invalid handle: ${i}`),Cn[i]),toHandle:i=>{switch(i){case void 0:return 2;case null:return 4;case!0:return 6;case!1:return 8;default:{const s=sl.pop()||Cn.length;return Cn[s]=i,Cn[s+1]=1,s}}}},al={name:"emscripten::val",fromWireType:i=>{var s=Ht.toValue(i);return Qs(i),s},toWireType:(i,s)=>Ht.toHandle(s),argPackAdvance:An,readValueFromPointer:Wr,destructorFunction:null},ol=i=>fn(i,al),ch=(i,s,l)=>{switch(s){case 1:return l?function(c){return this.fromWireType(tt[c])}:function(c){return this.fromWireType(Qe[c])};case 2:return l?function(c){return this.fromWireType(ce[c>>1])}:function(c){return this.fromWireType(he[c>>1])};case 4:return l?function(c){return this.fromWireType(oe[c>>2])}:function(c){return this.fromWireType(ye[c>>2])};default:throw new TypeError(`invalid integer width (${s}): ${i}`)}},uh=(i,s,l,c)=>{s=zt(s);function d(){}d.values={},fn(i,{name:s,constructor:d,fromWireType:function(_){return this.constructor.values[_]},toWireType:(_,M)=>M.value,argPackAdvance:An,readValueFromPointer:ch(s,l,c),destructorFunction:null}),Ks(s,d)},Yr=(i,s)=>{var l=pi[i];return l===void 0&&dt(`${s} has unknown type ${nl(i)}`),l},hh=(i,s,l)=>{var c=Yr(i,"enum");s=zt(s);var d=c.constructor,_=Object.create(c.constructor.prototype,{value:{value:l},constructor:{value:Vr(`${c.name}_${s}`,function(){})}});d.values[l]=_,d[s]=_},dh=(i,s)=>{switch(s){case 4:return function(l){return this.fromWireType(He[l>>2])};case 8:return function(l){return this.fromWireType(ot[l>>3])};default:throw new TypeError(`invalid float width (${s}): ${i}`)}},fh=(i,s,l)=>{s=zt(s),fn(i,{name:s,fromWireType:c=>c,toWireType:(c,d)=>{if(typeof d!="number"&&typeof d!="boolean")throw new TypeError(`Cannot convert ${mi(d)} to ${this.name}`);return d},argPackAdvance:An,readValueFromPointer:dh(s,l),destructorFunction:null})},ph=(i,s,l,c,d,_,M,w)=>{var F=qr(s,l);i=zt(i),i=Js(i),d=Rn(c,d,M),Ks(i,function(){_i(`Cannot call ${i} due to unbound types`,F)},s-1),vn([],F,W=>{var Z=[W[0],null].concat(W.slice(1));return el(i,jr(i,Z,null,d,_,M),s-1),[]})},mh=(i,s,l,c,d)=>{s=zt(s);const _=c===0;let M=F=>F;if(_){var w=32-8*l;M=F=>F<<w>>>w,d=M(d)}fn(i,{name:s,fromWireType:M,toWireType:(F,W)=>{if(typeof W!="number"&&typeof W!="boolean")throw new TypeError(`Cannot convert "${mi(W)}" to ${s}`);return qo(s,W,c,d),W},argPackAdvance:An,readValueFromPointer:jo(s,l,c!==0),destructorFunction:null})},_h=(i,s,l)=>{var c=[Int8Array,Uint8Array,Int16Array,Uint16Array,Int32Array,Uint32Array,Float32Array,Float64Array,BigInt64Array,BigUint64Array],d=c[s];function _(M){var w=ye[M>>2],F=ye[M+4>>2];return new d(tt.buffer,F,w)}l=zt(l),fn(i,{name:l,fromWireType:_,argPackAdvance:An,readValueFromPointer:_},{ignoreDuplicateRegistrations:!0})},gh=Object.assign({optional:!0},al),vh=(i,s)=>{fn(i,gh)},gi=(i,s,l)=>(D(typeof l=="number","stringToUTF8(str, outPtr, maxBytesToWrite) is missing the third parameter that specifies the length of the output buffer!"),Ae(i,Qe,s,l)),xh=(i,s)=>{s=zt(s),fn(i,{name:s,fromWireType(l){for(var c=ye[l>>2],d=l+4,_,M,w=d,M=0;M<=c;++M){var F=d+M;if(M==c||Qe[F]==0){var W=F-w,Z=rt(w,W);_===void 0?_=Z:(_+="\0",_+=Z),w=F+1}}return Pn(l),_},toWireType(l,c){c instanceof ArrayBuffer&&(c=new Uint8Array(c));var d,_=typeof c=="string";_||ArrayBuffer.isView(c)&&c.BYTES_PER_ELEMENT==1||dt("Cannot pass non-string to std::string"),_?d=me(c):d=c.length;var M=na(4+d+1),w=M+4;return ye[M>>2]=d,_?gi(c,w,d+1):Qe.set(c,w),l!==null&&l.push(Pn,M),M},argPackAdvance:An,readValueFromPointer:Wr,destructorFunction(l){Pn(l)}})},ll=typeof TextDecoder<"u"?new TextDecoder("utf-16le"):void 0,Eh=(i,s)=>{D(i%2==0,"Pointer passed to UTF16ToString must be aligned to two bytes!");for(var l=i>>1,c=l+s/2,d=l;!(d>=c)&&he[d];)++d;if(d-l>16&&ll)return ll.decode(he.subarray(l,d));for(var _="",M=l;!(M>=c);++M){var w=he[M];if(w==0)break;_+=String.fromCharCode(w)}return _},Sh=(i,s,l)=>{if(D(s%2==0,"Pointer passed to stringToUTF16 must be aligned to two bytes!"),D(typeof l=="number","stringToUTF16(str, outPtr, maxBytesToWrite) is missing the third parameter that specifies the length of the output buffer!"),l??(l=2147483647),l<2)return 0;l-=2;for(var c=s,d=l<i.length*2?l/2:i.length,_=0;_<d;++_){var M=i.charCodeAt(_);ce[s>>1]=M,s+=2}return ce[s>>1]=0,s-c},yh=i=>i.length*2,Mh=(i,s)=>{D(i%4==0,"Pointer passed to UTF32ToString must be aligned to four bytes!");for(var l="",c=0;!(c>=s/4);c++){var d=oe[i+c*4>>2];if(!d)break;l+=String.fromCodePoint(d)}return l},Th=(i,s,l)=>{if(D(s%4==0,"Pointer passed to stringToUTF32 must be aligned to four bytes!"),D(typeof l=="number","stringToUTF32(str, outPtr, maxBytesToWrite) is missing the third parameter that specifies the length of the output buffer!"),l??(l=2147483647),l<4)return 0;for(var c=s,d=c+l-4,_=0;_<i.length;++_){var M=i.codePointAt(_);if(M>65535&&_++,oe[s>>2]=M,s+=4,s+4>d)break}return oe[s>>2]=0,s-c},wh=i=>{for(var s=0,l=0;l<i.length;++l){var c=i.codePointAt(l);c>65535&&l++,s+=4}return s},bh=(i,s,l)=>{l=zt(l);var c,d,_,M;s===2?(c=Eh,d=Sh,M=yh,_=w=>he[w>>1]):s===4&&(c=Mh,d=Th,M=wh,_=w=>ye[w>>2]),fn(i,{name:l,fromWireType:w=>{for(var F=ye[w>>2],W,Z=w+4,le=0;le<=F;++le){var de=w+4+le*s;if(le==F||_(de)==0){var re=de-Z,pe=c(Z,re);W===void 0?W=pe:(W+="\0",W+=pe),Z=de+s}}return Pn(w),W},toWireType:(w,F)=>{typeof F!="string"&&dt(`Cannot pass non-string to C++ string type ${l}`);var W=M(F),Z=na(4+W+s);return ye[Z>>2]=W/s,d(F,Z+4,W+s),w!==null&&w.push(Pn,Z),Z},argPackAdvance:An,readValueFromPointer:Wr,destructorFunction(w){Pn(w)}})},Ah=(i,s)=>{ol(i)},Rh=(i,s)=>{s=zt(s),fn(i,{isVoid:!0,name:s,argPackAdvance:0,fromWireType:()=>{},toWireType:(l,c)=>{}})},Ch=()=>{throw new z},cl=(i,s,l)=>{var c=[],d=i.toWireType(c,l);return c.length&&(ye[s>>2]=Ht.toHandle(c)),d},Ph=(i,s,l)=>(i=Ht.toValue(i),s=Yr(s,"emval::as"),cl(s,l,i)),Kr=[],Dh=(i,s,l,c)=>(i=Kr[i],s=Ht.toValue(s),i(null,s,l,c)),Lh={},ea=i=>{var s=Lh[i];return s===void 0?zt(i):s},Fh=(i,s,l,c,d)=>(i=Kr[i],s=Ht.toValue(s),l=ea(l),i(s,s[l],c,d)),ul=()=>globalThis,Ih=i=>i===0?Ht.toHandle(ul()):(i=ea(i),Ht.toHandle(ul()[i])),Uh=i=>{var s=Kr.length;return Kr.push(i),s},Nh=(i,s)=>{for(var l=new Array(i),c=0;c<i;++c)l[c]=Yr(ye[s+c*4>>2],`parameter ${c}`);return l},Oh=(i,s,l)=>{var c=Nh(i,s),d=c.shift();i--;var _=`return function (obj, func, destructorsRef, args) {
`,M=0,w=[];l===0&&w.push("obj");for(var F=["retType"],W=[d],Z=0;Z<i;++Z)w.push(`arg${Z}`),F.push(`argType${Z}`),W.push(c[Z]),_+=`  var arg${Z} = argType${Z}.readValueFromPointer(args${M?"+"+M:""});
`,M+=c[Z].argPackAdvance;var le=l===1?"new func":"func.call";_+=`  var rv = ${le}(${w.join(", ")});
`,d.isVoid||(F.push("emval_returnValue"),W.push(cl),_+=`  return emval_returnValue(retType, destructorsRef, rv);
`),_+=`};
`;var de=new Function(...F,_)(...W),re=`methodCaller<(${c.map(pe=>pe.name).join(", ")}) => ${d.name}>`;return Uh(Vr(re,de))},kh=(i,s)=>(i=Ht.toValue(i),s=Ht.toValue(s),Ht.toHandle(i[s])),Bh=i=>{i>9&&(Cn[i+1]+=1)},zh=i=>(i=Ht.toValue(i),typeof i=="number"),Hh=i=>(i=Ht.toValue(i),typeof i=="string"),Vh=()=>Ht.toHandle([]),Gh=i=>Ht.toHandle(ea(i)),Wh=i=>{var s=Ht.toValue(i);Zs(s),Qs(i)},Xh=(i,s)=>{i=Yr(i,"_emval_take_value");var l=i.readValueFromPointer(s);return Ht.toHandle(l)},$h=i=>{throw i=Ht.toValue(i),i},jh=i=>i%4===0&&(i%100!==0||i%400===0),qh=[0,31,60,91,121,152,182,213,244,274,305,335],Yh=[0,31,59,90,120,151,181,212,243,273,304,334],hl=i=>{var s=jh(i.getFullYear()),l=s?qh:Yh,c=l[i.getMonth()]+i.getDate()-1;return c},Kh=9007199254740992,Zh=-9007199254740992,dl=i=>i<Zh||i>Kh?NaN:Number(i);function Jh(i,s){i=dl(i);var l=new Date(i*1e3);oe[s>>2]=l.getSeconds(),oe[s+4>>2]=l.getMinutes(),oe[s+8>>2]=l.getHours(),oe[s+12>>2]=l.getDate(),oe[s+16>>2]=l.getMonth(),oe[s+20>>2]=l.getFullYear()-1900,oe[s+24>>2]=l.getDay();var c=hl(l)|0;oe[s+28>>2]=c,oe[s+36>>2]=-(l.getTimezoneOffset()*60);var d=new Date(l.getFullYear(),0,1),_=new Date(l.getFullYear(),6,1).getTimezoneOffset(),M=d.getTimezoneOffset(),w=(_!=M&&l.getTimezoneOffset()==Math.min(M,_))|0;oe[s+32>>2]=w}var Qh=function(i){var s=(()=>{var l=new Date(oe[i+20>>2]+1900,oe[i+16>>2],oe[i+12>>2],oe[i+8>>2],oe[i+4>>2],oe[i>>2],0),c=oe[i+32>>2],d=l.getTimezoneOffset(),_=new Date(l.getFullYear(),0,1),M=new Date(l.getFullYear(),6,1).getTimezoneOffset(),w=_.getTimezoneOffset(),F=Math.min(w,M);if(c<0)oe[i+32>>2]=+(M!=w&&F==d);else if(c>0!=(F==d)){var W=Math.max(w,M),Z=c>0?F:W;l.setTime(l.getTime()+(Z-d)*6e4)}oe[i+24>>2]=l.getDay();var le=hl(l)|0;oe[i+28>>2]=le,oe[i>>2]=l.getSeconds(),oe[i+4>>2]=l.getMinutes(),oe[i+8>>2]=l.getHours(),oe[i+12>>2]=l.getDate(),oe[i+16>>2]=l.getMonth(),oe[i+20>>2]=l.getYear();var de=l.getTime();return isNaN(de)?-1:de/1e3})();return BigInt(s)},ed=(i,s,l,c)=>{var d=new Date().getFullYear(),_=new Date(d,0,1),M=new Date(d,6,1),w=_.getTimezoneOffset(),F=M.getTimezoneOffset(),W=Math.max(w,F);ye[i>>2]=W*60,oe[s>>2]=+(w!=F);var Z=re=>{var pe=re>=0?"-":"+",We=Math.abs(re),ct=String(Math.floor(We/60)).padStart(2,"0"),st=String(We%60).padStart(2,"0");return`UTC${pe}${ct}${st}`},le=Z(w),de=Z(F);D(le),D(de),D(me(le)<=16,`timezone name truncated to fit in TZNAME_MAX (${le})`),D(me(de)<=16,`timezone name truncated to fit in TZNAME_MAX (${de})`),F<w?(gi(le,l,17),gi(de,c,17)):(gi(le,c,17),gi(de,l,17))},fl=()=>performance.now(),pl=()=>Date.now(),td=i=>i>=0&&i<=3;function nd(i,s,l){if(!td(i))return 28;var c;i===0?c=pl():c=fl();var d=Math.round(c*1e3*1e3);return bt[l>>3]=BigInt(d),0}var Zr=[],id=(i,s)=>{D(Array.isArray(Zr)),D(s%16==0),Zr.length=0;for(var l;l=Qe[i++];){var c=String.fromCharCode(l),d=["d","f","i","p"];d.push("j"),D(d.includes(c),`Invalid character ${l}("${c}") in readEmAsmArgs! Use only [${d}], and do not specify "v" for void return argument.`);var _=l!=105;_&=l!=112,s+=_&&s%8?4:0,Zr.push(l==112?ye[s>>2]:l==106?bt[s>>3]:l==105?oe[s>>2]:ot[s>>3]),s+=_?8:4}return Zr},rd=(i,s,l)=>{var c=id(s,l);return D(El.hasOwnProperty(i),`No EM_ASM constant found at address ${i}.  The loaded WebAssembly file is likely out of sync with the generated JavaScript.`),El[i](...c)},sd=(i,s,l)=>rd(i,s,l),ml=()=>2147483648,ad=()=>ml(),od=(i,s)=>(D(s,"alignment argument is required"),Math.ceil(i/s)*s),ld=i=>{var s=_t.buffer,l=(i-s.byteLength+65535)/65536|0;try{return _t.grow(l),Je(),1}catch(c){U(`growMemory: Attempted to grow heap from ${s.byteLength} bytes to ${i} bytes, but got error: ${c}`)}},cd=i=>{var s=Qe.length;i>>>=0,D(i>s);var l=ml();if(i>l)return U(`Cannot enlarge memory, requested ${i} bytes, but the limit is ${l} bytes!`),!1;for(var c=1;c<=4;c*=2){var d=s*(1+.2/c);d=Math.min(d,i+100663296);var _=Math.min(l,od(Math.max(i,d),65536)),M=ld(_);if(M)return!0}return U(`Failed to grow the heap from ${s} bytes to ${_} bytes, not enough memory!`),!1},ta={},ud=()=>p||"./this.program",dr=()=>{if(!dr.strings){var i=(typeof navigator=="object"&&navigator.language||"C").replace("-","_")+".UTF-8",s={USER:"web_user",LOGNAME:"web_user",PATH:"/",PWD:"/",HOME:"/home/web_user",LANG:i,_:ud()};for(var l in ta)ta[l]===void 0?delete s[l]:s[l]=ta[l];var c=[];for(var l in s)c.push(`${l}=${s[l]}`);dr.strings=c}return dr.strings},hd=(i,s)=>{var l=0,c=0;for(var d of dr()){var _=s+l;ye[i+c>>2]=_,l+=gi(d,_,1/0)+1,c+=4}return 0},dd=(i,s)=>{var l=dr();ye[i>>2]=l.length;var c=0;for(var d of l)c+=me(d)+1;return ye[s>>2]=c,0},_l=0,gl=()=>Te||_l>0,fd=i=>{var s;gl()||((s=t.onExit)==null||s.call(t,i),B=!0),f(i,new $e(i))},pd=(i,s)=>{if(Tp(),gl()&&!s){var l=`program exited (with status: ${i}), but keepRuntimeAlive() is set (counter=${_l}) due to an async operation, so halting execution but not exiting the runtime or preventing further async execution (you can use emscripten_force_exit, if you want to force a true shutdown)`;Ze==null||Ze(l),U(l)}fd(i)},md=pd;function _d(i){try{var s=Et.getStreamFromFD(i);return S.close(s),0}catch(l){if(typeof S>"u"||l.name!=="ErrnoError")throw l;return l.errno}}var gd=(i,s,l,c)=>{for(var d=0,_=0;_<l;_++){var M=ye[s>>2],w=ye[s+4>>2];s+=8;var F=S.read(i,tt,M,w,c);if(F<0)return-1;if(d+=F,F<w)break}return d};function vd(i,s,l,c){try{var d=Et.getStreamFromFD(i),_=gd(d,s,l);return ye[c>>2]=_,0}catch(M){if(typeof S>"u"||M.name!=="ErrnoError")throw M;return M.errno}}function xd(i,s,l,c){s=dl(s);try{if(isNaN(s))return 61;var d=Et.getStreamFromFD(i);return S.llseek(d,s,l),bt[c>>3]=BigInt(d.position),d.getdents&&s===0&&l===0&&(d.getdents=null),0}catch(_){if(typeof S>"u"||_.name!=="ErrnoError")throw _;return _.errno}}var Ed=(i,s,l,c)=>{for(var d=0,_=0;_<l;_++){var M=ye[s>>2],w=ye[s+4>>2];s+=8;var F=S.write(i,tt,M,w,c);if(F<0)return-1;if(d+=F,F<w)break}return d};function Sd(i,s,l,c){try{var d=Et.getStreamFromFD(i),_=Ed(d,s,l);return ye[c>>2]=_,0}catch(M){if(typeof S>"u"||M.name!=="ErrnoError")throw M;return M.errno}}var yd=i=>i,Md=i=>{var s=t["_"+i];return D(s,"Cannot call unknown function "+i+", make sure it is exported"),s},Td=(i,s)=>{D(i.length>=0,"writeArrayToMemory array must have a length (should be an array or typed array)"),tt.set(i,s)},Jr=i=>bl(i),wd=i=>{var s=me(i)+1,l=Jr(s);return gi(i,l,s),l},vl=(i,s,l,c,d)=>{var _={string:pe=>{var We=0;return pe!=null&&pe!==0&&(We=wd(pe)),We},array:pe=>{var We=Jr(pe.length);return Td(pe,We),We}};function M(pe){return s==="string"?rt(pe):s==="boolean"?!!pe:pe}var w=Md(i),F=[],W=0;if(D(s!=="array",'Return type should not be "array".'),c)for(var Z=0;Z<c.length;Z++){var le=_[l[Z]];le?(W===0&&(W=k()),F[Z]=le(c[Z])):F[Z]=c[Z]}var de=w(...F);function re(pe){return W!==0&&G(W),M(pe)}return de=re(de),de},bd=(i,s,l,c)=>(...d)=>vl(i,s,l,d),Ad=(...i)=>S.createPath(...i),Rd=(...i)=>S.unlink(...i),Cd=(...i)=>S.createLazyFile(...i),Pd=(...i)=>S.createDevice(...i),Dd=i=>Qr(i),Ld=i=>sa(i),Fd=i=>{var s=k(),l=Jr(4),c=Jr(4);Rl(i,l,c);var d=ye[l>>2],_=ye[c>>2],M=rt(d);Pn(d);var w;return _&&(w=rt(_),Pn(_)),G(s),[M,w]},xl=i=>Fd(i);S.createPreloadedFile=Xe,S.staticInit(),Wu(),Ju(),D(Cn.length===10),t.noExitRuntime&&(Te=t.noExitRuntime),t.preloadPlugins&&(Mt=t.preloadPlugins),t.print&&(O=t.print),t.printErr&&(U=t.printErr),t.wasmBinary&&(L=t.wasmBinary),Nd(),t.arguments&&t.arguments,t.thisProgram&&(p=t.thisProgram),D(typeof t.memoryInitializerPrefixURL>"u","Module.memoryInitializerPrefixURL option was removed, use Module.locateFile instead"),D(typeof t.pthreadMainPrefixURL>"u","Module.pthreadMainPrefixURL option was removed, use Module.locateFile instead"),D(typeof t.cdInitializerPrefixURL>"u","Module.cdInitializerPrefixURL option was removed, use Module.locateFile instead"),D(typeof t.filePackagePrefixURL>"u","Module.filePackagePrefixURL option was removed, use Module.locateFile instead"),D(typeof t.read>"u","Module.read option was removed"),D(typeof t.readAsync>"u","Module.readAsync option was removed (modify readAsync in JS)"),D(typeof t.readBinary>"u","Module.readBinary option was removed (modify readBinary in JS)"),D(typeof t.setWindowTitle>"u","Module.setWindowTitle option was removed (modify emscripten_set_window_title in JS)"),D(typeof t.TOTAL_MEMORY>"u","Module.TOTAL_MEMORY has been renamed Module.INITIAL_MEMORY"),D(typeof t.ENVIRONMENT>"u","Module.ENVIRONMENT has been deprecated. To force the environment, use the ENVIRONMENT compile-time option (for example, -sENVIRONMENT=web or -sENVIRONMENT=node)"),D(typeof t.STACK_SIZE>"u","STACK_SIZE can no longer be set at runtime.  Use -sSTACK_SIZE at link time"),D(typeof t.wasmMemory>"u","Use of `wasmMemory` detected.  Use -sIMPORTED_MEMORY to define wasmMemory externally"),D(typeof t.INITIAL_MEMORY>"u","Detected runtime INITIAL_MEMORY setting.  Use -sIMPORTED_MEMORY to define wasmMemory dynamically"),t.addRunDependency=I,t.removeRunDependency=b,t.ccall=vl,t.cwrap=bd,t.FS_createPreloadedFile=Xe,t.FS_unlink=Rd,t.FS_createPath=Ad,t.FS_createDevice=Pd,t.FS=S,t.FS_createDataFile=vt,t.FS_createLazyFile=Cd,t.MEMFS=_e;var Id=["writeI53ToI64","writeI53ToI64Clamped","writeI53ToI64Signaling","writeI53ToU64Clamped","writeI53ToU64Signaling","readI53FromI64","readI53FromU64","convertI32PairToI53","convertI32PairToI53Checked","convertU32PairToI53","getTempRet0","zeroMemory","withStackSave","inetPton4","inetNtop4","inetPton6","inetNtop6","readSockaddr","writeSockaddr","emscriptenLog","runMainThreadEmAsm","jstoi_q","autoResumeAudioContext","getDynCaller","dynCall","handleException","runtimeKeepalivePush","runtimeKeepalivePop","callUserCallback","maybeExit","asmjsMangle","HandleAllocator","getNativeTypeSize","addOnInit","addOnPostCtor","addOnPreMain","addOnExit","STACK_SIZE","STACK_ALIGN","POINTER_SIZE","ASSERTIONS","uleb128Encode","sigToWasmTypes","generateFuncType","convertJsFunctionToWasm","getEmptyTableSlot","updateTableMap","getFunctionAddress","addFunction","removeFunction","reallyNegative","unSign","strLen","reSign","formatString","intArrayToString","stringToAscii","stringToNewUTF8","registerKeyEventCallback","maybeCStringToJsString","findEventTarget","getBoundingClientRect","fillMouseEventData","registerMouseEventCallback","registerWheelEventCallback","registerUiEventCallback","registerFocusEventCallback","fillDeviceOrientationEventData","registerDeviceOrientationEventCallback","fillDeviceMotionEventData","registerDeviceMotionEventCallback","screenOrientation","fillOrientationChangeEventData","registerOrientationChangeEventCallback","fillFullscreenChangeEventData","registerFullscreenChangeEventCallback","JSEvents_requestFullscreen","JSEvents_resizeCanvasForFullscreen","registerRestoreOldStyle","hideEverythingExceptGivenElement","restoreHiddenElements","setLetterbox","softFullscreenResizeWebGLRenderTarget","doRequestFullscreen","fillPointerlockChangeEventData","registerPointerlockChangeEventCallback","registerPointerlockErrorEventCallback","requestPointerLock","fillVisibilityChangeEventData","registerVisibilityChangeEventCallback","registerTouchEventCallback","fillGamepadEventData","registerGamepadEventCallback","registerBeforeUnloadEventCallback","fillBatteryEventData","battery","registerBatteryEventCallback","setCanvasElementSize","getCanvasElementSize","jsStackTrace","getCallstack","convertPCtoSourceLocation","wasiRightsToMuslOFlags","wasiOFlagsToMuslOFlags","safeSetTimeout","setImmediateWrapped","safeRequestAnimationFrame","clearImmediateWrapped","registerPostMainLoop","registerPreMainLoop","getPromise","makePromise","idsToPromises","makePromiseCallback","Browser_asyncPrepareDataCounter","arraySum","addDays","getSocketFromFD","getSocketAddress","FS_mkdirTree","_setNetworkCallback","heapObjectForWebGLType","toTypedArrayIndex","webgl_enable_ANGLE_instanced_arrays","webgl_enable_OES_vertex_array_object","webgl_enable_WEBGL_draw_buffers","webgl_enable_WEBGL_multi_draw","webgl_enable_EXT_polygon_offset_clamp","webgl_enable_EXT_clip_control","webgl_enable_WEBGL_polygon_mode","emscriptenWebGLGet","computeUnpackAlignedImageSize","colorChannelsInGlTextureFormat","emscriptenWebGLGetTexPixelData","emscriptenWebGLGetUniform","webglGetUniformLocation","webglPrepareUniformLocationsBeforeFirstUse","webglGetLeftBracePos","emscriptenWebGLGetVertexAttrib","__glGetActiveAttribOrUniform","writeGLArray","registerWebGlEventCallback","runAndAbortIfError","ALLOC_NORMAL","ALLOC_STACK","allocate","writeStringToMemory","writeAsciiToMemory","demangle","stackTrace","getFunctionArgsName","createJsInvokerSignature","PureVirtualError","registerInheritedInstance","unregisterInheritedInstance","getInheritedInstanceCount","getLiveInheritedInstances","setDelayFunction","count_emval_handles"];Id.forEach(we);var Ud=["run","out","err","callMain","abort","wasmMemory","wasmExports","HEAPF32","HEAPF64","HEAP8","HEAPU8","HEAP16","HEAPU16","HEAP32","HEAPU32","HEAP64","HEAPU64","writeStackCookie","checkStackCookie","INT53_MAX","INT53_MIN","bigintToI53Checked","stackSave","stackRestore","stackAlloc","setTempRet0","ptrToString","exitJS","getHeapMax","growMemory","ENV","ERRNO_CODES","strError","DNS","Protocols","Sockets","timers","warnOnce","readEmAsmArgsArray","readEmAsmArgs","runEmAsmFunction","getExecutableName","keepRuntimeAlive","asyncLoad","alignMemory","mmapAlloc","wasmTable","getUniqueRunDependency","noExitRuntime","addOnPreRun","addOnPostRun","freeTableIndexes","functionsInTableMap","setValue","getValue","PATH","PATH_FS","UTF8Decoder","UTF8ArrayToString","UTF8ToString","stringToUTF8Array","stringToUTF8","lengthBytesUTF8","intArrayFromString","AsciiToString","UTF16Decoder","UTF16ToString","stringToUTF16","lengthBytesUTF16","UTF32ToString","stringToUTF32","lengthBytesUTF32","stringToUTF8OnStack","writeArrayToMemory","JSEvents","specialHTMLTargets","findCanvasEventTarget","currentFullscreenStrategy","restoreOldWindowedStyle","UNWIND_CACHE","ExitStatus","getEnvStrings","checkWasiClock","doReadv","doWritev","initRandomFill","randomFill","emSetImmediate","emClearImmediate_deps","emClearImmediate","promiseMap","uncaughtExceptionCount","exceptionLast","exceptionCaught","ExceptionInfo","findMatchingCatch","getExceptionMessageCommon","Browser","requestFullscreen","requestFullScreen","setCanvasSize","getUserMedia","createContext","getPreloadedImageData__data","wget","MONTH_DAYS_REGULAR","MONTH_DAYS_LEAP","MONTH_DAYS_REGULAR_CUMULATIVE","MONTH_DAYS_LEAP_CUMULATIVE","isLeapYear","ydayFromDate","SYSCALLS","preloadPlugins","FS_modeStringToFlags","FS_getMode","FS_stdin_getChar_buffer","FS_stdin_getChar","FS_readFile","FS_root","FS_mounts","FS_devices","FS_streams","FS_nextInode","FS_nameTable","FS_currentPath","FS_initialized","FS_ignorePermissions","FS_filesystems","FS_syncFSRequests","FS_readFiles","FS_lookupPath","FS_getPath","FS_hashName","FS_hashAddNode","FS_hashRemoveNode","FS_lookupNode","FS_createNode","FS_destroyNode","FS_isRoot","FS_isMountpoint","FS_isFile","FS_isDir","FS_isLink","FS_isChrdev","FS_isBlkdev","FS_isFIFO","FS_isSocket","FS_flagsToPermissionString","FS_nodePermissions","FS_mayLookup","FS_mayCreate","FS_mayDelete","FS_mayOpen","FS_checkOpExists","FS_nextfd","FS_getStreamChecked","FS_getStream","FS_createStream","FS_closeStream","FS_dupStream","FS_doSetAttr","FS_chrdev_stream_ops","FS_major","FS_minor","FS_makedev","FS_registerDevice","FS_getDevice","FS_getMounts","FS_syncfs","FS_mount","FS_unmount","FS_lookup","FS_mknod","FS_statfs","FS_statfsStream","FS_statfsNode","FS_create","FS_mkdir","FS_mkdev","FS_symlink","FS_rename","FS_rmdir","FS_readdir","FS_readlink","FS_stat","FS_fstat","FS_lstat","FS_doChmod","FS_chmod","FS_lchmod","FS_fchmod","FS_doChown","FS_chown","FS_lchown","FS_fchown","FS_doTruncate","FS_truncate","FS_ftruncate","FS_utime","FS_open","FS_close","FS_isClosed","FS_llseek","FS_read","FS_write","FS_mmap","FS_msync","FS_ioctl","FS_writeFile","FS_cwd","FS_chdir","FS_createDefaultDirectories","FS_createDefaultDevices","FS_createSpecialDirectories","FS_createStandardStreams","FS_staticInit","FS_init","FS_quit","FS_findObject","FS_analyzePath","FS_createFile","FS_forceLoadFile","FS_absolutePath","FS_createFolder","FS_createLink","FS_joinPath","FS_mmapAlloc","FS_standardizePath","TTY","PIPEFS","SOCKFS","tempFixedLengthArray","miniTempWebGLFloatBuffers","miniTempWebGLIntBuffers","GL","AL","GLUT","EGL","GLEW","IDBStore","SDL","SDL_gfx","allocateUTF8","allocateUTF8OnStack","print","printErr","jstoi_s","InternalError","BindingError","throwInternalError","throwBindingError","registeredTypes","awaitingDependencies","typeDependencies","tupleRegistrations","structRegistrations","sharedRegisterType","whenDependentTypesAreResolved","getTypeName","getFunctionName","heap32VectorToArray","requireRegisteredType","usesDestructorStack","checkArgCount","getRequiredArgCount","createJsInvoker","UnboundTypeError","GenericWireTypeSize","EmValType","EmValOptionalType","throwUnboundTypeError","ensureOverloadTable","exposePublicSymbol","replacePublicSymbol","createNamedFunction","embindRepr","registeredInstances","getBasestPointer","getInheritedInstance","registeredPointers","registerType","integerReadValueFromPointer","enumReadValueFromPointer","floatReadValueFromPointer","assertIntegerRange","readPointer","runDestructors","craftInvokerFunction","embind__requireFunction","genericPointerToWireType","constNoSmartPtrRawPointerToWireType","nonConstNoSmartPtrRawPointerToWireType","init_RegisteredPointer","RegisteredPointer","RegisteredPointer_fromWireType","runDestructor","releaseClassHandle","finalizationRegistry","detachFinalizer_deps","detachFinalizer","attachFinalizer","makeClassHandle","init_ClassHandle","ClassHandle","throwInstanceAlreadyDeleted","deletionQueue","flushPendingDeletes","delayFunction","RegisteredClass","shallowCopyInternalPointer","downcastPointer","upcastPointer","validateThis","char_0","char_9","makeLegalFunctionName","emval_freelist","emval_handles","emval_symbols","getStringOrSymbol","Emval","emval_get_global","emval_returnValue","emval_lookupTypes","emval_methodCallers","emval_addMethodCaller"];Ud.forEach(Pe),t.incrementExceptionRefcount=Dd,t.decrementExceptionRefcount=Ld,t.getExceptionMessage=xl;function Nd(){ue("fetchSettings")}var El={638388:()=>{typeof t<"u"&&"mjDISABLESTRING mjENABLESTRING mjFRAMESTRING mjLABELSTRING mjRNDSTRING mjTIMERSTRING mjVISSTRING".split(" ").forEach(function(i){Object.defineProperty(t,i,{get:function(){return t["get_"+i]()},set:function(s){},enumerable:!0,configurable:!0})})}},Sl=Q("___getTypeName"),na=Q("_malloc"),ia=Q("_fflush"),Pn=Q("_free"),ra=Q("_emscripten_stack_get_end"),yl=Q("_strerror"),ge=Q("_setThrew"),Ml=Q("__emscripten_tempret_set"),Tl=Q("_emscripten_stack_init"),wl=Q("__emscripten_stack_restore"),bl=Q("__emscripten_stack_alloc"),Al=Q("_emscripten_stack_get_current"),sa=Q("___cxa_decrement_exception_refcount"),Qr=Q("___cxa_increment_exception_refcount"),Rl=Q("___get_exception_message"),Cl=Q("___cxa_can_catch"),Pl=Q("___cxa_get_exception_ptr");function Od(i){Sl=ie("__getTypeName",1),na=ie("malloc",1),ia=ie("fflush",1),Pn=ie("free",1),ra=i.emscripten_stack_get_end,i.emscripten_stack_get_base,yl=ie("strerror",1),ge=ie("setThrew",2),Ml=ie("_emscripten_tempret_set",1),Tl=i.emscripten_stack_init,i.emscripten_stack_get_free,wl=i._emscripten_stack_restore,bl=i._emscripten_stack_alloc,Al=i.emscripten_stack_get_current,sa=ie("__cxa_decrement_exception_refcount",1),Qr=ie("__cxa_increment_exception_refcount",1),Rl=ie("__get_exception_message",3),Cl=ie("__cxa_can_catch",3),Pl=ie("__cxa_get_exception_ptr",1)}var Dl={__assert_fail:gn,__cxa_begin_catch:On,__cxa_current_primary_exception:lr,__cxa_end_catch:Ir,__cxa_find_matching_catch_2:Ur,__cxa_find_matching_catch_3:Nr,__cxa_find_matching_catch_4:Vs,__cxa_rethrow:Or,__cxa_rethrow_primary_exception:Gs,__cxa_throw:Ws,__cxa_uncaught_exceptions:Xs,__resumeException:$s,__syscall_dup3:Lt,__syscall_fcntl64:qt,__syscall_fstat64:Kt,__syscall_ioctl:cr,__syscall_lstat64:zn,__syscall_newfstatat:Du,__syscall_openat:Lu,__syscall_stat64:Fu,_abort_js:Iu,_embind_register_bigint:Nu,_embind_register_bool:Ou,_embind_register_class:eh,_embind_register_class_class_function:rh,_embind_register_class_constructor:sh,_embind_register_class_function:ah,_embind_register_class_property:oh,_embind_register_constant:lh,_embind_register_emval:ol,_embind_register_enum:uh,_embind_register_enum_value:hh,_embind_register_float:fh,_embind_register_function:ph,_embind_register_integer:mh,_embind_register_memory_view:_h,_embind_register_optional:vh,_embind_register_std_string:xh,_embind_register_std_wstring:bh,_embind_register_user_type:Ah,_embind_register_void:Rh,_emscripten_throw_longjmp:Ch,_emval_as:Ph,_emval_call:Dh,_emval_call_method:Fh,_emval_decref:Qs,_emval_get_global:Ih,_emval_get_method_caller:Oh,_emval_get_property:kh,_emval_incref:Bh,_emval_is_number:zh,_emval_is_string:Hh,_emval_new_array:Vh,_emval_new_cstring:Gh,_emval_run_destructors:Wh,_emval_take_value:Xh,_emval_throw:$h,_localtime_js:Jh,_mktime_js:Qh,_tzset_js:ed,clock_time_get:nd,emscripten_asm_const_int:sd,emscripten_date_now:pl,emscripten_get_heap_max:ad,emscripten_get_now:fl,emscripten_resize_heap:cd,environ_get:hd,environ_sizes_get:dd,exit:md,fd_close:_d,fd_read:vd,fd_seek:xd,fd_write:Sd,invoke_ddd:cp,invoke_dddi:Af,invoke_dddidi:Rf,invoke_ddidi:bf,invoke_di:Cf,invoke_dii:gf,invoke_diii:Zd,invoke_diiii:wf,invoke_diiiidd:Mf,invoke_diiiidi:ef,invoke_diiiii:$d,invoke_diiiiii:of,invoke_diiiiiii:Pf,invoke_diiiiiiiii:sf,invoke_diiiiiiiiiiii:af,invoke_fiii:Ep,invoke_i:jd,invoke_id:rp,invoke_ii:zd,invoke_iid:Bf,invoke_iidddd:pp,invoke_iidiii:mf,invoke_iidiiid:ff,invoke_iif:fp,invoke_iii:kd,invoke_iiid:_f,invoke_iiididdddddd:pf,invoke_iiidiiiiiiii:df,invoke_iiii:Gd,invoke_iiiidddiiiii:Lf,invoke_iiiii:Kd,invoke_iiiiid:Yf,invoke_iiiiii:Wf,invoke_iiiiiii:Hf,invoke_iiiiiiii:kf,invoke_iiiiiiiidd:Kf,invoke_iiiiiiiii:yf,invoke_iiiiiiiiii:Vf,invoke_iiiiiiiiiidddiiiiiiiii:hf,invoke_iiiiiiiiiii:xp,invoke_iiiiiiiiiiii:Sp,invoke_iiiiiiiiiiiii:ip,invoke_iiij:Gf,invoke_iiji:qf,invoke_j:gp,invoke_ji:np,invoke_jiiii:Xf,invoke_jij:tp,invoke_v:Vd,invoke_vi:Hd,invoke_vid:zf,invoke_viddd:$f,invoke_vidddd:jf,invoke_vidi:Tf,invoke_vidiii:cf,invoke_vii:Xd,invoke_viid:Ef,invoke_viiddi:ep,invoke_viiddidi:Qf,invoke_viiddii:Df,invoke_viidi:xf,invoke_viidii:Qd,invoke_viidiii:Of,invoke_viidiiid:Uf,invoke_viidiiiii:uf,invoke_viidiiiiiiii:lf,invoke_viii:Bd,invoke_viiid:nf,invoke_viiidd:Jf,invoke_viiidi:vf,invoke_viiididdddddd:Nf,invoke_viiidiiiiiiii:If,invoke_viiii:Yd,invoke_viiiiddd:Zf,invoke_viiiidi:up,invoke_viiiifi:hp,invoke_viiiii:Wd,invoke_viiiiid:tf,invoke_viiiiii:qd,invoke_viiiiiii:Jd,invoke_viiiiiiii:Sf,invoke_viiiiiiiiii:op,invoke_viiiiiiiiiidddiiiiiiiii:Ff,invoke_viiiiiiiiiiid:rf,invoke_viiiiiiiiiiiii:ap,invoke_viiiiiiiiiiiiiii:yp,invoke_viiiiiiiiiiiiiiiiii:lp,invoke_viiiij:mp,invoke_viij:_p,invoke_viijii:vp,invoke_vij:dp,invoke_vijjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjj:sp,llvm_eh_typeid_for:yd},vi=await Ce();function kd(i,s,l){var c=k();try{return xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function Bd(i,s,l,c){var d=k();try{xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function zd(i,s){var l=k();try{return xe(i)(s)}catch(c){if(G(l),!(c instanceof T))throw c;ge(1,0)}}function Hd(i,s){var l=k();try{xe(i)(s)}catch(c){if(G(l),!(c instanceof T))throw c;ge(1,0)}}function Vd(i){var s=k();try{xe(i)()}catch(l){if(G(s),!(l instanceof T))throw l;ge(1,0)}}function Gd(i,s,l,c){var d=k();try{return xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function Wd(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function Xd(i,s,l){var c=k();try{xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function $d(i,s,l,c,d,_){var M=k();try{return xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function jd(i){var s=k();try{return xe(i)()}catch(l){if(G(s),!(l instanceof T))throw l;ge(1,0)}}function qd(i,s,l,c,d,_,M){var w=k();try{xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function Yd(i,s,l,c,d){var _=k();try{xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;ge(1,0)}}function Kd(i,s,l,c,d){var _=k();try{return xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;ge(1,0)}}function Zd(i,s,l,c){var d=k();try{return xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function Jd(i,s,l,c,d,_,M,w){var F=k();try{xe(i)(s,l,c,d,_,M,w)}catch(W){if(G(F),!(W instanceof T))throw W;ge(1,0)}}function Qd(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function ef(i,s,l,c,d,_,M){var w=k();try{return xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function tf(i,s,l,c,d,_,M){var w=k();try{xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function nf(i,s,l,c,d){var _=k();try{xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;ge(1,0)}}function rf(i,s,l,c,d,_,M,w,F,W,Z,le,de){var re=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de)}catch(pe){if(G(re),!(pe instanceof T))throw pe;ge(1,0)}}function sf(i,s,l,c,d,_,M,w,F,W){var Z=k();try{return xe(i)(s,l,c,d,_,M,w,F,W)}catch(le){if(G(Z),!(le instanceof T))throw le;ge(1,0)}}function af(i,s,l,c,d,_,M,w,F,W,Z,le,de){var re=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de)}catch(pe){if(G(re),!(pe instanceof T))throw pe;ge(1,0)}}function of(i,s,l,c,d,_,M){var w=k();try{return xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function lf(i,s,l,c,d,_,M,w,F,W,Z,le){var de=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le)}catch(re){if(G(de),!(re instanceof T))throw re;ge(1,0)}}function cf(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function uf(i,s,l,c,d,_,M,w,F){var W=k();try{xe(i)(s,l,c,d,_,M,w,F)}catch(Z){if(G(W),!(Z instanceof T))throw Z;ge(1,0)}}function hf(i,s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct,mt,Zt,Vt){var nn=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct,mt,Zt,Vt)}catch(At){if(G(nn),!(At instanceof T))throw At;ge(1,0)}}function df(i,s,l,c,d,_,M,w,F,W,Z,le){var de=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z,le)}catch(re){if(G(de),!(re instanceof T))throw re;ge(1,0)}}function ff(i,s,l,c,d,_,M){var w=k();try{return xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function pf(i,s,l,c,d,_,M,w,F,W,Z,le){var de=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z,le)}catch(re){if(G(de),!(re instanceof T))throw re;ge(1,0)}}function mf(i,s,l,c,d,_){var M=k();try{return xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function _f(i,s,l,c){var d=k();try{return xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function gf(i,s,l){var c=k();try{return xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function vf(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function xf(i,s,l,c,d){var _=k();try{xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;ge(1,0)}}function Ef(i,s,l,c){var d=k();try{xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function Sf(i,s,l,c,d,_,M,w,F){var W=k();try{xe(i)(s,l,c,d,_,M,w,F)}catch(Z){if(G(W),!(Z instanceof T))throw Z;ge(1,0)}}function yf(i,s,l,c,d,_,M,w,F){var W=k();try{return xe(i)(s,l,c,d,_,M,w,F)}catch(Z){if(G(W),!(Z instanceof T))throw Z;ge(1,0)}}function Mf(i,s,l,c,d,_,M){var w=k();try{return xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function Tf(i,s,l,c){var d=k();try{xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function wf(i,s,l,c,d){var _=k();try{return xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;ge(1,0)}}function bf(i,s,l,c,d){var _=k();try{return xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;ge(1,0)}}function Af(i,s,l,c){var d=k();try{return xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function Rf(i,s,l,c,d,_){var M=k();try{return xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function Cf(i,s){var l=k();try{return xe(i)(s)}catch(c){if(G(l),!(c instanceof T))throw c;ge(1,0)}}function Pf(i,s,l,c,d,_,M,w){var F=k();try{return xe(i)(s,l,c,d,_,M,w)}catch(W){if(G(F),!(W instanceof T))throw W;ge(1,0)}}function Df(i,s,l,c,d,_,M){var w=k();try{xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function Lf(i,s,l,c,d,_,M,w,F,W,Z,le){var de=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z,le)}catch(re){if(G(de),!(re instanceof T))throw re;ge(1,0)}}function Ff(i,s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct,mt,Zt,Vt,nn){var At=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct,mt,Zt,Vt,nn)}catch(Zn){if(G(At),!(Zn instanceof T))throw Zn;ge(1,0)}}function If(i,s,l,c,d,_,M,w,F,W,Z,le,de){var re=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de)}catch(pe){if(G(re),!(pe instanceof T))throw pe;ge(1,0)}}function Uf(i,s,l,c,d,_,M,w){var F=k();try{xe(i)(s,l,c,d,_,M,w)}catch(W){if(G(F),!(W instanceof T))throw W;ge(1,0)}}function Nf(i,s,l,c,d,_,M,w,F,W,Z,le,de){var re=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de)}catch(pe){if(G(re),!(pe instanceof T))throw pe;ge(1,0)}}function Of(i,s,l,c,d,_,M){var w=k();try{xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function kf(i,s,l,c,d,_,M,w){var F=k();try{return xe(i)(s,l,c,d,_,M,w)}catch(W){if(G(F),!(W instanceof T))throw W;ge(1,0)}}function Bf(i,s,l){var c=k();try{return xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function zf(i,s,l){var c=k();try{xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function Hf(i,s,l,c,d,_,M){var w=k();try{return xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function Vf(i,s,l,c,d,_,M,w,F,W){var Z=k();try{return xe(i)(s,l,c,d,_,M,w,F,W)}catch(le){if(G(Z),!(le instanceof T))throw le;ge(1,0)}}function Gf(i,s,l,c){var d=k();try{return xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function Wf(i,s,l,c,d,_){var M=k();try{return xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function Xf(i,s,l,c,d){var _=k();try{return xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;return ge(1,0),0n}}function $f(i,s,l,c,d){var _=k();try{xe(i)(s,l,c,d)}catch(M){if(G(_),!(M instanceof T))throw M;ge(1,0)}}function jf(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function qf(i,s,l,c){var d=k();try{return xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function Yf(i,s,l,c,d,_){var M=k();try{return xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function Kf(i,s,l,c,d,_,M,w,F,W){var Z=k();try{return xe(i)(s,l,c,d,_,M,w,F,W)}catch(le){if(G(Z),!(le instanceof T))throw le;ge(1,0)}}function Zf(i,s,l,c,d,_,M,w){var F=k();try{xe(i)(s,l,c,d,_,M,w)}catch(W){if(G(F),!(W instanceof T))throw W;ge(1,0)}}function Jf(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function Qf(i,s,l,c,d,_,M,w){var F=k();try{xe(i)(s,l,c,d,_,M,w)}catch(W){if(G(F),!(W instanceof T))throw W;ge(1,0)}}function ep(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function tp(i,s,l){var c=k();try{return xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;return ge(1,0),0n}}function np(i,s){var l=k();try{return xe(i)(s)}catch(c){if(G(l),!(c instanceof T))throw c;return ge(1,0),0n}}function ip(i,s,l,c,d,_,M,w,F,W,Z,le,de){var re=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de)}catch(pe){if(G(re),!(pe instanceof T))throw pe;ge(1,0)}}function rp(i,s){var l=k();try{return xe(i)(s)}catch(c){if(G(l),!(c instanceof T))throw c;ge(1,0)}}function sp(i,s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct,mt,Zt,Vt,nn,At,Zn,es,bp,Ap,Rp,Cp,Pp,Dp,Lp,Fp,Ip,Up,Np,Op,kp,Bp,zp,Hp,Vp,Gp,Wp,Xp,$p,jp,qp,Yp,Kp,Zp,Jp,Qp,em,tm,nm,im,rm,sm,am,om,lm,cm,um,hm,dm,fm,pm,mm,_m,gm,vm,xm,Em,Sm,ym,Mm,Tm,wm,bm,Am,Rm,Cm,Pm,Dm){var Lm=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct,mt,Zt,Vt,nn,At,Zn,es,bp,Ap,Rp,Cp,Pp,Dp,Lp,Fp,Ip,Up,Np,Op,kp,Bp,zp,Hp,Vp,Gp,Wp,Xp,$p,jp,qp,Yp,Kp,Zp,Jp,Qp,em,tm,nm,im,rm,sm,am,om,lm,cm,um,hm,dm,fm,pm,mm,_m,gm,vm,xm,Em,Sm,ym,Mm,Tm,wm,bm,Am,Rm,Cm,Pm,Dm)}catch(Nl){if(G(Lm),!(Nl instanceof T))throw Nl;ge(1,0)}}function ap(i,s,l,c,d,_,M,w,F,W,Z,le,de,re){var pe=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de,re)}catch(We){if(G(pe),!(We instanceof T))throw We;ge(1,0)}}function op(i,s,l,c,d,_,M,w,F,W,Z){var le=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z)}catch(de){if(G(le),!(de instanceof T))throw de;ge(1,0)}}function lp(i,s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct){var mt=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We,ct,st,Ct)}catch(Zt){if(G(mt),!(Zt instanceof T))throw Zt;ge(1,0)}}function cp(i,s,l){var c=k();try{return xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function up(i,s,l,c,d,_,M){var w=k();try{xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function hp(i,s,l,c,d,_,M){var w=k();try{xe(i)(s,l,c,d,_,M)}catch(F){if(G(w),!(F instanceof T))throw F;ge(1,0)}}function dp(i,s,l){var c=k();try{xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function fp(i,s,l){var c=k();try{return xe(i)(s,l)}catch(d){if(G(c),!(d instanceof T))throw d;ge(1,0)}}function pp(i,s,l,c,d,_){var M=k();try{return xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function mp(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function _p(i,s,l,c){var d=k();try{xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function gp(i){var s=k();try{return xe(i)()}catch(l){if(G(s),!(l instanceof T))throw l;return ge(1,0),0n}}function vp(i,s,l,c,d,_){var M=k();try{xe(i)(s,l,c,d,_)}catch(w){if(G(M),!(w instanceof T))throw w;ge(1,0)}}function xp(i,s,l,c,d,_,M,w,F,W,Z){var le=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z)}catch(de){if(G(le),!(de instanceof T))throw de;ge(1,0)}}function Ep(i,s,l,c){var d=k();try{return xe(i)(s,l,c)}catch(_){if(G(d),!(_ instanceof T))throw _;ge(1,0)}}function Sp(i,s,l,c,d,_,M,w,F,W,Z,le){var de=k();try{return xe(i)(s,l,c,d,_,M,w,F,W,Z,le)}catch(re){if(G(de),!(re instanceof T))throw re;ge(1,0)}}function yp(i,s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We){var ct=k();try{xe(i)(s,l,c,d,_,M,w,F,W,Z,le,de,re,pe,We)}catch(st){if(G(ct),!(st instanceof T))throw st;ge(1,0)}}var Ll;function Mp(){Tl(),q()}function aa(){if(Fe>0){Ye=aa;return}if(Mp(),qe(),Fe>0){Ye=aa;return}function i(){var s;D(!Ll),Ll=!0,t.calledRun=!0,!B&&(Ne(),Be==null||Be(t),(s=t.onRuntimeInitialized)==null||s.call(t),te("onRuntimeInitialized"),D(!t._main,'compiled without a main, but one is present. if you added it from JS, use Module["onRuntimeInitialized"]'),Rt())}t.setStatus?(t.setStatus("Running..."),setTimeout(()=>{setTimeout(()=>t.setStatus(""),1),i()},1)):i(),P()}function Tp(){var i=O,s=U,l=!1;O=U=c=>{l=!0};try{ia(0),["stdout","stderr"].forEach(c=>{var F;var d=S.analyzePath("/dev/"+c);if(d){var _=d.object,M=_.rdev,w=Ge.ttys[M];(F=w==null?void 0:w.output)!=null&&F.length&&(l=!0)}})}catch{}O=i,U=s,l&&De("stdio streams had content in them that was not flushed. you should set EXIT_RUNTIME to 1 (see the Emscripten FAQ), or make sure to emit a newline when you printf etc.")}function wp(){if(t.preInit)for(typeof t.preInit=="function"&&(t.preInit=[t.preInit]);t.preInit.length>0;)t.preInit.shift()();te("preInit")}wp(),aa(),xt?e=t:e=new Promise((i,s)=>{Be=i,Ze=s});for(const i of Object.keys(t))i in r||Object.defineProperty(r,i,{configurable:!0,get(){$(`Access to module property ('${i}') is no longer possible via the module constructor argument; Instead, use the result of the module constructor.`)}});return e});const Bm=""+new URL("mujoco-Mp9KyG2b.wasm",import.meta.url).href;/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const zm={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"};/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Gc=([r,e,t])=>{const n=document.createElementNS("http://www.w3.org/2000/svg",r);return Object.keys(e).forEach(a=>{n.setAttribute(a,String(e[a]))}),t!=null&&t.length&&t.forEach(a=>{const o=Gc(a);n.appendChild(o)}),n},Rr=(r,e={})=>{const n={...zm,...e};return Gc(["svg",n,r])};/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Hm=[["path",{d:"M12 5v14"}],["path",{d:"m19 12-7 7-7-7"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Vm=[["path",{d:"m12 19-7-7 7-7"}],["path",{d:"M19 12H5"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Gm=[["path",{d:"M5 12h14"}],["path",{d:"m12 5 7 7-7 7"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Wm=[["path",{d:"m18 9-6-6-6 6"}],["path",{d:"M12 3v14"}],["path",{d:"M5 21h14"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Xm=[["path",{d:"m5 12 7-7 7 7"}],["path",{d:"M12 19V5"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const $m=[["circle",{cx:"12",cy:"12",r:"3"}],["path",{d:"M3 7V5a2 2 0 0 1 2-2h2"}],["path",{d:"M17 3h2a2 2 0 0 1 2 2v2"}],["path",{d:"M21 17v2a2 2 0 0 1-2 2h-2"}],["path",{d:"M7 21H5a2 2 0 0 1-2-2v-2"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const jm=[["line",{x1:"6",x2:"10",y1:"11",y2:"11"}],["line",{x1:"8",x2:"8",y1:"9",y2:"13"}],["line",{x1:"15",x2:"15.01",y1:"12",y2:"12"}],["line",{x1:"18",x2:"18.01",y1:"10",y2:"10"}],["path",{d:"M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5z"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const qm=[["path",{d:"M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"}],["path",{d:"M9 18c-4.51 2-5-2-7-2"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Wc=[["path",{d:"M10 8h.01"}],["path",{d:"M12 12h.01"}],["path",{d:"M14 8h.01"}],["path",{d:"M16 12h.01"}],["path",{d:"M18 8h.01"}],["path",{d:"M6 8h.01"}],["path",{d:"M7 16h10"}],["path",{d:"M8 12h.01"}],["rect",{width:"20",height:"16",x:"2",y:"4",rx:"2"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ym=[["path",{d:"M20 9V7a2 2 0 0 0-2-2h-6"}],["path",{d:"m15 2-3 3 3 3"}],["path",{d:"M20 13v5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h2"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Xc=[["path",{d:"M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z"}],["path",{d:"M16 9a5 5 0 0 1 0 6"}],["path",{d:"M19.364 18.364a9 9 0 0 0 0-12.728"}]];/**
 * @license lucide v0.563.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Km=[["path",{d:"M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z"}],["line",{x1:"22",x2:"16",y1:"9",y2:"15"}],["line",{x1:"16",x2:"22",y1:"9",y2:"15"}]],Yi=(r,e,t)=>Math.min(t,Math.max(e,r)),Zm=2*Math.PI;function ts(r,e,[t,n],a){let o=a;if(r*e>=0){const u=Math.abs(e);let h=0;for(;h<t.length&&u>t[h];)h++;h?h===t.length?o=n[h-1]:o=n[h-1]+(n[h]-n[h-1])*(u-t[h-1])/(t[h]-t[h-1]):o=n[0]}return Yi(r,-o,o)}class Jm{constructor(e,t,n){this.mj=e,this.m=t,this.c=n,this.d=new e.MjData(t),this.reset()}reset(){this.mj.mj_resetData(this.m,this.d),this.d.qpos.set(this.c.home_qpos),this.mj.mj_forward(this.m,this.d),this.command=[0,0,0,0],this.offsets=new Float64Array(12),this.heading=null,this.gait=0,this.jumping=!1,this.phase="站立",this.message="",this.messageUntil=0,this.takeoff=this.landing=this.unsupportedSince=null}contactMask(){const e=this.d.contact;let t=0;for(let n=0;n<e.size();n++){const a=e.get(n),o=a.geom1,u=a.geom2;if(a.efc_address>=0&&(o===this.c.ground||u===this.c.ground)){const h=this.c.wheel_geoms.indexOf(o===this.c.ground?u:o);h>=0&&(t|=1<<h)}a.delete()}return e.delete(),t}motion(){const e=this.d.xmat,t=this.d.qvel,n=9*this.c.chassis;return{forward:e[n+1]*t[0]+e[n+4]*t[1]+e[n+7]*t[2],left:-(e[n]*t[0]+e[n+3]*t[1]+e[n+6]*t[2]),yaw:t[5],pitch:Math.asin(Yi(e[n+7],-1,1))}}requestJump(e){if(this.jumping)return;const t=this.motion();return e[1]||e[2]||this.command[1]||this.command[2]||Math.abs(t.left)>.035||Math.abs(t.yaw)>.09?this.message="横移或转向中，跳跃已锁止":Math.abs(e[3])>.018||Math.abs(this.command[3])>.018||this.contactMask()!==15?this.message="请回正俯仰，等待四轮着地":(this.start=this.d.time-this.c.crouch,this.takeoff=this.landing=this.unsupportedSince=null,this.pushed=!1,this.command.fill(0,1),this.offsets.fill(0),this.jumping=!0,this.message=""),this.messageUntil=this.d.time+1.5,this.jumping}step(e){const{mj:t,m:n,d:a,c:o}=this;for(let u=0;u<(this.jumping?1:4);u++){const h=o.slew[u]*o.dt;this.command[u]+=Yi(e[u]-this.command[u],-h,h)}this.jumping?(t.mj_step1(n,a),this.jumpTorques(),t.mj_step2(n,a),this.landing!==null&&this.phase==="站立"&&(this.jumping=!1)):(this.driveTorques(),t.mj_step(n,a))}driveTorques(){const{c:e,d:t}=this,[n,a,o,u]=this.command,h=Math.min(1,Math.max(Math.abs(a)/.05,Math.abs(o)/.18)),p=t.xmat,f=9*e.chassis,g=Math.atan2(-p[f+1],p[f+4]);(this.heading===null||h<.02)&&(this.heading=g),this.heading+=o*e.dt;const v=this.heading-g,x=o+h*Yi(1.8*Math.atan2(Math.sin(v),Math.cos(v)),-.25,.25);this.gait=(this.gait+e.dt/e.gait_period)%1;const y=t.qpos,R=t.qvel,C=t.qfrc_applied;for(let E=0;E<4;E++){const m=(this.gait+(E===1||E===2?.5:0))%1,O=(m<.5?.25-m:m-.75)*e.gait_period,U=Math.sin(Zm*m),L=(-a-x*e.feet[E][1])*O,B=h*(.056*(m>=.5?U*U:0)-.04)-u*e.feet[E][1]-.3*Math.abs(u);for(let q=0;q<3;q++){const P=e.leg_index[E][q],T=e.leg_dofs[P],z=e.inverse_jac[E][q],K=z[0]*L+z[2]*B,te=Yi(e.leg_targets[P]+K,...e.leg_limits[P]),Q=e.stance_torque[P]+360*(te-y[e.leg_positions[P]])-9*R[T]+8*(K-this.offsets[P])/e.dt+h*U*e.home_load[P];C[T]=ts(Q,R[T],e.drive,e.brake),this.offsets[P]=K}const D=e.wheel_dofs[E],H=R[D];C[D]=ts(.75*((n+x*e.feet[E][0])/e.radius[E]-H),H,e.hub,e.hub_peak)}this.phase=this.command.some(Boolean)?"行驶":"站立"}jumpTorques(){const{c:e,d:t}=this,n=t.time-this.start,a=this.contactMask();n>=e.push&&this.takeoff===null?a?(this.pushed=!0,this.unsupportedSince=null):this.pushed&&(this.unsupportedSince??(this.unsupportedSince=n),n-this.unsupportedSince>=.004-1e-10&&(this.takeoff=this.unsupportedSince)):this.takeoff!==null&&this.landing===null&&a&&(this.landing=n);let o=e.leg_targets,u=e.crouched,h=n-e.crouch,p=e.push-e.crouch,f=300,g=12;n<e.push?this.phase="下蹲":this.landing!==null?(h=n-this.landing-e.land,o=e.landing_pose,u=e.leg_targets,p=e.recover,h<0?(this.phase="落地",f=65,g=5):this.phase=h<p?"复位":"站立"):(this.phase=this.takeoff===null?"蹬地":"腾空",n<e.push+e.push_time||this.takeoff===null?(f=440,g=13,o=e.crouched,u=e.extended,h=n-e.push,p=e.push_time):(o=e.extended,u=e.flight_pose,h=n-Math.max(this.takeoff,e.push+e.push_time),p=.12));const v=Yi(h/p,0,1),x=v**3*(10+v*(-15+6*v)),y=30*v*v*(1-v)**2/p,R=t.xpos,C=t.xanchor,E=t.xaxis,m=t.qfrc_bias,O=t.qpos,U=t.qvel,L=t.qfrc_applied;for(let B=0;B<4;B++){const D=3*e.wheel_bodies[B];for(const q of e.leg_index[B]){const P=e.leg_dofs[q],T=3*e.leg_joints[q],z=u[q]-o[q],K=E[T]*(R[D+1]-C[T+1])-E[T+1]*(R[D]-C[T]),te=a&1<<B?e.wheel_load*K:0,Q=m[P]-te+f*(o[q]+z*x-O[e.leg_positions[q]])+g*(z*y-U[P]);L[P]=ts(Q,U[P],e.drive,e.brake)}const H=e.wheel_dofs[B];L[H]=ts(.7*(this.command[0]/e.radius[B]-U[H]),U[H],e.hub,e.hub_peak)}}}/**
 * @license
 * Copyright 2010-2025 Three.js Authors
 * SPDX-License-Identifier: MIT
 */const Po="180",Ji={ROTATE:0,DOLLY:1,PAN:2},Ki={ROTATE:0,PAN:1,DOLLY_PAN:2,DOLLY_ROTATE:3},Qm=0,kl=1,e_=2,$c=1,t_=2,$n=3,ci=0,cn=1,jn=2,ai=0,Qi=1,Bl=2,zl=3,Hl=4,n_=5,bi=100,i_=101,r_=102,s_=103,a_=104,o_=200,l_=201,c_=202,u_=203,Ba=204,za=205,h_=206,d_=207,f_=208,p_=209,m_=210,__=211,g_=212,v_=213,x_=214,Ha=0,Va=1,Ga=2,tr=3,Wa=4,Xa=5,$a=6,ja=7,jc=0,E_=1,S_=2,oi=0,y_=1,M_=2,T_=3,w_=4,b_=5,A_=6,R_=7,qc=300,nr=301,ir=302,qa=303,Ya=304,Bs=306,Ls=1e3,Ri=1001,Ka=1002,wn=1003,C_=1004,ns=1005,Ln=1006,oa=1007,Ci=1008,Un=1009,Yc=1010,Kc=1011,Er=1012,Do=1013,Pi=1014,qn=1015,Cr=1016,Lo=1017,Fo=1018,Sr=1020,Zc=35902,Jc=35899,Qc=1021,eu=1022,Tn=1023,yr=1026,Mr=1027,tu=1028,Io=1029,nu=1030,Uo=1031,No=1033,ws=33776,bs=33777,As=33778,Rs=33779,Za=35840,Ja=35841,Qa=35842,eo=35843,to=36196,no=37492,io=37496,ro=37808,so=37809,ao=37810,oo=37811,lo=37812,co=37813,uo=37814,ho=37815,fo=37816,po=37817,mo=37818,_o=37819,go=37820,vo=37821,xo=36492,Eo=36494,So=36495,yo=36283,Mo=36284,To=36285,wo=36286,P_=3200,D_=3201,iu=0,L_=1,si="",dn="srgb",rr="srgb-linear",Fs="linear",Tt="srgb",Ui=7680,Vl=519,F_=512,I_=513,U_=514,ru=515,N_=516,O_=517,k_=518,B_=519,Gl=35044,Wl="300 es",Fn=2e3,Is=2001;class Fi{addEventListener(e,t){this._listeners===void 0&&(this._listeners={});const n=this._listeners;n[e]===void 0&&(n[e]=[]),n[e].indexOf(t)===-1&&n[e].push(t)}hasEventListener(e,t){const n=this._listeners;return n===void 0?!1:n[e]!==void 0&&n[e].indexOf(t)!==-1}removeEventListener(e,t){const n=this._listeners;if(n===void 0)return;const a=n[e];if(a!==void 0){const o=a.indexOf(t);o!==-1&&a.splice(o,1)}}dispatchEvent(e){const t=this._listeners;if(t===void 0)return;const n=t[e.type];if(n!==void 0){e.target=this;const a=n.slice(0);for(let o=0,u=a.length;o<u;o++)a[o].call(this,e);e.target=null}}}const Jt=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"],Cs=Math.PI/180,bo=180/Math.PI;function Pr(){const r=Math.random()*4294967295|0,e=Math.random()*4294967295|0,t=Math.random()*4294967295|0,n=Math.random()*4294967295|0;return(Jt[r&255]+Jt[r>>8&255]+Jt[r>>16&255]+Jt[r>>24&255]+"-"+Jt[e&255]+Jt[e>>8&255]+"-"+Jt[e>>16&15|64]+Jt[e>>24&255]+"-"+Jt[t&63|128]+Jt[t>>8&255]+"-"+Jt[t>>16&255]+Jt[t>>24&255]+Jt[n&255]+Jt[n>>8&255]+Jt[n>>16&255]+Jt[n>>24&255]).toLowerCase()}function ut(r,e,t){return Math.max(e,Math.min(t,r))}function z_(r,e){return(r%e+e)%e}function la(r,e,t){return(1-t)*r+t*e}function fr(r,e){switch(e.constructor){case Float32Array:return r;case Uint32Array:return r/4294967295;case Uint16Array:return r/65535;case Uint8Array:return r/255;case Int32Array:return Math.max(r/2147483647,-1);case Int16Array:return Math.max(r/32767,-1);case Int8Array:return Math.max(r/127,-1);default:throw new Error("Invalid component type.")}}function on(r,e){switch(e.constructor){case Float32Array:return r;case Uint32Array:return Math.round(r*4294967295);case Uint16Array:return Math.round(r*65535);case Uint8Array:return Math.round(r*255);case Int32Array:return Math.round(r*2147483647);case Int16Array:return Math.round(r*32767);case Int8Array:return Math.round(r*127);default:throw new Error("Invalid component type.")}}const H_={DEG2RAD:Cs};class nt{constructor(e=0,t=0){nt.prototype.isVector2=!0,this.x=e,this.y=t}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,t){return this.x=e,this.y=t,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){const t=this.x,n=this.y,a=e.elements;return this.x=a[0]*t+a[3]*n+a[6],this.y=a[1]*t+a[4]*n+a[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,t){return this.x=ut(this.x,e.x,t.x),this.y=ut(this.y,e.y,t.y),this}clampScalar(e,t){return this.x=ut(this.x,e,t),this.y=ut(this.y,e,t),this}clampLength(e,t){const n=this.length();return this.divideScalar(n||1).multiplyScalar(ut(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const n=this.dot(e)/t;return Math.acos(ut(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,n=this.y-e.y;return t*t+n*n}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this}rotateAround(e,t){const n=Math.cos(t),a=Math.sin(t),o=this.x-e.x,u=this.y-e.y;return this.x=o*n-u*a+e.x,this.y=o*a+u*n+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}}class Di{constructor(e=0,t=0,n=0,a=1){this.isQuaternion=!0,this._x=e,this._y=t,this._z=n,this._w=a}static slerpFlat(e,t,n,a,o,u,h){let p=n[a+0],f=n[a+1],g=n[a+2],v=n[a+3];const x=o[u+0],y=o[u+1],R=o[u+2],C=o[u+3];if(h===0){e[t+0]=p,e[t+1]=f,e[t+2]=g,e[t+3]=v;return}if(h===1){e[t+0]=x,e[t+1]=y,e[t+2]=R,e[t+3]=C;return}if(v!==C||p!==x||f!==y||g!==R){let E=1-h;const m=p*x+f*y+g*R+v*C,O=m>=0?1:-1,U=1-m*m;if(U>Number.EPSILON){const B=Math.sqrt(U),D=Math.atan2(B,m*O);E=Math.sin(E*D)/B,h=Math.sin(h*D)/B}const L=h*O;if(p=p*E+x*L,f=f*E+y*L,g=g*E+R*L,v=v*E+C*L,E===1-h){const B=1/Math.sqrt(p*p+f*f+g*g+v*v);p*=B,f*=B,g*=B,v*=B}}e[t]=p,e[t+1]=f,e[t+2]=g,e[t+3]=v}static multiplyQuaternionsFlat(e,t,n,a,o,u){const h=n[a],p=n[a+1],f=n[a+2],g=n[a+3],v=o[u],x=o[u+1],y=o[u+2],R=o[u+3];return e[t]=h*R+g*v+p*y-f*x,e[t+1]=p*R+g*x+f*v-h*y,e[t+2]=f*R+g*y+h*x-p*v,e[t+3]=g*R-h*v-p*x-f*y,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,t,n,a){return this._x=e,this._y=t,this._z=n,this._w=a,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,t=!0){const n=e._x,a=e._y,o=e._z,u=e._order,h=Math.cos,p=Math.sin,f=h(n/2),g=h(a/2),v=h(o/2),x=p(n/2),y=p(a/2),R=p(o/2);switch(u){case"XYZ":this._x=x*g*v+f*y*R,this._y=f*y*v-x*g*R,this._z=f*g*R+x*y*v,this._w=f*g*v-x*y*R;break;case"YXZ":this._x=x*g*v+f*y*R,this._y=f*y*v-x*g*R,this._z=f*g*R-x*y*v,this._w=f*g*v+x*y*R;break;case"ZXY":this._x=x*g*v-f*y*R,this._y=f*y*v+x*g*R,this._z=f*g*R+x*y*v,this._w=f*g*v-x*y*R;break;case"ZYX":this._x=x*g*v-f*y*R,this._y=f*y*v+x*g*R,this._z=f*g*R-x*y*v,this._w=f*g*v+x*y*R;break;case"YZX":this._x=x*g*v+f*y*R,this._y=f*y*v+x*g*R,this._z=f*g*R-x*y*v,this._w=f*g*v-x*y*R;break;case"XZY":this._x=x*g*v-f*y*R,this._y=f*y*v-x*g*R,this._z=f*g*R+x*y*v,this._w=f*g*v+x*y*R;break;default:console.warn("THREE.Quaternion: .setFromEuler() encountered an unknown order: "+u)}return t===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,t){const n=t/2,a=Math.sin(n);return this._x=e.x*a,this._y=e.y*a,this._z=e.z*a,this._w=Math.cos(n),this._onChangeCallback(),this}setFromRotationMatrix(e){const t=e.elements,n=t[0],a=t[4],o=t[8],u=t[1],h=t[5],p=t[9],f=t[2],g=t[6],v=t[10],x=n+h+v;if(x>0){const y=.5/Math.sqrt(x+1);this._w=.25/y,this._x=(g-p)*y,this._y=(o-f)*y,this._z=(u-a)*y}else if(n>h&&n>v){const y=2*Math.sqrt(1+n-h-v);this._w=(g-p)/y,this._x=.25*y,this._y=(a+u)/y,this._z=(o+f)/y}else if(h>v){const y=2*Math.sqrt(1+h-n-v);this._w=(o-f)/y,this._x=(a+u)/y,this._y=.25*y,this._z=(p+g)/y}else{const y=2*Math.sqrt(1+v-n-h);this._w=(u-a)/y,this._x=(o+f)/y,this._y=(p+g)/y,this._z=.25*y}return this._onChangeCallback(),this}setFromUnitVectors(e,t){let n=e.dot(t)+1;return n<1e-8?(n=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=n):(this._x=0,this._y=-e.z,this._z=e.y,this._w=n)):(this._x=e.y*t.z-e.z*t.y,this._y=e.z*t.x-e.x*t.z,this._z=e.x*t.y-e.y*t.x,this._w=n),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(ut(this.dot(e),-1,1)))}rotateTowards(e,t){const n=this.angleTo(e);if(n===0)return this;const a=Math.min(1,t/n);return this.slerp(e,a),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,t){const n=e._x,a=e._y,o=e._z,u=e._w,h=t._x,p=t._y,f=t._z,g=t._w;return this._x=n*g+u*h+a*f-o*p,this._y=a*g+u*p+o*h-n*f,this._z=o*g+u*f+n*p-a*h,this._w=u*g-n*h-a*p-o*f,this._onChangeCallback(),this}slerp(e,t){if(t===0)return this;if(t===1)return this.copy(e);const n=this._x,a=this._y,o=this._z,u=this._w;let h=u*e._w+n*e._x+a*e._y+o*e._z;if(h<0?(this._w=-e._w,this._x=-e._x,this._y=-e._y,this._z=-e._z,h=-h):this.copy(e),h>=1)return this._w=u,this._x=n,this._y=a,this._z=o,this;const p=1-h*h;if(p<=Number.EPSILON){const y=1-t;return this._w=y*u+t*this._w,this._x=y*n+t*this._x,this._y=y*a+t*this._y,this._z=y*o+t*this._z,this.normalize(),this}const f=Math.sqrt(p),g=Math.atan2(f,h),v=Math.sin((1-t)*g)/f,x=Math.sin(t*g)/f;return this._w=u*v+this._w*x,this._x=n*v+this._x*x,this._y=a*v+this._y*x,this._z=o*v+this._z*x,this._onChangeCallback(),this}slerpQuaternions(e,t,n){return this.copy(e).slerp(t,n)}random(){const e=2*Math.PI*Math.random(),t=2*Math.PI*Math.random(),n=Math.random(),a=Math.sqrt(1-n),o=Math.sqrt(n);return this.set(a*Math.sin(e),a*Math.cos(e),o*Math.sin(t),o*Math.cos(t))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,t=0){return this._x=e[t],this._y=e[t+1],this._z=e[t+2],this._w=e[t+3],this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._w,e}fromBufferAttribute(e,t){return this._x=e.getX(t),this._y=e.getY(t),this._z=e.getZ(t),this._w=e.getW(t),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}class Y{constructor(e=0,t=0,n=0){Y.prototype.isVector3=!0,this.x=e,this.y=t,this.z=n}set(e,t,n){return n===void 0&&(n=this.z),this.x=e,this.y=t,this.z=n,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,t){return this.x=e.x*t.x,this.y=e.y*t.y,this.z=e.z*t.z,this}applyEuler(e){return this.applyQuaternion(Xl.setFromEuler(e))}applyAxisAngle(e,t){return this.applyQuaternion(Xl.setFromAxisAngle(e,t))}applyMatrix3(e){const t=this.x,n=this.y,a=this.z,o=e.elements;return this.x=o[0]*t+o[3]*n+o[6]*a,this.y=o[1]*t+o[4]*n+o[7]*a,this.z=o[2]*t+o[5]*n+o[8]*a,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){const t=this.x,n=this.y,a=this.z,o=e.elements,u=1/(o[3]*t+o[7]*n+o[11]*a+o[15]);return this.x=(o[0]*t+o[4]*n+o[8]*a+o[12])*u,this.y=(o[1]*t+o[5]*n+o[9]*a+o[13])*u,this.z=(o[2]*t+o[6]*n+o[10]*a+o[14])*u,this}applyQuaternion(e){const t=this.x,n=this.y,a=this.z,o=e.x,u=e.y,h=e.z,p=e.w,f=2*(u*a-h*n),g=2*(h*t-o*a),v=2*(o*n-u*t);return this.x=t+p*f+u*v-h*g,this.y=n+p*g+h*f-o*v,this.z=a+p*v+o*g-u*f,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){const t=this.x,n=this.y,a=this.z,o=e.elements;return this.x=o[0]*t+o[4]*n+o[8]*a,this.y=o[1]*t+o[5]*n+o[9]*a,this.z=o[2]*t+o[6]*n+o[10]*a,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,t){return this.x=ut(this.x,e.x,t.x),this.y=ut(this.y,e.y,t.y),this.z=ut(this.z,e.z,t.z),this}clampScalar(e,t){return this.x=ut(this.x,e,t),this.y=ut(this.y,e,t),this.z=ut(this.z,e,t),this}clampLength(e,t){const n=this.length();return this.divideScalar(n||1).multiplyScalar(ut(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,t){const n=e.x,a=e.y,o=e.z,u=t.x,h=t.y,p=t.z;return this.x=a*p-o*h,this.y=o*u-n*p,this.z=n*h-a*u,this}projectOnVector(e){const t=e.lengthSq();if(t===0)return this.set(0,0,0);const n=e.dot(this)/t;return this.copy(e).multiplyScalar(n)}projectOnPlane(e){return ca.copy(this).projectOnVector(e),this.sub(ca)}reflect(e){return this.sub(ca.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const n=this.dot(e)/t;return Math.acos(ut(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,n=this.y-e.y,a=this.z-e.z;return t*t+n*n+a*a}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,t,n){const a=Math.sin(t)*e;return this.x=a*Math.sin(n),this.y=Math.cos(t)*e,this.z=a*Math.cos(n),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,t,n){return this.x=e*Math.sin(t),this.y=n,this.z=e*Math.cos(t),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this}setFromMatrixScale(e){const t=this.setFromMatrixColumn(e,0).length(),n=this.setFromMatrixColumn(e,1).length(),a=this.setFromMatrixColumn(e,2).length();return this.x=t,this.y=n,this.z=a,this}setFromMatrixColumn(e,t){return this.fromArray(e.elements,t*4)}setFromMatrix3Column(e,t){return this.fromArray(e.elements,t*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const e=Math.random()*Math.PI*2,t=Math.random()*2-1,n=Math.sqrt(1-t*t);return this.x=n*Math.cos(e),this.y=t,this.z=n*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}}const ca=new Y,Xl=new Di;class it{constructor(e,t,n,a,o,u,h,p,f){it.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,t,n,a,o,u,h,p,f)}set(e,t,n,a,o,u,h,p,f){const g=this.elements;return g[0]=e,g[1]=a,g[2]=h,g[3]=t,g[4]=o,g[5]=p,g[6]=n,g[7]=u,g[8]=f,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){const t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],this}extractBasis(e,t,n){return e.setFromMatrix3Column(this,0),t.setFromMatrix3Column(this,1),n.setFromMatrix3Column(this,2),this}setFromMatrix4(e){const t=e.elements;return this.set(t[0],t[4],t[8],t[1],t[5],t[9],t[2],t[6],t[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const n=e.elements,a=t.elements,o=this.elements,u=n[0],h=n[3],p=n[6],f=n[1],g=n[4],v=n[7],x=n[2],y=n[5],R=n[8],C=a[0],E=a[3],m=a[6],O=a[1],U=a[4],L=a[7],B=a[2],D=a[5],H=a[8];return o[0]=u*C+h*O+p*B,o[3]=u*E+h*U+p*D,o[6]=u*m+h*L+p*H,o[1]=f*C+g*O+v*B,o[4]=f*E+g*U+v*D,o[7]=f*m+g*L+v*H,o[2]=x*C+y*O+R*B,o[5]=x*E+y*U+R*D,o[8]=x*m+y*L+R*H,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[3]*=e,t[6]*=e,t[1]*=e,t[4]*=e,t[7]*=e,t[2]*=e,t[5]*=e,t[8]*=e,this}determinant(){const e=this.elements,t=e[0],n=e[1],a=e[2],o=e[3],u=e[4],h=e[5],p=e[6],f=e[7],g=e[8];return t*u*g-t*h*f-n*o*g+n*h*p+a*o*f-a*u*p}invert(){const e=this.elements,t=e[0],n=e[1],a=e[2],o=e[3],u=e[4],h=e[5],p=e[6],f=e[7],g=e[8],v=g*u-h*f,x=h*p-g*o,y=f*o-u*p,R=t*v+n*x+a*y;if(R===0)return this.set(0,0,0,0,0,0,0,0,0);const C=1/R;return e[0]=v*C,e[1]=(a*f-g*n)*C,e[2]=(h*n-a*u)*C,e[3]=x*C,e[4]=(g*t-a*p)*C,e[5]=(a*o-h*t)*C,e[6]=y*C,e[7]=(n*p-f*t)*C,e[8]=(u*t-n*o)*C,this}transpose(){let e;const t=this.elements;return e=t[1],t[1]=t[3],t[3]=e,e=t[2],t[2]=t[6],t[6]=e,e=t[5],t[5]=t[7],t[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){const t=this.elements;return e[0]=t[0],e[1]=t[3],e[2]=t[6],e[3]=t[1],e[4]=t[4],e[5]=t[7],e[6]=t[2],e[7]=t[5],e[8]=t[8],this}setUvTransform(e,t,n,a,o,u,h){const p=Math.cos(o),f=Math.sin(o);return this.set(n*p,n*f,-n*(p*u+f*h)+u+e,-a*f,a*p,-a*(-f*u+p*h)+h+t,0,0,1),this}scale(e,t){return this.premultiply(ua.makeScale(e,t)),this}rotate(e){return this.premultiply(ua.makeRotation(-e)),this}translate(e,t){return this.premultiply(ua.makeTranslation(e,t)),this}makeTranslation(e,t){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,t,0,0,1),this}makeRotation(e){const t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,n,t,0,0,0,1),this}makeScale(e,t){return this.set(e,0,0,0,t,0,0,0,1),this}equals(e){const t=this.elements,n=e.elements;for(let a=0;a<9;a++)if(t[a]!==n[a])return!1;return!0}fromArray(e,t=0){for(let n=0;n<9;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){const n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e}clone(){return new this.constructor().fromArray(this.elements)}}const ua=new it;function su(r){for(let e=r.length-1;e>=0;--e)if(r[e]>=65535)return!0;return!1}function Us(r){return document.createElementNS("http://www.w3.org/1999/xhtml",r)}function V_(){const r=Us("canvas");return r.style.display="block",r}const $l={};function Tr(r){r in $l||($l[r]=!0,console.warn(r))}function G_(r,e,t){return new Promise(function(n,a){function o(){switch(r.clientWaitSync(e,r.SYNC_FLUSH_COMMANDS_BIT,0)){case r.WAIT_FAILED:a();break;case r.TIMEOUT_EXPIRED:setTimeout(o,t);break;default:n()}}setTimeout(o,t)})}const jl=new it().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),ql=new it().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function W_(){const r={enabled:!0,workingColorSpace:rr,spaces:{},convert:function(a,o,u){return this.enabled===!1||o===u||!o||!u||(this.spaces[o].transfer===Tt&&(a.r=Yn(a.r),a.g=Yn(a.g),a.b=Yn(a.b)),this.spaces[o].primaries!==this.spaces[u].primaries&&(a.applyMatrix3(this.spaces[o].toXYZ),a.applyMatrix3(this.spaces[u].fromXYZ)),this.spaces[u].transfer===Tt&&(a.r=er(a.r),a.g=er(a.g),a.b=er(a.b))),a},workingToColorSpace:function(a,o){return this.convert(a,this.workingColorSpace,o)},colorSpaceToWorking:function(a,o){return this.convert(a,o,this.workingColorSpace)},getPrimaries:function(a){return this.spaces[a].primaries},getTransfer:function(a){return a===si?Fs:this.spaces[a].transfer},getToneMappingMode:function(a){return this.spaces[a].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(a,o=this.workingColorSpace){return a.fromArray(this.spaces[o].luminanceCoefficients)},define:function(a){Object.assign(this.spaces,a)},_getMatrix:function(a,o,u){return a.copy(this.spaces[o].toXYZ).multiply(this.spaces[u].fromXYZ)},_getDrawingBufferColorSpace:function(a){return this.spaces[a].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(a=this.workingColorSpace){return this.spaces[a].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(a,o){return Tr("THREE.ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),r.workingToColorSpace(a,o)},toWorkingColorSpace:function(a,o){return Tr("THREE.ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),r.colorSpaceToWorking(a,o)}},e=[.64,.33,.3,.6,.15,.06],t=[.2126,.7152,.0722],n=[.3127,.329];return r.define({[rr]:{primaries:e,whitePoint:n,transfer:Fs,toXYZ:jl,fromXYZ:ql,luminanceCoefficients:t,workingColorSpaceConfig:{unpackColorSpace:dn},outputColorSpaceConfig:{drawingBufferColorSpace:dn}},[dn]:{primaries:e,whitePoint:n,transfer:Tt,toXYZ:jl,fromXYZ:ql,luminanceCoefficients:t,outputColorSpaceConfig:{drawingBufferColorSpace:dn}}}),r}const gt=W_();function Yn(r){return r<.04045?r*.0773993808:Math.pow(r*.9478672986+.0521327014,2.4)}function er(r){return r<.0031308?r*12.92:1.055*Math.pow(r,.41666)-.055}let Ni;class X_{static getDataURL(e,t="image/png"){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let n;if(e instanceof HTMLCanvasElement)n=e;else{Ni===void 0&&(Ni=Us("canvas")),Ni.width=e.width,Ni.height=e.height;const a=Ni.getContext("2d");e instanceof ImageData?a.putImageData(e,0,0):a.drawImage(e,0,0,e.width,e.height),n=Ni}return n.toDataURL(t)}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){const t=Us("canvas");t.width=e.width,t.height=e.height;const n=t.getContext("2d");n.drawImage(e,0,0,e.width,e.height);const a=n.getImageData(0,0,e.width,e.height),o=a.data;for(let u=0;u<o.length;u++)o[u]=Yn(o[u]/255)*255;return n.putImageData(a,0,0),t}else if(e.data){const t=e.data.slice(0);for(let n=0;n<t.length;n++)t instanceof Uint8Array||t instanceof Uint8ClampedArray?t[n]=Math.floor(Yn(t[n]/255)*255):t[n]=Yn(t[n]);return{data:t,width:e.width,height:e.height}}else return console.warn("THREE.ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}}let $_=0;class Oo{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:$_++}),this.uuid=Pr(),this.data=e,this.dataReady=!0,this.version=0}getSize(e){const t=this.data;return typeof HTMLVideoElement<"u"&&t instanceof HTMLVideoElement?e.set(t.videoWidth,t.videoHeight,0):t instanceof VideoFrame?e.set(t.displayHeight,t.displayWidth,0):t!==null?e.set(t.width,t.height,t.depth||0):e.set(0,0,0),e}set needsUpdate(e){e===!0&&this.version++}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.images[this.uuid]!==void 0)return e.images[this.uuid];const n={uuid:this.uuid,url:""},a=this.data;if(a!==null){let o;if(Array.isArray(a)){o=[];for(let u=0,h=a.length;u<h;u++)a[u].isDataTexture?o.push(ha(a[u].image)):o.push(ha(a[u]))}else o=ha(a);n.url=o}return t||(e.images[this.uuid]=n),n}}function ha(r){return typeof HTMLImageElement<"u"&&r instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&r instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&r instanceof ImageBitmap?X_.getDataURL(r):r.data?{data:Array.from(r.data),width:r.width,height:r.height,type:r.data.constructor.name}:(console.warn("THREE.Texture: Unable to serialize Texture."),{})}let j_=0;const da=new Y;class sn extends Fi{constructor(e=sn.DEFAULT_IMAGE,t=sn.DEFAULT_MAPPING,n=Ri,a=Ri,o=Ln,u=Ci,h=Tn,p=Un,f=sn.DEFAULT_ANISOTROPY,g=si){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:j_++}),this.uuid=Pr(),this.name="",this.source=new Oo(e),this.mipmaps=[],this.mapping=t,this.channel=0,this.wrapS=n,this.wrapT=a,this.magFilter=o,this.minFilter=u,this.anisotropy=f,this.format=h,this.internalFormat=null,this.type=p,this.offset=new nt(0,0),this.repeat=new nt(1,1),this.center=new nt(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new it,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=g,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(e&&e.depth&&e.depth>1),this.pmremVersion=0}get width(){return this.source.getSize(da).x}get height(){return this.source.getSize(da).y}get depth(){return this.source.getSize(da).z}get image(){return this.source.data}set image(e=null){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.renderTarget=e.renderTarget,this.isRenderTargetTexture=e.isRenderTargetTexture,this.isArrayTexture=e.isArrayTexture,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}setValues(e){for(const t in e){const n=e[t];if(n===void 0){console.warn(`THREE.Texture.setValues(): parameter '${t}' has value of undefined.`);continue}const a=this[t];if(a===void 0){console.warn(`THREE.Texture.setValues(): property '${t}' does not exist.`);continue}a&&n&&a.isVector2&&n.isVector2||a&&n&&a.isVector3&&n.isVector3||a&&n&&a.isMatrix3&&n.isMatrix3?a.copy(n):this[t]=n}}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];const n={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(n.userData=this.userData),t||(e.textures[this.uuid]=n),n}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==qc)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case Ls:e.x=e.x-Math.floor(e.x);break;case Ri:e.x=e.x<0?0:1;break;case Ka:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case Ls:e.y=e.y-Math.floor(e.y);break;case Ri:e.y=e.y<0?0:1;break;case Ka:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}}sn.DEFAULT_IMAGE=null;sn.DEFAULT_MAPPING=qc;sn.DEFAULT_ANISOTROPY=1;class It{constructor(e=0,t=0,n=0,a=1){It.prototype.isVector4=!0,this.x=e,this.y=t,this.z=n,this.w=a}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,t,n,a){return this.x=e,this.y=t,this.z=n,this.w=a,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;case 3:this.w=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this.w=e.w+t.w,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this.w+=e.w*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this.w=e.w-t.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){const t=this.x,n=this.y,a=this.z,o=this.w,u=e.elements;return this.x=u[0]*t+u[4]*n+u[8]*a+u[12]*o,this.y=u[1]*t+u[5]*n+u[9]*a+u[13]*o,this.z=u[2]*t+u[6]*n+u[10]*a+u[14]*o,this.w=u[3]*t+u[7]*n+u[11]*a+u[15]*o,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);const t=Math.sqrt(1-e.w*e.w);return t<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/t,this.y=e.y/t,this.z=e.z/t),this}setAxisAngleFromRotationMatrix(e){let t,n,a,o;const p=e.elements,f=p[0],g=p[4],v=p[8],x=p[1],y=p[5],R=p[9],C=p[2],E=p[6],m=p[10];if(Math.abs(g-x)<.01&&Math.abs(v-C)<.01&&Math.abs(R-E)<.01){if(Math.abs(g+x)<.1&&Math.abs(v+C)<.1&&Math.abs(R+E)<.1&&Math.abs(f+y+m-3)<.1)return this.set(1,0,0,0),this;t=Math.PI;const U=(f+1)/2,L=(y+1)/2,B=(m+1)/2,D=(g+x)/4,H=(v+C)/4,q=(R+E)/4;return U>L&&U>B?U<.01?(n=0,a=.707106781,o=.707106781):(n=Math.sqrt(U),a=D/n,o=H/n):L>B?L<.01?(n=.707106781,a=0,o=.707106781):(a=Math.sqrt(L),n=D/a,o=q/a):B<.01?(n=.707106781,a=.707106781,o=0):(o=Math.sqrt(B),n=H/o,a=q/o),this.set(n,a,o,t),this}let O=Math.sqrt((E-R)*(E-R)+(v-C)*(v-C)+(x-g)*(x-g));return Math.abs(O)<.001&&(O=1),this.x=(E-R)/O,this.y=(v-C)/O,this.z=(x-g)/O,this.w=Math.acos((f+y+m-1)/2),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this.w=t[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,t){return this.x=ut(this.x,e.x,t.x),this.y=ut(this.y,e.y,t.y),this.z=ut(this.z,e.z,t.z),this.w=ut(this.w,e.w,t.w),this}clampScalar(e,t){return this.x=ut(this.x,e,t),this.y=ut(this.y,e,t),this.z=ut(this.z,e,t),this.w=ut(this.w,e,t),this}clampLength(e,t){const n=this.length();return this.divideScalar(n||1).multiplyScalar(ut(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this.w+=(e.w-this.w)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this.w=e.w+(t.w-e.w)*n,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this.w=e[t+3],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e[t+3]=this.w,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this.w=e.getW(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}}class q_ extends Fi{constructor(e=1,t=1,n={}){super(),n=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Ln,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1},n),this.isRenderTarget=!0,this.width=e,this.height=t,this.depth=n.depth,this.scissor=new It(0,0,e,t),this.scissorTest=!1,this.viewport=new It(0,0,e,t);const a={width:e,height:t,depth:n.depth},o=new sn(a);this.textures=[];const u=n.count;for(let h=0;h<u;h++)this.textures[h]=o.clone(),this.textures[h].isRenderTargetTexture=!0,this.textures[h].renderTarget=this;this._setTextureOptions(n),this.depthBuffer=n.depthBuffer,this.stencilBuffer=n.stencilBuffer,this.resolveDepthBuffer=n.resolveDepthBuffer,this.resolveStencilBuffer=n.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=n.depthTexture,this.samples=n.samples,this.multiview=n.multiview}_setTextureOptions(e={}){const t={minFilter:Ln,generateMipmaps:!1,flipY:!1,internalFormat:null};e.mapping!==void 0&&(t.mapping=e.mapping),e.wrapS!==void 0&&(t.wrapS=e.wrapS),e.wrapT!==void 0&&(t.wrapT=e.wrapT),e.wrapR!==void 0&&(t.wrapR=e.wrapR),e.magFilter!==void 0&&(t.magFilter=e.magFilter),e.minFilter!==void 0&&(t.minFilter=e.minFilter),e.format!==void 0&&(t.format=e.format),e.type!==void 0&&(t.type=e.type),e.anisotropy!==void 0&&(t.anisotropy=e.anisotropy),e.colorSpace!==void 0&&(t.colorSpace=e.colorSpace),e.flipY!==void 0&&(t.flipY=e.flipY),e.generateMipmaps!==void 0&&(t.generateMipmaps=e.generateMipmaps),e.internalFormat!==void 0&&(t.internalFormat=e.internalFormat);for(let n=0;n<this.textures.length;n++)this.textures[n].setValues(t)}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}set depthTexture(e){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),e!==null&&(e.renderTarget=this),this._depthTexture=e}get depthTexture(){return this._depthTexture}setSize(e,t,n=1){if(this.width!==e||this.height!==t||this.depth!==n){this.width=e,this.height=t,this.depth=n;for(let a=0,o=this.textures.length;a<o;a++)this.textures[a].image.width=e,this.textures[a].image.height=t,this.textures[a].image.depth=n,this.textures[a].isArrayTexture=this.textures[a].image.depth>1;this.dispose()}this.viewport.set(0,0,e,t),this.scissor.set(0,0,e,t)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let t=0,n=e.textures.length;t<n;t++){this.textures[t]=e.textures[t].clone(),this.textures[t].isRenderTargetTexture=!0,this.textures[t].renderTarget=this;const a=Object.assign({},e.textures[t].image);this.textures[t].source=new Oo(a)}return this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}}class Li extends q_{constructor(e=1,t=1,n={}){super(e,t,n),this.isWebGLRenderTarget=!0}}class au extends sn{constructor(e=null,t=1,n=1,a=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:t,height:n,depth:a},this.magFilter=wn,this.minFilter=wn,this.wrapR=Ri,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}}class Y_ extends sn{constructor(e=null,t=1,n=1,a=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:t,height:n,depth:a},this.magFilter=wn,this.minFilter=wn,this.wrapR=Ri,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}class Dr{constructor(e=new Y(1/0,1/0,1/0),t=new Y(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=t}set(e,t){return this.min.copy(e),this.max.copy(t),this}setFromArray(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t+=3)this.expandByPoint(En.fromArray(e,t));return this}setFromBufferAttribute(e){this.makeEmpty();for(let t=0,n=e.count;t<n;t++)this.expandByPoint(En.fromBufferAttribute(e,t));return this}setFromPoints(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t++)this.expandByPoint(e[t]);return this}setFromCenterAndSize(e,t){const n=En.copy(t).multiplyScalar(.5);return this.min.copy(e).sub(n),this.max.copy(e).add(n),this}setFromObject(e,t=!1){return this.makeEmpty(),this.expandByObject(e,t)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,t=!1){e.updateWorldMatrix(!1,!1);const n=e.geometry;if(n!==void 0){const o=n.getAttribute("position");if(t===!0&&o!==void 0&&e.isInstancedMesh!==!0)for(let u=0,h=o.count;u<h;u++)e.isMesh===!0?e.getVertexPosition(u,En):En.fromBufferAttribute(o,u),En.applyMatrix4(e.matrixWorld),this.expandByPoint(En);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),is.copy(e.boundingBox)):(n.boundingBox===null&&n.computeBoundingBox(),is.copy(n.boundingBox)),is.applyMatrix4(e.matrixWorld),this.union(is)}const a=e.children;for(let o=0,u=a.length;o<u;o++)this.expandByObject(a[o],t);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,t){return t.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,En),En.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let t,n;return e.normal.x>0?(t=e.normal.x*this.min.x,n=e.normal.x*this.max.x):(t=e.normal.x*this.max.x,n=e.normal.x*this.min.x),e.normal.y>0?(t+=e.normal.y*this.min.y,n+=e.normal.y*this.max.y):(t+=e.normal.y*this.max.y,n+=e.normal.y*this.min.y),e.normal.z>0?(t+=e.normal.z*this.min.z,n+=e.normal.z*this.max.z):(t+=e.normal.z*this.max.z,n+=e.normal.z*this.min.z),t<=-e.constant&&n>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(pr),rs.subVectors(this.max,pr),Oi.subVectors(e.a,pr),ki.subVectors(e.b,pr),Bi.subVectors(e.c,pr),Jn.subVectors(ki,Oi),Qn.subVectors(Bi,ki),xi.subVectors(Oi,Bi);let t=[0,-Jn.z,Jn.y,0,-Qn.z,Qn.y,0,-xi.z,xi.y,Jn.z,0,-Jn.x,Qn.z,0,-Qn.x,xi.z,0,-xi.x,-Jn.y,Jn.x,0,-Qn.y,Qn.x,0,-xi.y,xi.x,0];return!fa(t,Oi,ki,Bi,rs)||(t=[1,0,0,0,1,0,0,0,1],!fa(t,Oi,ki,Bi,rs))?!1:(ss.crossVectors(Jn,Qn),t=[ss.x,ss.y,ss.z],fa(t,Oi,ki,Bi,rs))}clampPoint(e,t){return t.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,En).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(En).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(Hn[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),Hn[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),Hn[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),Hn[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),Hn[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),Hn[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),Hn[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),Hn[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(Hn),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(e){return this.min.fromArray(e.min),this.max.fromArray(e.max),this}}const Hn=[new Y,new Y,new Y,new Y,new Y,new Y,new Y,new Y],En=new Y,is=new Dr,Oi=new Y,ki=new Y,Bi=new Y,Jn=new Y,Qn=new Y,xi=new Y,pr=new Y,rs=new Y,ss=new Y,Ei=new Y;function fa(r,e,t,n,a){for(let o=0,u=r.length-3;o<=u;o+=3){Ei.fromArray(r,o);const h=a.x*Math.abs(Ei.x)+a.y*Math.abs(Ei.y)+a.z*Math.abs(Ei.z),p=e.dot(Ei),f=t.dot(Ei),g=n.dot(Ei);if(Math.max(-Math.max(p,f,g),Math.min(p,f,g))>h)return!1}return!0}const K_=new Dr,mr=new Y,pa=new Y;class ko{constructor(e=new Y,t=-1){this.isSphere=!0,this.center=e,this.radius=t}set(e,t){return this.center.copy(e),this.radius=t,this}setFromPoints(e,t){const n=this.center;t!==void 0?n.copy(t):K_.setFromPoints(e).getCenter(n);let a=0;for(let o=0,u=e.length;o<u;o++)a=Math.max(a,n.distanceToSquared(e[o]));return this.radius=Math.sqrt(a),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){const t=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=t*t}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,t){const n=this.center.distanceToSquared(e);return t.copy(e),n>this.radius*this.radius&&(t.sub(this.center).normalize(),t.multiplyScalar(this.radius).add(this.center)),t}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;mr.subVectors(e,this.center);const t=mr.lengthSq();if(t>this.radius*this.radius){const n=Math.sqrt(t),a=(n-this.radius)*.5;this.center.addScaledVector(mr,a/n),this.radius+=a}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(pa.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(mr.copy(e.center).add(pa)),this.expandByPoint(mr.copy(e.center).sub(pa))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(e){return this.radius=e.radius,this.center.fromArray(e.center),this}}const Vn=new Y,ma=new Y,as=new Y,ei=new Y,_a=new Y,os=new Y,ga=new Y;class ou{constructor(e=new Y,t=new Y(0,0,-1)){this.origin=e,this.direction=t}set(e,t){return this.origin.copy(e),this.direction.copy(t),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,t){return t.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,Vn)),this}closestPointToPoint(e,t){t.subVectors(e,this.origin);const n=t.dot(this.direction);return n<0?t.copy(this.origin):t.copy(this.origin).addScaledVector(this.direction,n)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){const t=Vn.subVectors(e,this.origin).dot(this.direction);return t<0?this.origin.distanceToSquared(e):(Vn.copy(this.origin).addScaledVector(this.direction,t),Vn.distanceToSquared(e))}distanceSqToSegment(e,t,n,a){ma.copy(e).add(t).multiplyScalar(.5),as.copy(t).sub(e).normalize(),ei.copy(this.origin).sub(ma);const o=e.distanceTo(t)*.5,u=-this.direction.dot(as),h=ei.dot(this.direction),p=-ei.dot(as),f=ei.lengthSq(),g=Math.abs(1-u*u);let v,x,y,R;if(g>0)if(v=u*p-h,x=u*h-p,R=o*g,v>=0)if(x>=-R)if(x<=R){const C=1/g;v*=C,x*=C,y=v*(v+u*x+2*h)+x*(u*v+x+2*p)+f}else x=o,v=Math.max(0,-(u*x+h)),y=-v*v+x*(x+2*p)+f;else x=-o,v=Math.max(0,-(u*x+h)),y=-v*v+x*(x+2*p)+f;else x<=-R?(v=Math.max(0,-(-u*o+h)),x=v>0?-o:Math.min(Math.max(-o,-p),o),y=-v*v+x*(x+2*p)+f):x<=R?(v=0,x=Math.min(Math.max(-o,-p),o),y=x*(x+2*p)+f):(v=Math.max(0,-(u*o+h)),x=v>0?o:Math.min(Math.max(-o,-p),o),y=-v*v+x*(x+2*p)+f);else x=u>0?-o:o,v=Math.max(0,-(u*x+h)),y=-v*v+x*(x+2*p)+f;return n&&n.copy(this.origin).addScaledVector(this.direction,v),a&&a.copy(ma).addScaledVector(as,x),y}intersectSphere(e,t){Vn.subVectors(e.center,this.origin);const n=Vn.dot(this.direction),a=Vn.dot(Vn)-n*n,o=e.radius*e.radius;if(a>o)return null;const u=Math.sqrt(o-a),h=n-u,p=n+u;return p<0?null:h<0?this.at(p,t):this.at(h,t)}intersectsSphere(e){return e.radius<0?!1:this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){const t=e.normal.dot(this.direction);if(t===0)return e.distanceToPoint(this.origin)===0?0:null;const n=-(this.origin.dot(e.normal)+e.constant)/t;return n>=0?n:null}intersectPlane(e,t){const n=this.distanceToPlane(e);return n===null?null:this.at(n,t)}intersectsPlane(e){const t=e.distanceToPoint(this.origin);return t===0||e.normal.dot(this.direction)*t<0}intersectBox(e,t){let n,a,o,u,h,p;const f=1/this.direction.x,g=1/this.direction.y,v=1/this.direction.z,x=this.origin;return f>=0?(n=(e.min.x-x.x)*f,a=(e.max.x-x.x)*f):(n=(e.max.x-x.x)*f,a=(e.min.x-x.x)*f),g>=0?(o=(e.min.y-x.y)*g,u=(e.max.y-x.y)*g):(o=(e.max.y-x.y)*g,u=(e.min.y-x.y)*g),n>u||o>a||((o>n||isNaN(n))&&(n=o),(u<a||isNaN(a))&&(a=u),v>=0?(h=(e.min.z-x.z)*v,p=(e.max.z-x.z)*v):(h=(e.max.z-x.z)*v,p=(e.min.z-x.z)*v),n>p||h>a)||((h>n||n!==n)&&(n=h),(p<a||a!==a)&&(a=p),a<0)?null:this.at(n>=0?n:a,t)}intersectsBox(e){return this.intersectBox(e,Vn)!==null}intersectTriangle(e,t,n,a,o){_a.subVectors(t,e),os.subVectors(n,e),ga.crossVectors(_a,os);let u=this.direction.dot(ga),h;if(u>0){if(a)return null;h=1}else if(u<0)h=-1,u=-u;else return null;ei.subVectors(this.origin,e);const p=h*this.direction.dot(os.crossVectors(ei,os));if(p<0)return null;const f=h*this.direction.dot(_a.cross(ei));if(f<0||p+f>u)return null;const g=-h*ei.dot(ga);return g<0?null:this.at(g/u,o)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class Ut{constructor(e,t,n,a,o,u,h,p,f,g,v,x,y,R,C,E){Ut.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,t,n,a,o,u,h,p,f,g,v,x,y,R,C,E)}set(e,t,n,a,o,u,h,p,f,g,v,x,y,R,C,E){const m=this.elements;return m[0]=e,m[4]=t,m[8]=n,m[12]=a,m[1]=o,m[5]=u,m[9]=h,m[13]=p,m[2]=f,m[6]=g,m[10]=v,m[14]=x,m[3]=y,m[7]=R,m[11]=C,m[15]=E,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new Ut().fromArray(this.elements)}copy(e){const t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],t[9]=n[9],t[10]=n[10],t[11]=n[11],t[12]=n[12],t[13]=n[13],t[14]=n[14],t[15]=n[15],this}copyPosition(e){const t=this.elements,n=e.elements;return t[12]=n[12],t[13]=n[13],t[14]=n[14],this}setFromMatrix3(e){const t=e.elements;return this.set(t[0],t[3],t[6],0,t[1],t[4],t[7],0,t[2],t[5],t[8],0,0,0,0,1),this}extractBasis(e,t,n){return e.setFromMatrixColumn(this,0),t.setFromMatrixColumn(this,1),n.setFromMatrixColumn(this,2),this}makeBasis(e,t,n){return this.set(e.x,t.x,n.x,0,e.y,t.y,n.y,0,e.z,t.z,n.z,0,0,0,0,1),this}extractRotation(e){const t=this.elements,n=e.elements,a=1/zi.setFromMatrixColumn(e,0).length(),o=1/zi.setFromMatrixColumn(e,1).length(),u=1/zi.setFromMatrixColumn(e,2).length();return t[0]=n[0]*a,t[1]=n[1]*a,t[2]=n[2]*a,t[3]=0,t[4]=n[4]*o,t[5]=n[5]*o,t[6]=n[6]*o,t[7]=0,t[8]=n[8]*u,t[9]=n[9]*u,t[10]=n[10]*u,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromEuler(e){const t=this.elements,n=e.x,a=e.y,o=e.z,u=Math.cos(n),h=Math.sin(n),p=Math.cos(a),f=Math.sin(a),g=Math.cos(o),v=Math.sin(o);if(e.order==="XYZ"){const x=u*g,y=u*v,R=h*g,C=h*v;t[0]=p*g,t[4]=-p*v,t[8]=f,t[1]=y+R*f,t[5]=x-C*f,t[9]=-h*p,t[2]=C-x*f,t[6]=R+y*f,t[10]=u*p}else if(e.order==="YXZ"){const x=p*g,y=p*v,R=f*g,C=f*v;t[0]=x+C*h,t[4]=R*h-y,t[8]=u*f,t[1]=u*v,t[5]=u*g,t[9]=-h,t[2]=y*h-R,t[6]=C+x*h,t[10]=u*p}else if(e.order==="ZXY"){const x=p*g,y=p*v,R=f*g,C=f*v;t[0]=x-C*h,t[4]=-u*v,t[8]=R+y*h,t[1]=y+R*h,t[5]=u*g,t[9]=C-x*h,t[2]=-u*f,t[6]=h,t[10]=u*p}else if(e.order==="ZYX"){const x=u*g,y=u*v,R=h*g,C=h*v;t[0]=p*g,t[4]=R*f-y,t[8]=x*f+C,t[1]=p*v,t[5]=C*f+x,t[9]=y*f-R,t[2]=-f,t[6]=h*p,t[10]=u*p}else if(e.order==="YZX"){const x=u*p,y=u*f,R=h*p,C=h*f;t[0]=p*g,t[4]=C-x*v,t[8]=R*v+y,t[1]=v,t[5]=u*g,t[9]=-h*g,t[2]=-f*g,t[6]=y*v+R,t[10]=x-C*v}else if(e.order==="XZY"){const x=u*p,y=u*f,R=h*p,C=h*f;t[0]=p*g,t[4]=-v,t[8]=f*g,t[1]=x*v+C,t[5]=u*g,t[9]=y*v-R,t[2]=R*v-y,t[6]=h*g,t[10]=C*v+x}return t[3]=0,t[7]=0,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromQuaternion(e){return this.compose(Z_,e,J_)}lookAt(e,t,n){const a=this.elements;return un.subVectors(e,t),un.lengthSq()===0&&(un.z=1),un.normalize(),ti.crossVectors(n,un),ti.lengthSq()===0&&(Math.abs(n.z)===1?un.x+=1e-4:un.z+=1e-4,un.normalize(),ti.crossVectors(n,un)),ti.normalize(),ls.crossVectors(un,ti),a[0]=ti.x,a[4]=ls.x,a[8]=un.x,a[1]=ti.y,a[5]=ls.y,a[9]=un.y,a[2]=ti.z,a[6]=ls.z,a[10]=un.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const n=e.elements,a=t.elements,o=this.elements,u=n[0],h=n[4],p=n[8],f=n[12],g=n[1],v=n[5],x=n[9],y=n[13],R=n[2],C=n[6],E=n[10],m=n[14],O=n[3],U=n[7],L=n[11],B=n[15],D=a[0],H=a[4],q=a[8],P=a[12],T=a[1],z=a[5],K=a[9],te=a[13],Q=a[2],ue=a[6],se=a[10],ve=a[14],ne=a[3],we=a[7],Pe=a[11],Be=a[15];return o[0]=u*D+h*T+p*Q+f*ne,o[4]=u*H+h*z+p*ue+f*we,o[8]=u*q+h*K+p*se+f*Pe,o[12]=u*P+h*te+p*ve+f*Be,o[1]=g*D+v*T+x*Q+y*ne,o[5]=g*H+v*z+x*ue+y*we,o[9]=g*q+v*K+x*se+y*Pe,o[13]=g*P+v*te+x*ve+y*Be,o[2]=R*D+C*T+E*Q+m*ne,o[6]=R*H+C*z+E*ue+m*we,o[10]=R*q+C*K+E*se+m*Pe,o[14]=R*P+C*te+E*ve+m*Be,o[3]=O*D+U*T+L*Q+B*ne,o[7]=O*H+U*z+L*ue+B*we,o[11]=O*q+U*K+L*se+B*Pe,o[15]=O*P+U*te+L*ve+B*Be,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[4]*=e,t[8]*=e,t[12]*=e,t[1]*=e,t[5]*=e,t[9]*=e,t[13]*=e,t[2]*=e,t[6]*=e,t[10]*=e,t[14]*=e,t[3]*=e,t[7]*=e,t[11]*=e,t[15]*=e,this}determinant(){const e=this.elements,t=e[0],n=e[4],a=e[8],o=e[12],u=e[1],h=e[5],p=e[9],f=e[13],g=e[2],v=e[6],x=e[10],y=e[14],R=e[3],C=e[7],E=e[11],m=e[15];return R*(+o*p*v-a*f*v-o*h*x+n*f*x+a*h*y-n*p*y)+C*(+t*p*y-t*f*x+o*u*x-a*u*y+a*f*g-o*p*g)+E*(+t*f*v-t*h*y-o*u*v+n*u*y+o*h*g-n*f*g)+m*(-a*h*g-t*p*v+t*h*x+a*u*v-n*u*x+n*p*g)}transpose(){const e=this.elements;let t;return t=e[1],e[1]=e[4],e[4]=t,t=e[2],e[2]=e[8],e[8]=t,t=e[6],e[6]=e[9],e[9]=t,t=e[3],e[3]=e[12],e[12]=t,t=e[7],e[7]=e[13],e[13]=t,t=e[11],e[11]=e[14],e[14]=t,this}setPosition(e,t,n){const a=this.elements;return e.isVector3?(a[12]=e.x,a[13]=e.y,a[14]=e.z):(a[12]=e,a[13]=t,a[14]=n),this}invert(){const e=this.elements,t=e[0],n=e[1],a=e[2],o=e[3],u=e[4],h=e[5],p=e[6],f=e[7],g=e[8],v=e[9],x=e[10],y=e[11],R=e[12],C=e[13],E=e[14],m=e[15],O=v*E*f-C*x*f+C*p*y-h*E*y-v*p*m+h*x*m,U=R*x*f-g*E*f-R*p*y+u*E*y+g*p*m-u*x*m,L=g*C*f-R*v*f+R*h*y-u*C*y-g*h*m+u*v*m,B=R*v*p-g*C*p-R*h*x+u*C*x+g*h*E-u*v*E,D=t*O+n*U+a*L+o*B;if(D===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const H=1/D;return e[0]=O*H,e[1]=(C*x*o-v*E*o-C*a*y+n*E*y+v*a*m-n*x*m)*H,e[2]=(h*E*o-C*p*o+C*a*f-n*E*f-h*a*m+n*p*m)*H,e[3]=(v*p*o-h*x*o-v*a*f+n*x*f+h*a*y-n*p*y)*H,e[4]=U*H,e[5]=(g*E*o-R*x*o+R*a*y-t*E*y-g*a*m+t*x*m)*H,e[6]=(R*p*o-u*E*o-R*a*f+t*E*f+u*a*m-t*p*m)*H,e[7]=(u*x*o-g*p*o+g*a*f-t*x*f-u*a*y+t*p*y)*H,e[8]=L*H,e[9]=(R*v*o-g*C*o-R*n*y+t*C*y+g*n*m-t*v*m)*H,e[10]=(u*C*o-R*h*o+R*n*f-t*C*f-u*n*m+t*h*m)*H,e[11]=(g*h*o-u*v*o-g*n*f+t*v*f+u*n*y-t*h*y)*H,e[12]=B*H,e[13]=(g*C*a-R*v*a+R*n*x-t*C*x-g*n*E+t*v*E)*H,e[14]=(R*h*a-u*C*a-R*n*p+t*C*p+u*n*E-t*h*E)*H,e[15]=(u*v*a-g*h*a+g*n*p-t*v*p-u*n*x+t*h*x)*H,this}scale(e){const t=this.elements,n=e.x,a=e.y,o=e.z;return t[0]*=n,t[4]*=a,t[8]*=o,t[1]*=n,t[5]*=a,t[9]*=o,t[2]*=n,t[6]*=a,t[10]*=o,t[3]*=n,t[7]*=a,t[11]*=o,this}getMaxScaleOnAxis(){const e=this.elements,t=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],n=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],a=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(t,n,a))}makeTranslation(e,t,n){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,t,0,0,1,n,0,0,0,1),this}makeRotationX(e){const t=Math.cos(e),n=Math.sin(e);return this.set(1,0,0,0,0,t,-n,0,0,n,t,0,0,0,0,1),this}makeRotationY(e){const t=Math.cos(e),n=Math.sin(e);return this.set(t,0,n,0,0,1,0,0,-n,0,t,0,0,0,0,1),this}makeRotationZ(e){const t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,0,n,t,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,t){const n=Math.cos(t),a=Math.sin(t),o=1-n,u=e.x,h=e.y,p=e.z,f=o*u,g=o*h;return this.set(f*u+n,f*h-a*p,f*p+a*h,0,f*h+a*p,g*h+n,g*p-a*u,0,f*p-a*h,g*p+a*u,o*p*p+n,0,0,0,0,1),this}makeScale(e,t,n){return this.set(e,0,0,0,0,t,0,0,0,0,n,0,0,0,0,1),this}makeShear(e,t,n,a,o,u){return this.set(1,n,o,0,e,1,u,0,t,a,1,0,0,0,0,1),this}compose(e,t,n){const a=this.elements,o=t._x,u=t._y,h=t._z,p=t._w,f=o+o,g=u+u,v=h+h,x=o*f,y=o*g,R=o*v,C=u*g,E=u*v,m=h*v,O=p*f,U=p*g,L=p*v,B=n.x,D=n.y,H=n.z;return a[0]=(1-(C+m))*B,a[1]=(y+L)*B,a[2]=(R-U)*B,a[3]=0,a[4]=(y-L)*D,a[5]=(1-(x+m))*D,a[6]=(E+O)*D,a[7]=0,a[8]=(R+U)*H,a[9]=(E-O)*H,a[10]=(1-(x+C))*H,a[11]=0,a[12]=e.x,a[13]=e.y,a[14]=e.z,a[15]=1,this}decompose(e,t,n){const a=this.elements;let o=zi.set(a[0],a[1],a[2]).length();const u=zi.set(a[4],a[5],a[6]).length(),h=zi.set(a[8],a[9],a[10]).length();this.determinant()<0&&(o=-o),e.x=a[12],e.y=a[13],e.z=a[14],Sn.copy(this);const f=1/o,g=1/u,v=1/h;return Sn.elements[0]*=f,Sn.elements[1]*=f,Sn.elements[2]*=f,Sn.elements[4]*=g,Sn.elements[5]*=g,Sn.elements[6]*=g,Sn.elements[8]*=v,Sn.elements[9]*=v,Sn.elements[10]*=v,t.setFromRotationMatrix(Sn),n.x=o,n.y=u,n.z=h,this}makePerspective(e,t,n,a,o,u,h=Fn,p=!1){const f=this.elements,g=2*o/(t-e),v=2*o/(n-a),x=(t+e)/(t-e),y=(n+a)/(n-a);let R,C;if(p)R=o/(u-o),C=u*o/(u-o);else if(h===Fn)R=-(u+o)/(u-o),C=-2*u*o/(u-o);else if(h===Is)R=-u/(u-o),C=-u*o/(u-o);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+h);return f[0]=g,f[4]=0,f[8]=x,f[12]=0,f[1]=0,f[5]=v,f[9]=y,f[13]=0,f[2]=0,f[6]=0,f[10]=R,f[14]=C,f[3]=0,f[7]=0,f[11]=-1,f[15]=0,this}makeOrthographic(e,t,n,a,o,u,h=Fn,p=!1){const f=this.elements,g=2/(t-e),v=2/(n-a),x=-(t+e)/(t-e),y=-(n+a)/(n-a);let R,C;if(p)R=1/(u-o),C=u/(u-o);else if(h===Fn)R=-2/(u-o),C=-(u+o)/(u-o);else if(h===Is)R=-1/(u-o),C=-o/(u-o);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+h);return f[0]=g,f[4]=0,f[8]=0,f[12]=x,f[1]=0,f[5]=v,f[9]=0,f[13]=y,f[2]=0,f[6]=0,f[10]=R,f[14]=C,f[3]=0,f[7]=0,f[11]=0,f[15]=1,this}equals(e){const t=this.elements,n=e.elements;for(let a=0;a<16;a++)if(t[a]!==n[a])return!1;return!0}fromArray(e,t=0){for(let n=0;n<16;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){const n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e[t+9]=n[9],e[t+10]=n[10],e[t+11]=n[11],e[t+12]=n[12],e[t+13]=n[13],e[t+14]=n[14],e[t+15]=n[15],e}}const zi=new Y,Sn=new Ut,Z_=new Y(0,0,0),J_=new Y(1,1,1),ti=new Y,ls=new Y,un=new Y,Yl=new Ut,Kl=new Di;class Nn{constructor(e=0,t=0,n=0,a=Nn.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=t,this._z=n,this._order=a}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,t,n,a=this._order){return this._x=e,this._y=t,this._z=n,this._order=a,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,t=this._order,n=!0){const a=e.elements,o=a[0],u=a[4],h=a[8],p=a[1],f=a[5],g=a[9],v=a[2],x=a[6],y=a[10];switch(t){case"XYZ":this._y=Math.asin(ut(h,-1,1)),Math.abs(h)<.9999999?(this._x=Math.atan2(-g,y),this._z=Math.atan2(-u,o)):(this._x=Math.atan2(x,f),this._z=0);break;case"YXZ":this._x=Math.asin(-ut(g,-1,1)),Math.abs(g)<.9999999?(this._y=Math.atan2(h,y),this._z=Math.atan2(p,f)):(this._y=Math.atan2(-v,o),this._z=0);break;case"ZXY":this._x=Math.asin(ut(x,-1,1)),Math.abs(x)<.9999999?(this._y=Math.atan2(-v,y),this._z=Math.atan2(-u,f)):(this._y=0,this._z=Math.atan2(p,o));break;case"ZYX":this._y=Math.asin(-ut(v,-1,1)),Math.abs(v)<.9999999?(this._x=Math.atan2(x,y),this._z=Math.atan2(p,o)):(this._x=0,this._z=Math.atan2(-u,f));break;case"YZX":this._z=Math.asin(ut(p,-1,1)),Math.abs(p)<.9999999?(this._x=Math.atan2(-g,f),this._y=Math.atan2(-v,o)):(this._x=0,this._y=Math.atan2(h,y));break;case"XZY":this._z=Math.asin(-ut(u,-1,1)),Math.abs(u)<.9999999?(this._x=Math.atan2(x,f),this._y=Math.atan2(h,o)):(this._x=Math.atan2(-g,y),this._y=0);break;default:console.warn("THREE.Euler: .setFromRotationMatrix() encountered an unknown order: "+t)}return this._order=t,n===!0&&this._onChangeCallback(),this}setFromQuaternion(e,t,n){return Yl.makeRotationFromQuaternion(e),this.setFromRotationMatrix(Yl,t,n)}setFromVector3(e,t=this._order){return this.set(e.x,e.y,e.z,t)}reorder(e){return Kl.setFromEuler(this),this.setFromQuaternion(Kl,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}Nn.DEFAULT_ORDER="XYZ";class lu{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}}let Q_=0;const Zl=new Y,Hi=new Di,Gn=new Ut,cs=new Y,_r=new Y,eg=new Y,tg=new Di,Jl=new Y(1,0,0),Ql=new Y(0,1,0),ec=new Y(0,0,1),tc={type:"added"},ng={type:"removed"},Vi={type:"childadded",child:null},va={type:"childremoved",child:null};class Yt extends Fi{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:Q_++}),this.uuid=Pr(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=Yt.DEFAULT_UP.clone();const e=new Y,t=new Nn,n=new Di,a=new Y(1,1,1);function o(){n.setFromEuler(t,!1)}function u(){t.setFromQuaternion(n,void 0,!1)}t._onChange(o),n._onChange(u),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:t},quaternion:{configurable:!0,enumerable:!0,value:n},scale:{configurable:!0,enumerable:!0,value:a},modelViewMatrix:{value:new Ut},normalMatrix:{value:new it}}),this.matrix=new Ut,this.matrixWorld=new Ut,this.matrixAutoUpdate=Yt.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=Yt.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new lu,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.userData={}}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,t){this.quaternion.setFromAxisAngle(e,t)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,t){return Hi.setFromAxisAngle(e,t),this.quaternion.multiply(Hi),this}rotateOnWorldAxis(e,t){return Hi.setFromAxisAngle(e,t),this.quaternion.premultiply(Hi),this}rotateX(e){return this.rotateOnAxis(Jl,e)}rotateY(e){return this.rotateOnAxis(Ql,e)}rotateZ(e){return this.rotateOnAxis(ec,e)}translateOnAxis(e,t){return Zl.copy(e).applyQuaternion(this.quaternion),this.position.add(Zl.multiplyScalar(t)),this}translateX(e){return this.translateOnAxis(Jl,e)}translateY(e){return this.translateOnAxis(Ql,e)}translateZ(e){return this.translateOnAxis(ec,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(Gn.copy(this.matrixWorld).invert())}lookAt(e,t,n){e.isVector3?cs.copy(e):cs.set(e,t,n);const a=this.parent;this.updateWorldMatrix(!0,!1),_r.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?Gn.lookAt(_r,cs,this.up):Gn.lookAt(cs,_r,this.up),this.quaternion.setFromRotationMatrix(Gn),a&&(Gn.extractRotation(a.matrixWorld),Hi.setFromRotationMatrix(Gn),this.quaternion.premultiply(Hi.invert()))}add(e){if(arguments.length>1){for(let t=0;t<arguments.length;t++)this.add(arguments[t]);return this}return e===this?(console.error("THREE.Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(tc),Vi.child=e,this.dispatchEvent(Vi),Vi.child=null):console.error("THREE.Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.remove(arguments[n]);return this}const t=this.children.indexOf(e);return t!==-1&&(e.parent=null,this.children.splice(t,1),e.dispatchEvent(ng),va.child=e,this.dispatchEvent(va),va.child=null),this}removeFromParent(){const e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),Gn.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),Gn.multiply(e.parent.matrixWorld)),e.applyMatrix4(Gn),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(tc),Vi.child=e,this.dispatchEvent(Vi),Vi.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,t){if(this[e]===t)return this;for(let n=0,a=this.children.length;n<a;n++){const u=this.children[n].getObjectByProperty(e,t);if(u!==void 0)return u}}getObjectsByProperty(e,t,n=[]){this[e]===t&&n.push(this);const a=this.children;for(let o=0,u=a.length;o<u;o++)a[o].getObjectsByProperty(e,t,n);return n}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(_r,e,eg),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(_r,tg,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);const t=this.matrixWorld.elements;return e.set(t[8],t[9],t[10]).normalize()}raycast(){}traverse(e){e(this);const t=this.children;for(let n=0,a=t.length;n<a;n++)t[n].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);const t=this.children;for(let n=0,a=t.length;n<a;n++)t[n].traverseVisible(e)}traverseAncestors(e){const t=this.parent;t!==null&&(e(t),t.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale),this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);const t=this.children;for(let n=0,a=t.length;n<a;n++)t[n].updateMatrixWorld(e)}updateWorldMatrix(e,t){const n=this.parent;if(e===!0&&n!==null&&n.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),t===!0){const a=this.children;for(let o=0,u=a.length;o<u;o++)a[o].updateWorldMatrix(!1,!0)}}toJSON(e){const t=e===void 0||typeof e=="string",n={};t&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},n.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});const a={};a.uuid=this.uuid,a.type=this.type,this.name!==""&&(a.name=this.name),this.castShadow===!0&&(a.castShadow=!0),this.receiveShadow===!0&&(a.receiveShadow=!0),this.visible===!1&&(a.visible=!1),this.frustumCulled===!1&&(a.frustumCulled=!1),this.renderOrder!==0&&(a.renderOrder=this.renderOrder),Object.keys(this.userData).length>0&&(a.userData=this.userData),a.layers=this.layers.mask,a.matrix=this.matrix.toArray(),a.up=this.up.toArray(),this.matrixAutoUpdate===!1&&(a.matrixAutoUpdate=!1),this.isInstancedMesh&&(a.type="InstancedMesh",a.count=this.count,a.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(a.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(a.type="BatchedMesh",a.perObjectFrustumCulled=this.perObjectFrustumCulled,a.sortObjects=this.sortObjects,a.drawRanges=this._drawRanges,a.reservedRanges=this._reservedRanges,a.geometryInfo=this._geometryInfo.map(h=>({...h,boundingBox:h.boundingBox?h.boundingBox.toJSON():void 0,boundingSphere:h.boundingSphere?h.boundingSphere.toJSON():void 0})),a.instanceInfo=this._instanceInfo.map(h=>({...h})),a.availableInstanceIds=this._availableInstanceIds.slice(),a.availableGeometryIds=this._availableGeometryIds.slice(),a.nextIndexStart=this._nextIndexStart,a.nextVertexStart=this._nextVertexStart,a.geometryCount=this._geometryCount,a.maxInstanceCount=this._maxInstanceCount,a.maxVertexCount=this._maxVertexCount,a.maxIndexCount=this._maxIndexCount,a.geometryInitialized=this._geometryInitialized,a.matricesTexture=this._matricesTexture.toJSON(e),a.indirectTexture=this._indirectTexture.toJSON(e),this._colorsTexture!==null&&(a.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(a.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(a.boundingBox=this.boundingBox.toJSON()));function o(h,p){return h[p.uuid]===void 0&&(h[p.uuid]=p.toJSON(e)),p.uuid}if(this.isScene)this.background&&(this.background.isColor?a.background=this.background.toJSON():this.background.isTexture&&(a.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(a.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){a.geometry=o(e.geometries,this.geometry);const h=this.geometry.parameters;if(h!==void 0&&h.shapes!==void 0){const p=h.shapes;if(Array.isArray(p))for(let f=0,g=p.length;f<g;f++){const v=p[f];o(e.shapes,v)}else o(e.shapes,p)}}if(this.isSkinnedMesh&&(a.bindMode=this.bindMode,a.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(o(e.skeletons,this.skeleton),a.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const h=[];for(let p=0,f=this.material.length;p<f;p++)h.push(o(e.materials,this.material[p]));a.material=h}else a.material=o(e.materials,this.material);if(this.children.length>0){a.children=[];for(let h=0;h<this.children.length;h++)a.children.push(this.children[h].toJSON(e).object)}if(this.animations.length>0){a.animations=[];for(let h=0;h<this.animations.length;h++){const p=this.animations[h];a.animations.push(o(e.animations,p))}}if(t){const h=u(e.geometries),p=u(e.materials),f=u(e.textures),g=u(e.images),v=u(e.shapes),x=u(e.skeletons),y=u(e.animations),R=u(e.nodes);h.length>0&&(n.geometries=h),p.length>0&&(n.materials=p),f.length>0&&(n.textures=f),g.length>0&&(n.images=g),v.length>0&&(n.shapes=v),x.length>0&&(n.skeletons=x),y.length>0&&(n.animations=y),R.length>0&&(n.nodes=R)}return n.object=a,n;function u(h){const p=[];for(const f in h){const g=h[f];delete g.metadata,p.push(g)}return p}}clone(e){return new this.constructor().copy(this,e)}copy(e,t=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),t===!0)for(let n=0;n<e.children.length;n++){const a=e.children[n];this.add(a.clone())}return this}}Yt.DEFAULT_UP=new Y(0,1,0);Yt.DEFAULT_MATRIX_AUTO_UPDATE=!0;Yt.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;const yn=new Y,Wn=new Y,xa=new Y,Xn=new Y,Gi=new Y,Wi=new Y,nc=new Y,Ea=new Y,Sa=new Y,ya=new Y,Ma=new It,Ta=new It,wa=new It;class Mn{constructor(e=new Y,t=new Y,n=new Y){this.a=e,this.b=t,this.c=n}static getNormal(e,t,n,a){a.subVectors(n,t),yn.subVectors(e,t),a.cross(yn);const o=a.lengthSq();return o>0?a.multiplyScalar(1/Math.sqrt(o)):a.set(0,0,0)}static getBarycoord(e,t,n,a,o){yn.subVectors(a,t),Wn.subVectors(n,t),xa.subVectors(e,t);const u=yn.dot(yn),h=yn.dot(Wn),p=yn.dot(xa),f=Wn.dot(Wn),g=Wn.dot(xa),v=u*f-h*h;if(v===0)return o.set(0,0,0),null;const x=1/v,y=(f*p-h*g)*x,R=(u*g-h*p)*x;return o.set(1-y-R,R,y)}static containsPoint(e,t,n,a){return this.getBarycoord(e,t,n,a,Xn)===null?!1:Xn.x>=0&&Xn.y>=0&&Xn.x+Xn.y<=1}static getInterpolation(e,t,n,a,o,u,h,p){return this.getBarycoord(e,t,n,a,Xn)===null?(p.x=0,p.y=0,"z"in p&&(p.z=0),"w"in p&&(p.w=0),null):(p.setScalar(0),p.addScaledVector(o,Xn.x),p.addScaledVector(u,Xn.y),p.addScaledVector(h,Xn.z),p)}static getInterpolatedAttribute(e,t,n,a,o,u){return Ma.setScalar(0),Ta.setScalar(0),wa.setScalar(0),Ma.fromBufferAttribute(e,t),Ta.fromBufferAttribute(e,n),wa.fromBufferAttribute(e,a),u.setScalar(0),u.addScaledVector(Ma,o.x),u.addScaledVector(Ta,o.y),u.addScaledVector(wa,o.z),u}static isFrontFacing(e,t,n,a){return yn.subVectors(n,t),Wn.subVectors(e,t),yn.cross(Wn).dot(a)<0}set(e,t,n){return this.a.copy(e),this.b.copy(t),this.c.copy(n),this}setFromPointsAndIndices(e,t,n,a){return this.a.copy(e[t]),this.b.copy(e[n]),this.c.copy(e[a]),this}setFromAttributeAndIndices(e,t,n,a){return this.a.fromBufferAttribute(e,t),this.b.fromBufferAttribute(e,n),this.c.fromBufferAttribute(e,a),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return yn.subVectors(this.c,this.b),Wn.subVectors(this.a,this.b),yn.cross(Wn).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return Mn.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,t){return Mn.getBarycoord(e,this.a,this.b,this.c,t)}getInterpolation(e,t,n,a,o){return Mn.getInterpolation(e,this.a,this.b,this.c,t,n,a,o)}containsPoint(e){return Mn.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return Mn.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,t){const n=this.a,a=this.b,o=this.c;let u,h;Gi.subVectors(a,n),Wi.subVectors(o,n),Ea.subVectors(e,n);const p=Gi.dot(Ea),f=Wi.dot(Ea);if(p<=0&&f<=0)return t.copy(n);Sa.subVectors(e,a);const g=Gi.dot(Sa),v=Wi.dot(Sa);if(g>=0&&v<=g)return t.copy(a);const x=p*v-g*f;if(x<=0&&p>=0&&g<=0)return u=p/(p-g),t.copy(n).addScaledVector(Gi,u);ya.subVectors(e,o);const y=Gi.dot(ya),R=Wi.dot(ya);if(R>=0&&y<=R)return t.copy(o);const C=y*f-p*R;if(C<=0&&f>=0&&R<=0)return h=f/(f-R),t.copy(n).addScaledVector(Wi,h);const E=g*R-y*v;if(E<=0&&v-g>=0&&y-R>=0)return nc.subVectors(o,a),h=(v-g)/(v-g+(y-R)),t.copy(a).addScaledVector(nc,h);const m=1/(E+C+x);return u=C*m,h=x*m,t.copy(n).addScaledVector(Gi,u).addScaledVector(Wi,h)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}}const cu={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},ni={h:0,s:0,l:0},us={h:0,s:0,l:0};function ba(r,e,t){return t<0&&(t+=1),t>1&&(t-=1),t<1/6?r+(e-r)*6*t:t<1/2?e:t<2/3?r+(e-r)*6*(2/3-t):r}class ft{constructor(e,t,n){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,t,n)}set(e,t,n){if(t===void 0&&n===void 0){const a=e;a&&a.isColor?this.copy(a):typeof a=="number"?this.setHex(a):typeof a=="string"&&this.setStyle(a)}else this.setRGB(e,t,n);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,t=dn){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,gt.colorSpaceToWorking(this,t),this}setRGB(e,t,n,a=gt.workingColorSpace){return this.r=e,this.g=t,this.b=n,gt.colorSpaceToWorking(this,a),this}setHSL(e,t,n,a=gt.workingColorSpace){if(e=z_(e,1),t=ut(t,0,1),n=ut(n,0,1),t===0)this.r=this.g=this.b=n;else{const o=n<=.5?n*(1+t):n+t-n*t,u=2*n-o;this.r=ba(u,o,e+1/3),this.g=ba(u,o,e),this.b=ba(u,o,e-1/3)}return gt.colorSpaceToWorking(this,a),this}setStyle(e,t=dn){function n(o){o!==void 0&&parseFloat(o)<1&&console.warn("THREE.Color: Alpha component of "+e+" will be ignored.")}let a;if(a=/^(\w+)\(([^\)]*)\)/.exec(e)){let o;const u=a[1],h=a[2];switch(u){case"rgb":case"rgba":if(o=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(h))return n(o[4]),this.setRGB(Math.min(255,parseInt(o[1],10))/255,Math.min(255,parseInt(o[2],10))/255,Math.min(255,parseInt(o[3],10))/255,t);if(o=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(h))return n(o[4]),this.setRGB(Math.min(100,parseInt(o[1],10))/100,Math.min(100,parseInt(o[2],10))/100,Math.min(100,parseInt(o[3],10))/100,t);break;case"hsl":case"hsla":if(o=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(h))return n(o[4]),this.setHSL(parseFloat(o[1])/360,parseFloat(o[2])/100,parseFloat(o[3])/100,t);break;default:console.warn("THREE.Color: Unknown color model "+e)}}else if(a=/^\#([A-Fa-f\d]+)$/.exec(e)){const o=a[1],u=o.length;if(u===3)return this.setRGB(parseInt(o.charAt(0),16)/15,parseInt(o.charAt(1),16)/15,parseInt(o.charAt(2),16)/15,t);if(u===6)return this.setHex(parseInt(o,16),t);console.warn("THREE.Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,t);return this}setColorName(e,t=dn){const n=cu[e.toLowerCase()];return n!==void 0?this.setHex(n,t):console.warn("THREE.Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=Yn(e.r),this.g=Yn(e.g),this.b=Yn(e.b),this}copyLinearToSRGB(e){return this.r=er(e.r),this.g=er(e.g),this.b=er(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=dn){return gt.workingToColorSpace(Qt.copy(this),e),Math.round(ut(Qt.r*255,0,255))*65536+Math.round(ut(Qt.g*255,0,255))*256+Math.round(ut(Qt.b*255,0,255))}getHexString(e=dn){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,t=gt.workingColorSpace){gt.workingToColorSpace(Qt.copy(this),t);const n=Qt.r,a=Qt.g,o=Qt.b,u=Math.max(n,a,o),h=Math.min(n,a,o);let p,f;const g=(h+u)/2;if(h===u)p=0,f=0;else{const v=u-h;switch(f=g<=.5?v/(u+h):v/(2-u-h),u){case n:p=(a-o)/v+(a<o?6:0);break;case a:p=(o-n)/v+2;break;case o:p=(n-a)/v+4;break}p/=6}return e.h=p,e.s=f,e.l=g,e}getRGB(e,t=gt.workingColorSpace){return gt.workingToColorSpace(Qt.copy(this),t),e.r=Qt.r,e.g=Qt.g,e.b=Qt.b,e}getStyle(e=dn){gt.workingToColorSpace(Qt.copy(this),e);const t=Qt.r,n=Qt.g,a=Qt.b;return e!==dn?`color(${e} ${t.toFixed(3)} ${n.toFixed(3)} ${a.toFixed(3)})`:`rgb(${Math.round(t*255)},${Math.round(n*255)},${Math.round(a*255)})`}offsetHSL(e,t,n){return this.getHSL(ni),this.setHSL(ni.h+e,ni.s+t,ni.l+n)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,t){return this.r=e.r+t.r,this.g=e.g+t.g,this.b=e.b+t.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,t){return this.r+=(e.r-this.r)*t,this.g+=(e.g-this.g)*t,this.b+=(e.b-this.b)*t,this}lerpColors(e,t,n){return this.r=e.r+(t.r-e.r)*n,this.g=e.g+(t.g-e.g)*n,this.b=e.b+(t.b-e.b)*n,this}lerpHSL(e,t){this.getHSL(ni),e.getHSL(us);const n=la(ni.h,us.h,t),a=la(ni.s,us.s,t),o=la(ni.l,us.l,t);return this.setHSL(n,a,o),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){const t=this.r,n=this.g,a=this.b,o=e.elements;return this.r=o[0]*t+o[3]*n+o[6]*a,this.g=o[1]*t+o[4]*n+o[7]*a,this.b=o[2]*t+o[5]*n+o[8]*a,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,t=0){return this.r=e[t],this.g=e[t+1],this.b=e[t+2],this}toArray(e=[],t=0){return e[t]=this.r,e[t+1]=this.g,e[t+2]=this.b,e}fromBufferAttribute(e,t){return this.r=e.getX(t),this.g=e.getY(t),this.b=e.getZ(t),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const Qt=new ft;ft.NAMES=cu;let ig=0;class Lr extends Fi{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:ig++}),this.uuid=Pr(),this.name="",this.type="Material",this.blending=Qi,this.side=ci,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=Ba,this.blendDst=za,this.blendEquation=bi,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new ft(0,0,0),this.blendAlpha=0,this.depthFunc=tr,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=Vl,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Ui,this.stencilZFail=Ui,this.stencilZPass=Ui,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(const t in e){const n=e[t];if(n===void 0){console.warn(`THREE.Material: parameter '${t}' has value of undefined.`);continue}const a=this[t];if(a===void 0){console.warn(`THREE.Material: '${t}' is not a property of THREE.${this.type}.`);continue}a&&a.isColor?a.set(n):a&&a.isVector3&&n&&n.isVector3?a.copy(n):this[t]=n}}toJSON(e){const t=e===void 0||typeof e=="string";t&&(e={textures:{},images:{}});const n={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};n.uuid=this.uuid,n.type=this.type,this.name!==""&&(n.name=this.name),this.color&&this.color.isColor&&(n.color=this.color.getHex()),this.roughness!==void 0&&(n.roughness=this.roughness),this.metalness!==void 0&&(n.metalness=this.metalness),this.sheen!==void 0&&(n.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(n.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(n.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(n.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(n.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(n.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(n.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(n.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(n.shininess=this.shininess),this.clearcoat!==void 0&&(n.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(n.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(n.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(n.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(n.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,n.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(n.sheenColorMap=this.sheenColorMap.toJSON(e).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(n.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(e).uuid),this.dispersion!==void 0&&(n.dispersion=this.dispersion),this.iridescence!==void 0&&(n.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(n.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(n.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(n.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(n.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(n.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(n.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(n.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(n.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(n.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(n.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(n.lightMap=this.lightMap.toJSON(e).uuid,n.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(n.aoMap=this.aoMap.toJSON(e).uuid,n.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(n.bumpMap=this.bumpMap.toJSON(e).uuid,n.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(n.normalMap=this.normalMap.toJSON(e).uuid,n.normalMapType=this.normalMapType,n.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(n.displacementMap=this.displacementMap.toJSON(e).uuid,n.displacementScale=this.displacementScale,n.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(n.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(n.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(n.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(n.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(n.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(n.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(n.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(n.combine=this.combine)),this.envMapRotation!==void 0&&(n.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(n.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(n.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(n.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(n.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(n.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(n.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(n.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(n.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(n.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(n.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(n.size=this.size),this.shadowSide!==null&&(n.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(n.sizeAttenuation=this.sizeAttenuation),this.blending!==Qi&&(n.blending=this.blending),this.side!==ci&&(n.side=this.side),this.vertexColors===!0&&(n.vertexColors=!0),this.opacity<1&&(n.opacity=this.opacity),this.transparent===!0&&(n.transparent=!0),this.blendSrc!==Ba&&(n.blendSrc=this.blendSrc),this.blendDst!==za&&(n.blendDst=this.blendDst),this.blendEquation!==bi&&(n.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(n.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(n.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(n.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(n.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(n.blendAlpha=this.blendAlpha),this.depthFunc!==tr&&(n.depthFunc=this.depthFunc),this.depthTest===!1&&(n.depthTest=this.depthTest),this.depthWrite===!1&&(n.depthWrite=this.depthWrite),this.colorWrite===!1&&(n.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(n.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==Vl&&(n.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(n.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(n.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==Ui&&(n.stencilFail=this.stencilFail),this.stencilZFail!==Ui&&(n.stencilZFail=this.stencilZFail),this.stencilZPass!==Ui&&(n.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(n.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(n.rotation=this.rotation),this.polygonOffset===!0&&(n.polygonOffset=!0),this.polygonOffsetFactor!==0&&(n.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(n.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(n.linewidth=this.linewidth),this.dashSize!==void 0&&(n.dashSize=this.dashSize),this.gapSize!==void 0&&(n.gapSize=this.gapSize),this.scale!==void 0&&(n.scale=this.scale),this.dithering===!0&&(n.dithering=!0),this.alphaTest>0&&(n.alphaTest=this.alphaTest),this.alphaHash===!0&&(n.alphaHash=!0),this.alphaToCoverage===!0&&(n.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(n.premultipliedAlpha=!0),this.forceSinglePass===!0&&(n.forceSinglePass=!0),this.wireframe===!0&&(n.wireframe=!0),this.wireframeLinewidth>1&&(n.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(n.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(n.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(n.flatShading=!0),this.visible===!1&&(n.visible=!1),this.toneMapped===!1&&(n.toneMapped=!1),this.fog===!1&&(n.fog=!1),Object.keys(this.userData).length>0&&(n.userData=this.userData);function a(o){const u=[];for(const h in o){const p=o[h];delete p.metadata,u.push(p)}return u}if(t){const o=a(e.textures),u=a(e.images);o.length>0&&(n.textures=o),u.length>0&&(n.images=u)}return n}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;const t=e.clippingPlanes;let n=null;if(t!==null){const a=t.length;n=new Array(a);for(let o=0;o!==a;++o)n[o]=t[o].clone()}return this.clippingPlanes=n,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}}class Ns extends Lr{constructor(e){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new ft(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new Nn,this.combine=jc,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}}const Ot=new Y,hs=new nt;let rg=0;class bn{constructor(e,t,n=!1){if(Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:rg++}),this.name="",this.array=e,this.itemSize=t,this.count=e!==void 0?e.length/t:0,this.normalized=n,this.usage=Gl,this.updateRanges=[],this.gpuType=qn,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,t,n){e*=this.itemSize,n*=t.itemSize;for(let a=0,o=this.itemSize;a<o;a++)this.array[e+a]=t.array[n+a];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let t=0,n=this.count;t<n;t++)hs.fromBufferAttribute(this,t),hs.applyMatrix3(e),this.setXY(t,hs.x,hs.y);else if(this.itemSize===3)for(let t=0,n=this.count;t<n;t++)Ot.fromBufferAttribute(this,t),Ot.applyMatrix3(e),this.setXYZ(t,Ot.x,Ot.y,Ot.z);return this}applyMatrix4(e){for(let t=0,n=this.count;t<n;t++)Ot.fromBufferAttribute(this,t),Ot.applyMatrix4(e),this.setXYZ(t,Ot.x,Ot.y,Ot.z);return this}applyNormalMatrix(e){for(let t=0,n=this.count;t<n;t++)Ot.fromBufferAttribute(this,t),Ot.applyNormalMatrix(e),this.setXYZ(t,Ot.x,Ot.y,Ot.z);return this}transformDirection(e){for(let t=0,n=this.count;t<n;t++)Ot.fromBufferAttribute(this,t),Ot.transformDirection(e),this.setXYZ(t,Ot.x,Ot.y,Ot.z);return this}set(e,t=0){return this.array.set(e,t),this}getComponent(e,t){let n=this.array[e*this.itemSize+t];return this.normalized&&(n=fr(n,this.array)),n}setComponent(e,t,n){return this.normalized&&(n=on(n,this.array)),this.array[e*this.itemSize+t]=n,this}getX(e){let t=this.array[e*this.itemSize];return this.normalized&&(t=fr(t,this.array)),t}setX(e,t){return this.normalized&&(t=on(t,this.array)),this.array[e*this.itemSize]=t,this}getY(e){let t=this.array[e*this.itemSize+1];return this.normalized&&(t=fr(t,this.array)),t}setY(e,t){return this.normalized&&(t=on(t,this.array)),this.array[e*this.itemSize+1]=t,this}getZ(e){let t=this.array[e*this.itemSize+2];return this.normalized&&(t=fr(t,this.array)),t}setZ(e,t){return this.normalized&&(t=on(t,this.array)),this.array[e*this.itemSize+2]=t,this}getW(e){let t=this.array[e*this.itemSize+3];return this.normalized&&(t=fr(t,this.array)),t}setW(e,t){return this.normalized&&(t=on(t,this.array)),this.array[e*this.itemSize+3]=t,this}setXY(e,t,n){return e*=this.itemSize,this.normalized&&(t=on(t,this.array),n=on(n,this.array)),this.array[e+0]=t,this.array[e+1]=n,this}setXYZ(e,t,n,a){return e*=this.itemSize,this.normalized&&(t=on(t,this.array),n=on(n,this.array),a=on(a,this.array)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=a,this}setXYZW(e,t,n,a,o){return e*=this.itemSize,this.normalized&&(t=on(t,this.array),n=on(n,this.array),a=on(a,this.array),o=on(o,this.array)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=a,this.array[e+3]=o,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==Gl&&(e.usage=this.usage),e}}class uu extends bn{constructor(e,t,n){super(new Uint16Array(e),t,n)}}class hu extends bn{constructor(e,t,n){super(new Uint32Array(e),t,n)}}class li extends bn{constructor(e,t,n){super(new Float32Array(e),t,n)}}let sg=0;const pn=new Ut,Aa=new Yt,Xi=new Y,hn=new Dr,gr=new Dr,$t=new Y;class hi extends Fi{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:sg++}),this.uuid=Pr(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(su(e)?hu:uu)(e,1):this.index=e,this}setIndirect(e){return this.indirect=e,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,t){return this.attributes[e]=t,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,t,n=0){this.groups.push({start:e,count:t,materialIndex:n})}clearGroups(){this.groups=[]}setDrawRange(e,t){this.drawRange.start=e,this.drawRange.count=t}applyMatrix4(e){const t=this.attributes.position;t!==void 0&&(t.applyMatrix4(e),t.needsUpdate=!0);const n=this.attributes.normal;if(n!==void 0){const o=new it().getNormalMatrix(e);n.applyNormalMatrix(o),n.needsUpdate=!0}const a=this.attributes.tangent;return a!==void 0&&(a.transformDirection(e),a.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(e){return pn.makeRotationFromQuaternion(e),this.applyMatrix4(pn),this}rotateX(e){return pn.makeRotationX(e),this.applyMatrix4(pn),this}rotateY(e){return pn.makeRotationY(e),this.applyMatrix4(pn),this}rotateZ(e){return pn.makeRotationZ(e),this.applyMatrix4(pn),this}translate(e,t,n){return pn.makeTranslation(e,t,n),this.applyMatrix4(pn),this}scale(e,t,n){return pn.makeScale(e,t,n),this.applyMatrix4(pn),this}lookAt(e){return Aa.lookAt(e),Aa.updateMatrix(),this.applyMatrix4(Aa.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(Xi).negate(),this.translate(Xi.x,Xi.y,Xi.z),this}setFromPoints(e){const t=this.getAttribute("position");if(t===void 0){const n=[];for(let a=0,o=e.length;a<o;a++){const u=e[a];n.push(u.x,u.y,u.z||0)}this.setAttribute("position",new li(n,3))}else{const n=Math.min(e.length,t.count);for(let a=0;a<n;a++){const o=e[a];t.setXYZ(a,o.x,o.y,o.z||0)}e.length>t.count&&console.warn("THREE.BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),t.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new Dr);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new Y(-1/0,-1/0,-1/0),new Y(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),t)for(let n=0,a=t.length;n<a;n++){const o=t[n];hn.setFromBufferAttribute(o),this.morphTargetsRelative?($t.addVectors(this.boundingBox.min,hn.min),this.boundingBox.expandByPoint($t),$t.addVectors(this.boundingBox.max,hn.max),this.boundingBox.expandByPoint($t)):(this.boundingBox.expandByPoint(hn.min),this.boundingBox.expandByPoint(hn.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&console.error('THREE.BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new ko);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new Y,1/0);return}if(e){const n=this.boundingSphere.center;if(hn.setFromBufferAttribute(e),t)for(let o=0,u=t.length;o<u;o++){const h=t[o];gr.setFromBufferAttribute(h),this.morphTargetsRelative?($t.addVectors(hn.min,gr.min),hn.expandByPoint($t),$t.addVectors(hn.max,gr.max),hn.expandByPoint($t)):(hn.expandByPoint(gr.min),hn.expandByPoint(gr.max))}hn.getCenter(n);let a=0;for(let o=0,u=e.count;o<u;o++)$t.fromBufferAttribute(e,o),a=Math.max(a,n.distanceToSquared($t));if(t)for(let o=0,u=t.length;o<u;o++){const h=t[o],p=this.morphTargetsRelative;for(let f=0,g=h.count;f<g;f++)$t.fromBufferAttribute(h,f),p&&(Xi.fromBufferAttribute(e,f),$t.add(Xi)),a=Math.max(a,n.distanceToSquared($t))}this.boundingSphere.radius=Math.sqrt(a),isNaN(this.boundingSphere.radius)&&console.error('THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const e=this.index,t=this.attributes;if(e===null||t.position===void 0||t.normal===void 0||t.uv===void 0){console.error("THREE.BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const n=t.position,a=t.normal,o=t.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new bn(new Float32Array(4*n.count),4));const u=this.getAttribute("tangent"),h=[],p=[];for(let q=0;q<n.count;q++)h[q]=new Y,p[q]=new Y;const f=new Y,g=new Y,v=new Y,x=new nt,y=new nt,R=new nt,C=new Y,E=new Y;function m(q,P,T){f.fromBufferAttribute(n,q),g.fromBufferAttribute(n,P),v.fromBufferAttribute(n,T),x.fromBufferAttribute(o,q),y.fromBufferAttribute(o,P),R.fromBufferAttribute(o,T),g.sub(f),v.sub(f),y.sub(x),R.sub(x);const z=1/(y.x*R.y-R.x*y.y);isFinite(z)&&(C.copy(g).multiplyScalar(R.y).addScaledVector(v,-y.y).multiplyScalar(z),E.copy(v).multiplyScalar(y.x).addScaledVector(g,-R.x).multiplyScalar(z),h[q].add(C),h[P].add(C),h[T].add(C),p[q].add(E),p[P].add(E),p[T].add(E))}let O=this.groups;O.length===0&&(O=[{start:0,count:e.count}]);for(let q=0,P=O.length;q<P;++q){const T=O[q],z=T.start,K=T.count;for(let te=z,Q=z+K;te<Q;te+=3)m(e.getX(te+0),e.getX(te+1),e.getX(te+2))}const U=new Y,L=new Y,B=new Y,D=new Y;function H(q){B.fromBufferAttribute(a,q),D.copy(B);const P=h[q];U.copy(P),U.sub(B.multiplyScalar(B.dot(P))).normalize(),L.crossVectors(D,P);const z=L.dot(p[q])<0?-1:1;u.setXYZW(q,U.x,U.y,U.z,z)}for(let q=0,P=O.length;q<P;++q){const T=O[q],z=T.start,K=T.count;for(let te=z,Q=z+K;te<Q;te+=3)H(e.getX(te+0)),H(e.getX(te+1)),H(e.getX(te+2))}}computeVertexNormals(){const e=this.index,t=this.getAttribute("position");if(t!==void 0){let n=this.getAttribute("normal");if(n===void 0)n=new bn(new Float32Array(t.count*3),3),this.setAttribute("normal",n);else for(let x=0,y=n.count;x<y;x++)n.setXYZ(x,0,0,0);const a=new Y,o=new Y,u=new Y,h=new Y,p=new Y,f=new Y,g=new Y,v=new Y;if(e)for(let x=0,y=e.count;x<y;x+=3){const R=e.getX(x+0),C=e.getX(x+1),E=e.getX(x+2);a.fromBufferAttribute(t,R),o.fromBufferAttribute(t,C),u.fromBufferAttribute(t,E),g.subVectors(u,o),v.subVectors(a,o),g.cross(v),h.fromBufferAttribute(n,R),p.fromBufferAttribute(n,C),f.fromBufferAttribute(n,E),h.add(g),p.add(g),f.add(g),n.setXYZ(R,h.x,h.y,h.z),n.setXYZ(C,p.x,p.y,p.z),n.setXYZ(E,f.x,f.y,f.z)}else for(let x=0,y=t.count;x<y;x+=3)a.fromBufferAttribute(t,x+0),o.fromBufferAttribute(t,x+1),u.fromBufferAttribute(t,x+2),g.subVectors(u,o),v.subVectors(a,o),g.cross(v),n.setXYZ(x+0,g.x,g.y,g.z),n.setXYZ(x+1,g.x,g.y,g.z),n.setXYZ(x+2,g.x,g.y,g.z);this.normalizeNormals(),n.needsUpdate=!0}}normalizeNormals(){const e=this.attributes.normal;for(let t=0,n=e.count;t<n;t++)$t.fromBufferAttribute(e,t),$t.normalize(),e.setXYZ(t,$t.x,$t.y,$t.z)}toNonIndexed(){function e(h,p){const f=h.array,g=h.itemSize,v=h.normalized,x=new f.constructor(p.length*g);let y=0,R=0;for(let C=0,E=p.length;C<E;C++){h.isInterleavedBufferAttribute?y=p[C]*h.data.stride+h.offset:y=p[C]*g;for(let m=0;m<g;m++)x[R++]=f[y++]}return new bn(x,g,v)}if(this.index===null)return console.warn("THREE.BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const t=new hi,n=this.index.array,a=this.attributes;for(const h in a){const p=a[h],f=e(p,n);t.setAttribute(h,f)}const o=this.morphAttributes;for(const h in o){const p=[],f=o[h];for(let g=0,v=f.length;g<v;g++){const x=f[g],y=e(x,n);p.push(y)}t.morphAttributes[h]=p}t.morphTargetsRelative=this.morphTargetsRelative;const u=this.groups;for(let h=0,p=u.length;h<p;h++){const f=u[h];t.addGroup(f.start,f.count,f.materialIndex)}return t}toJSON(){const e={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0){const p=this.parameters;for(const f in p)p[f]!==void 0&&(e[f]=p[f]);return e}e.data={attributes:{}};const t=this.index;t!==null&&(e.data.index={type:t.array.constructor.name,array:Array.prototype.slice.call(t.array)});const n=this.attributes;for(const p in n){const f=n[p];e.data.attributes[p]=f.toJSON(e.data)}const a={};let o=!1;for(const p in this.morphAttributes){const f=this.morphAttributes[p],g=[];for(let v=0,x=f.length;v<x;v++){const y=f[v];g.push(y.toJSON(e.data))}g.length>0&&(a[p]=g,o=!0)}o&&(e.data.morphAttributes=a,e.data.morphTargetsRelative=this.morphTargetsRelative);const u=this.groups;u.length>0&&(e.data.groups=JSON.parse(JSON.stringify(u)));const h=this.boundingSphere;return h!==null&&(e.data.boundingSphere=h.toJSON()),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const t={};this.name=e.name;const n=e.index;n!==null&&this.setIndex(n.clone());const a=e.attributes;for(const f in a){const g=a[f];this.setAttribute(f,g.clone(t))}const o=e.morphAttributes;for(const f in o){const g=[],v=o[f];for(let x=0,y=v.length;x<y;x++)g.push(v[x].clone(t));this.morphAttributes[f]=g}this.morphTargetsRelative=e.morphTargetsRelative;const u=e.groups;for(let f=0,g=u.length;f<g;f++){const v=u[f];this.addGroup(v.start,v.count,v.materialIndex)}const h=e.boundingBox;h!==null&&(this.boundingBox=h.clone());const p=e.boundingSphere;return p!==null&&(this.boundingSphere=p.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}}const ic=new Ut,Si=new ou,ds=new ko,rc=new Y,fs=new Y,ps=new Y,ms=new Y,Ra=new Y,_s=new Y,sc=new Y,gs=new Y;class _n extends Yt{constructor(e=new hi,t=new Ns){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=t,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){const t=this.geometry.morphAttributes,n=Object.keys(t);if(n.length>0){const a=t[n[0]];if(a!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let o=0,u=a.length;o<u;o++){const h=a[o].name||String(o);this.morphTargetInfluences.push(0),this.morphTargetDictionary[h]=o}}}}getVertexPosition(e,t){const n=this.geometry,a=n.attributes.position,o=n.morphAttributes.position,u=n.morphTargetsRelative;t.fromBufferAttribute(a,e);const h=this.morphTargetInfluences;if(o&&h){_s.set(0,0,0);for(let p=0,f=o.length;p<f;p++){const g=h[p],v=o[p];g!==0&&(Ra.fromBufferAttribute(v,e),u?_s.addScaledVector(Ra,g):_s.addScaledVector(Ra.sub(t),g))}t.add(_s)}return t}raycast(e,t){const n=this.geometry,a=this.material,o=this.matrixWorld;a!==void 0&&(n.boundingSphere===null&&n.computeBoundingSphere(),ds.copy(n.boundingSphere),ds.applyMatrix4(o),Si.copy(e.ray).recast(e.near),!(ds.containsPoint(Si.origin)===!1&&(Si.intersectSphere(ds,rc)===null||Si.origin.distanceToSquared(rc)>(e.far-e.near)**2))&&(ic.copy(o).invert(),Si.copy(e.ray).applyMatrix4(ic),!(n.boundingBox!==null&&Si.intersectsBox(n.boundingBox)===!1)&&this._computeIntersections(e,t,Si)))}_computeIntersections(e,t,n){let a;const o=this.geometry,u=this.material,h=o.index,p=o.attributes.position,f=o.attributes.uv,g=o.attributes.uv1,v=o.attributes.normal,x=o.groups,y=o.drawRange;if(h!==null)if(Array.isArray(u))for(let R=0,C=x.length;R<C;R++){const E=x[R],m=u[E.materialIndex],O=Math.max(E.start,y.start),U=Math.min(h.count,Math.min(E.start+E.count,y.start+y.count));for(let L=O,B=U;L<B;L+=3){const D=h.getX(L),H=h.getX(L+1),q=h.getX(L+2);a=vs(this,m,e,n,f,g,v,D,H,q),a&&(a.faceIndex=Math.floor(L/3),a.face.materialIndex=E.materialIndex,t.push(a))}}else{const R=Math.max(0,y.start),C=Math.min(h.count,y.start+y.count);for(let E=R,m=C;E<m;E+=3){const O=h.getX(E),U=h.getX(E+1),L=h.getX(E+2);a=vs(this,u,e,n,f,g,v,O,U,L),a&&(a.faceIndex=Math.floor(E/3),t.push(a))}}else if(p!==void 0)if(Array.isArray(u))for(let R=0,C=x.length;R<C;R++){const E=x[R],m=u[E.materialIndex],O=Math.max(E.start,y.start),U=Math.min(p.count,Math.min(E.start+E.count,y.start+y.count));for(let L=O,B=U;L<B;L+=3){const D=L,H=L+1,q=L+2;a=vs(this,m,e,n,f,g,v,D,H,q),a&&(a.faceIndex=Math.floor(L/3),a.face.materialIndex=E.materialIndex,t.push(a))}}else{const R=Math.max(0,y.start),C=Math.min(p.count,y.start+y.count);for(let E=R,m=C;E<m;E+=3){const O=E,U=E+1,L=E+2;a=vs(this,u,e,n,f,g,v,O,U,L),a&&(a.faceIndex=Math.floor(E/3),t.push(a))}}}}function ag(r,e,t,n,a,o,u,h){let p;if(e.side===cn?p=n.intersectTriangle(u,o,a,!0,h):p=n.intersectTriangle(a,o,u,e.side===ci,h),p===null)return null;gs.copy(h),gs.applyMatrix4(r.matrixWorld);const f=t.ray.origin.distanceTo(gs);return f<t.near||f>t.far?null:{distance:f,point:gs.clone(),object:r}}function vs(r,e,t,n,a,o,u,h,p,f){r.getVertexPosition(h,fs),r.getVertexPosition(p,ps),r.getVertexPosition(f,ms);const g=ag(r,e,t,n,fs,ps,ms,sc);if(g){const v=new Y;Mn.getBarycoord(sc,fs,ps,ms,v),a&&(g.uv=Mn.getInterpolatedAttribute(a,h,p,f,v,new nt)),o&&(g.uv1=Mn.getInterpolatedAttribute(o,h,p,f,v,new nt)),u&&(g.normal=Mn.getInterpolatedAttribute(u,h,p,f,v,new Y),g.normal.dot(n.direction)>0&&g.normal.multiplyScalar(-1));const x={a:h,b:p,c:f,normal:new Y,materialIndex:0};Mn.getNormal(fs,ps,ms,x.normal),g.face=x,g.barycoord=v}return g}class Fr extends hi{constructor(e=1,t=1,n=1,a=1,o=1,u=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:t,depth:n,widthSegments:a,heightSegments:o,depthSegments:u};const h=this;a=Math.floor(a),o=Math.floor(o),u=Math.floor(u);const p=[],f=[],g=[],v=[];let x=0,y=0;R("z","y","x",-1,-1,n,t,e,u,o,0),R("z","y","x",1,-1,n,t,-e,u,o,1),R("x","z","y",1,1,e,n,t,a,u,2),R("x","z","y",1,-1,e,n,-t,a,u,3),R("x","y","z",1,-1,e,t,n,a,o,4),R("x","y","z",-1,-1,e,t,-n,a,o,5),this.setIndex(p),this.setAttribute("position",new li(f,3)),this.setAttribute("normal",new li(g,3)),this.setAttribute("uv",new li(v,2));function R(C,E,m,O,U,L,B,D,H,q,P){const T=L/H,z=B/q,K=L/2,te=B/2,Q=D/2,ue=H+1,se=q+1;let ve=0,ne=0;const we=new Y;for(let Pe=0;Pe<se;Pe++){const Be=Pe*z-te;for(let Ze=0;Ze<ue;Ze++){const _t=Ze*T-K;we[C]=_t*O,we[E]=Be*U,we[m]=Q,f.push(we.x,we.y,we.z),we[C]=0,we[E]=0,we[m]=D>0?1:-1,g.push(we.x,we.y,we.z),v.push(Ze/H),v.push(1-Pe/q),ve+=1}}for(let Pe=0;Pe<q;Pe++)for(let Be=0;Be<H;Be++){const Ze=x+Be+ue*Pe,_t=x+Be+ue*(Pe+1),tt=x+(Be+1)+ue*(Pe+1),Qe=x+(Be+1)+ue*Pe;p.push(Ze,_t,Qe),p.push(_t,tt,Qe),ne+=6}h.addGroup(y,ne,P),y+=ne,x+=ve}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Fr(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}}function sr(r){const e={};for(const t in r){e[t]={};for(const n in r[t]){const a=r[t][n];a&&(a.isColor||a.isMatrix3||a.isMatrix4||a.isVector2||a.isVector3||a.isVector4||a.isTexture||a.isQuaternion)?a.isRenderTargetTexture?(console.warn("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[t][n]=null):e[t][n]=a.clone():Array.isArray(a)?e[t][n]=a.slice():e[t][n]=a}}return e}function rn(r){const e={};for(let t=0;t<r.length;t++){const n=sr(r[t]);for(const a in n)e[a]=n[a]}return e}function og(r){const e=[];for(let t=0;t<r.length;t++)e.push(r[t].clone());return e}function du(r){const e=r.getRenderTarget();return e===null?r.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:gt.workingColorSpace}const lg={clone:sr,merge:rn};var cg=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,ug=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class ui extends Lr{constructor(e){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=cg,this.fragmentShader=ug,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=sr(e.uniforms),this.uniformsGroups=og(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this}toJSON(e){const t=super.toJSON(e);t.glslVersion=this.glslVersion,t.uniforms={};for(const a in this.uniforms){const u=this.uniforms[a].value;u&&u.isTexture?t.uniforms[a]={type:"t",value:u.toJSON(e).uuid}:u&&u.isColor?t.uniforms[a]={type:"c",value:u.getHex()}:u&&u.isVector2?t.uniforms[a]={type:"v2",value:u.toArray()}:u&&u.isVector3?t.uniforms[a]={type:"v3",value:u.toArray()}:u&&u.isVector4?t.uniforms[a]={type:"v4",value:u.toArray()}:u&&u.isMatrix3?t.uniforms[a]={type:"m3",value:u.toArray()}:u&&u.isMatrix4?t.uniforms[a]={type:"m4",value:u.toArray()}:t.uniforms[a]={value:u}}Object.keys(this.defines).length>0&&(t.defines=this.defines),t.vertexShader=this.vertexShader,t.fragmentShader=this.fragmentShader,t.lights=this.lights,t.clipping=this.clipping;const n={};for(const a in this.extensions)this.extensions[a]===!0&&(n[a]=!0);return Object.keys(n).length>0&&(t.extensions=n),t}}class fu extends Yt{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new Ut,this.projectionMatrix=new Ut,this.projectionMatrixInverse=new Ut,this.coordinateSystem=Fn,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(e,t){return super.copy(e,t),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorldInverse.copy(this.matrixWorld).invert()}updateWorldMatrix(e,t){super.updateWorldMatrix(e,t),this.matrixWorldInverse.copy(this.matrixWorld).invert()}clone(){return new this.constructor().copy(this)}}const ii=new Y,ac=new nt,oc=new nt;class mn extends fu{constructor(e=50,t=1,n=.1,a=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=n,this.far=a,this.focus=10,this.aspect=t,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){const t=.5*this.getFilmHeight()/e;this.fov=bo*2*Math.atan(t),this.updateProjectionMatrix()}getFocalLength(){const e=Math.tan(Cs*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return bo*2*Math.atan(Math.tan(Cs*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,t,n){ii.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),t.set(ii.x,ii.y).multiplyScalar(-e/ii.z),ii.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(ii.x,ii.y).multiplyScalar(-e/ii.z)}getViewSize(e,t){return this.getViewBounds(e,ac,oc),t.subVectors(oc,ac)}setViewOffset(e,t,n,a,o,u){this.aspect=e/t,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=a,this.view.width=o,this.view.height=u,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=this.near;let t=e*Math.tan(Cs*.5*this.fov)/this.zoom,n=2*t,a=this.aspect*n,o=-.5*a;const u=this.view;if(this.view!==null&&this.view.enabled){const p=u.fullWidth,f=u.fullHeight;o+=u.offsetX*a/p,t-=u.offsetY*n/f,a*=u.width/p,n*=u.height/f}const h=this.filmOffset;h!==0&&(o+=e*h/this.getFilmWidth()),this.projectionMatrix.makePerspective(o,o+a,t,t-n,e,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.fov=this.fov,t.object.zoom=this.zoom,t.object.near=this.near,t.object.far=this.far,t.object.focus=this.focus,t.object.aspect=this.aspect,this.view!==null&&(t.object.view=Object.assign({},this.view)),t.object.filmGauge=this.filmGauge,t.object.filmOffset=this.filmOffset,t}}const $i=-90,ji=1;class hg extends Yt{constructor(e,t,n){super(),this.type="CubeCamera",this.renderTarget=n,this.coordinateSystem=null,this.activeMipmapLevel=0;const a=new mn($i,ji,e,t);a.layers=this.layers,this.add(a);const o=new mn($i,ji,e,t);o.layers=this.layers,this.add(o);const u=new mn($i,ji,e,t);u.layers=this.layers,this.add(u);const h=new mn($i,ji,e,t);h.layers=this.layers,this.add(h);const p=new mn($i,ji,e,t);p.layers=this.layers,this.add(p);const f=new mn($i,ji,e,t);f.layers=this.layers,this.add(f)}updateCoordinateSystem(){const e=this.coordinateSystem,t=this.children.concat(),[n,a,o,u,h,p]=t;for(const f of t)this.remove(f);if(e===Fn)n.up.set(0,1,0),n.lookAt(1,0,0),a.up.set(0,1,0),a.lookAt(-1,0,0),o.up.set(0,0,-1),o.lookAt(0,1,0),u.up.set(0,0,1),u.lookAt(0,-1,0),h.up.set(0,1,0),h.lookAt(0,0,1),p.up.set(0,1,0),p.lookAt(0,0,-1);else if(e===Is)n.up.set(0,-1,0),n.lookAt(-1,0,0),a.up.set(0,-1,0),a.lookAt(1,0,0),o.up.set(0,0,1),o.lookAt(0,1,0),u.up.set(0,0,-1),u.lookAt(0,-1,0),h.up.set(0,-1,0),h.lookAt(0,0,1),p.up.set(0,-1,0),p.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(const f of t)this.add(f),f.updateMatrixWorld()}update(e,t){this.parent===null&&this.updateMatrixWorld();const{renderTarget:n,activeMipmapLevel:a}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());const[o,u,h,p,f,g]=this.children,v=e.getRenderTarget(),x=e.getActiveCubeFace(),y=e.getActiveMipmapLevel(),R=e.xr.enabled;e.xr.enabled=!1;const C=n.texture.generateMipmaps;n.texture.generateMipmaps=!1,e.setRenderTarget(n,0,a),e.render(t,o),e.setRenderTarget(n,1,a),e.render(t,u),e.setRenderTarget(n,2,a),e.render(t,h),e.setRenderTarget(n,3,a),e.render(t,p),e.setRenderTarget(n,4,a),e.render(t,f),n.texture.generateMipmaps=C,e.setRenderTarget(n,5,a),e.render(t,g),e.setRenderTarget(v,x,y),e.xr.enabled=R,n.texture.needsPMREMUpdate=!0}}class pu extends sn{constructor(e=[],t=nr,n,a,o,u,h,p,f,g){super(e,t,n,a,o,u,h,p,f,g),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}}class dg extends Li{constructor(e=1,t={}){super(e,e,t),this.isWebGLCubeRenderTarget=!0;const n={width:e,height:e,depth:1},a=[n,n,n,n,n,n];this.texture=new pu(a),this._setTextureOptions(t),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(e,t){this.texture.type=t.type,this.texture.colorSpace=t.colorSpace,this.texture.generateMipmaps=t.generateMipmaps,this.texture.minFilter=t.minFilter,this.texture.magFilter=t.magFilter;const n={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},a=new Fr(5,5,5),o=new ui({name:"CubemapFromEquirect",uniforms:sr(n.uniforms),vertexShader:n.vertexShader,fragmentShader:n.fragmentShader,side:cn,blending:ai});o.uniforms.tEquirect.value=t;const u=new _n(a,o),h=t.minFilter;return t.minFilter===Ci&&(t.minFilter=Ln),new hg(1,10,this).update(e,u),t.minFilter=h,u.geometry.dispose(),u.material.dispose(),this}clear(e,t=!0,n=!0,a=!0){const o=e.getRenderTarget();for(let u=0;u<6;u++)e.setRenderTarget(this,u),e.clear(t,n,a);e.setRenderTarget(o)}}class xs extends Yt{constructor(){super(),this.isGroup=!0,this.type="Group"}}const fg={type:"move"};class Ca{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new xs,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new xs,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new Y,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new Y),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new xs,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new Y,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new Y),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){const t=this._hand;if(t)for(const n of e.hand.values())this._getHandJoint(t,n)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,t,n){let a=null,o=null,u=null;const h=this._targetRay,p=this._grip,f=this._hand;if(e&&t.session.visibilityState!=="visible-blurred"){if(f&&e.hand){u=!0;for(const C of e.hand.values()){const E=t.getJointPose(C,n),m=this._getHandJoint(f,C);E!==null&&(m.matrix.fromArray(E.transform.matrix),m.matrix.decompose(m.position,m.rotation,m.scale),m.matrixWorldNeedsUpdate=!0,m.jointRadius=E.radius),m.visible=E!==null}const g=f.joints["index-finger-tip"],v=f.joints["thumb-tip"],x=g.position.distanceTo(v.position),y=.02,R=.005;f.inputState.pinching&&x>y+R?(f.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!f.inputState.pinching&&x<=y-R&&(f.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else p!==null&&e.gripSpace&&(o=t.getPose(e.gripSpace,n),o!==null&&(p.matrix.fromArray(o.transform.matrix),p.matrix.decompose(p.position,p.rotation,p.scale),p.matrixWorldNeedsUpdate=!0,o.linearVelocity?(p.hasLinearVelocity=!0,p.linearVelocity.copy(o.linearVelocity)):p.hasLinearVelocity=!1,o.angularVelocity?(p.hasAngularVelocity=!0,p.angularVelocity.copy(o.angularVelocity)):p.hasAngularVelocity=!1));h!==null&&(a=t.getPose(e.targetRaySpace,n),a===null&&o!==null&&(a=o),a!==null&&(h.matrix.fromArray(a.transform.matrix),h.matrix.decompose(h.position,h.rotation,h.scale),h.matrixWorldNeedsUpdate=!0,a.linearVelocity?(h.hasLinearVelocity=!0,h.linearVelocity.copy(a.linearVelocity)):h.hasLinearVelocity=!1,a.angularVelocity?(h.hasAngularVelocity=!0,h.angularVelocity.copy(a.angularVelocity)):h.hasAngularVelocity=!1,this.dispatchEvent(fg)))}return h!==null&&(h.visible=a!==null),p!==null&&(p.visible=o!==null),f!==null&&(f.visible=u!==null),this}_getHandJoint(e,t){if(e.joints[t.jointName]===void 0){const n=new xs;n.matrixAutoUpdate=!1,n.visible=!1,e.joints[t.jointName]=n,e.add(n)}return e.joints[t.jointName]}}class Bo{constructor(e,t=25e-5){this.isFogExp2=!0,this.name="",this.color=new ft(e),this.density=t}clone(){return new Bo(this.color,this.density)}toJSON(){return{type:"FogExp2",name:this.name,color:this.color.getHex(),density:this.density}}}class pg extends Yt{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new Nn,this.environmentIntensity=1,this.environmentRotation=new Nn,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,t){return super.copy(e,t),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){const t=super.toJSON(e);return this.fog!==null&&(t.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(t.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(t.object.backgroundIntensity=this.backgroundIntensity),t.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(t.object.environmentIntensity=this.environmentIntensity),t.object.environmentRotation=this.environmentRotation.toArray(),t}}const Pa=new Y,mg=new Y,_g=new it;class ri{constructor(e=new Y(1,0,0),t=0){this.isPlane=!0,this.normal=e,this.constant=t}set(e,t){return this.normal.copy(e),this.constant=t,this}setComponents(e,t,n,a){return this.normal.set(e,t,n),this.constant=a,this}setFromNormalAndCoplanarPoint(e,t){return this.normal.copy(e),this.constant=-t.dot(this.normal),this}setFromCoplanarPoints(e,t,n){const a=Pa.subVectors(n,t).cross(mg.subVectors(e,t)).normalize();return this.setFromNormalAndCoplanarPoint(a,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){const e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,t){return t.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,t){const n=e.delta(Pa),a=this.normal.dot(n);if(a===0)return this.distanceToPoint(e.start)===0?t.copy(e.start):null;const o=-(e.start.dot(this.normal)+this.constant)/a;return o<0||o>1?null:t.copy(e.start).addScaledVector(n,o)}intersectsLine(e){const t=this.distanceToPoint(e.start),n=this.distanceToPoint(e.end);return t<0&&n>0||n<0&&t>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,t){const n=t||_g.getNormalMatrix(e),a=this.coplanarPoint(Pa).applyMatrix4(e),o=this.normal.applyMatrix3(n).normalize();return this.constant=-a.dot(o),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}}const yi=new ko,gg=new nt(.5,.5),Es=new Y;class zo{constructor(e=new ri,t=new ri,n=new ri,a=new ri,o=new ri,u=new ri){this.planes=[e,t,n,a,o,u]}set(e,t,n,a,o,u){const h=this.planes;return h[0].copy(e),h[1].copy(t),h[2].copy(n),h[3].copy(a),h[4].copy(o),h[5].copy(u),this}copy(e){const t=this.planes;for(let n=0;n<6;n++)t[n].copy(e.planes[n]);return this}setFromProjectionMatrix(e,t=Fn,n=!1){const a=this.planes,o=e.elements,u=o[0],h=o[1],p=o[2],f=o[3],g=o[4],v=o[5],x=o[6],y=o[7],R=o[8],C=o[9],E=o[10],m=o[11],O=o[12],U=o[13],L=o[14],B=o[15];if(a[0].setComponents(f-u,y-g,m-R,B-O).normalize(),a[1].setComponents(f+u,y+g,m+R,B+O).normalize(),a[2].setComponents(f+h,y+v,m+C,B+U).normalize(),a[3].setComponents(f-h,y-v,m-C,B-U).normalize(),n)a[4].setComponents(p,x,E,L).normalize(),a[5].setComponents(f-p,y-x,m-E,B-L).normalize();else if(a[4].setComponents(f-p,y-x,m-E,B-L).normalize(),t===Fn)a[5].setComponents(f+p,y+x,m+E,B+L).normalize();else if(t===Is)a[5].setComponents(p,x,E,L).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+t);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),yi.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{const t=e.geometry;t.boundingSphere===null&&t.computeBoundingSphere(),yi.copy(t.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(yi)}intersectsSprite(e){yi.center.set(0,0,0);const t=gg.distanceTo(e.center);return yi.radius=.7071067811865476+t,yi.applyMatrix4(e.matrixWorld),this.intersectsSphere(yi)}intersectsSphere(e){const t=this.planes,n=e.center,a=-e.radius;for(let o=0;o<6;o++)if(t[o].distanceToPoint(n)<a)return!1;return!0}intersectsBox(e){const t=this.planes;for(let n=0;n<6;n++){const a=t[n];if(Es.x=a.normal.x>0?e.max.x:e.min.x,Es.y=a.normal.y>0?e.max.y:e.min.y,Es.z=a.normal.z>0?e.max.z:e.min.z,a.distanceToPoint(Es)<0)return!1}return!0}containsPoint(e){const t=this.planes;for(let n=0;n<6;n++)if(t[n].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}class lc extends sn{constructor(e,t,n,a,o,u,h,p,f){super(e,t,n,a,o,u,h,p,f),this.isCanvasTexture=!0,this.needsUpdate=!0}}class mu extends sn{constructor(e,t,n=Pi,a,o,u,h=wn,p=wn,f,g=yr,v=1){if(g!==yr&&g!==Mr)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");const x={width:e,height:t,depth:v};super(x,a,o,u,h,p,g,n,f),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.source=new Oo(Object.assign({},e.image)),this.compareFunction=e.compareFunction,this}toJSON(e){const t=super.toJSON(e);return this.compareFunction!==null&&(t.compareFunction=this.compareFunction),t}}class _u extends sn{constructor(e=null){super(),this.sourceTexture=e,this.isExternalTexture=!0}copy(e){return super.copy(e),this.sourceTexture=e.sourceTexture,this}}class ar extends hi{constructor(e=1,t=1,n=1,a=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:t,widthSegments:n,heightSegments:a};const o=e/2,u=t/2,h=Math.floor(n),p=Math.floor(a),f=h+1,g=p+1,v=e/h,x=t/p,y=[],R=[],C=[],E=[];for(let m=0;m<g;m++){const O=m*x-u;for(let U=0;U<f;U++){const L=U*v-o;R.push(L,-O,0),C.push(0,0,1),E.push(U/h),E.push(1-m/p)}}for(let m=0;m<p;m++)for(let O=0;O<h;O++){const U=O+f*m,L=O+f*(m+1),B=O+1+f*(m+1),D=O+1+f*m;y.push(U,L,D),y.push(L,B,D)}this.setIndex(y),this.setAttribute("position",new li(R,3)),this.setAttribute("normal",new li(C,3)),this.setAttribute("uv",new li(E,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new ar(e.width,e.height,e.widthSegments,e.heightSegments)}}class vg extends Lr{constructor(e){super(),this.isMeshStandardMaterial=!0,this.type="MeshStandardMaterial",this.defines={STANDARD:""},this.color=new ft(16777215),this.roughness=1,this.metalness=0,this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.emissive=new ft(0),this.emissiveIntensity=1,this.emissiveMap=null,this.bumpMap=null,this.bumpScale=1,this.normalMap=null,this.normalMapType=iu,this.normalScale=new nt(1,1),this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.roughnessMap=null,this.metalnessMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new Nn,this.envMapIntensity=1,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.flatShading=!1,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.defines={STANDARD:""},this.color.copy(e.color),this.roughness=e.roughness,this.metalness=e.metalness,this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.emissive.copy(e.emissive),this.emissiveMap=e.emissiveMap,this.emissiveIntensity=e.emissiveIntensity,this.bumpMap=e.bumpMap,this.bumpScale=e.bumpScale,this.normalMap=e.normalMap,this.normalMapType=e.normalMapType,this.normalScale.copy(e.normalScale),this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.roughnessMap=e.roughnessMap,this.metalnessMap=e.metalnessMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.envMapIntensity=e.envMapIntensity,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.flatShading=e.flatShading,this.fog=e.fog,this}}class xg extends Lr{constructor(e){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=P_,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}}class Eg extends Lr{constructor(e){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}}class gu extends Yt{constructor(e,t=1){super(),this.isLight=!0,this.type="Light",this.color=new ft(e),this.intensity=t}dispose(){}copy(e,t){return super.copy(e,t),this.color.copy(e.color),this.intensity=e.intensity,this}toJSON(e){const t=super.toJSON(e);return t.object.color=this.color.getHex(),t.object.intensity=this.intensity,this.groundColor!==void 0&&(t.object.groundColor=this.groundColor.getHex()),this.distance!==void 0&&(t.object.distance=this.distance),this.angle!==void 0&&(t.object.angle=this.angle),this.decay!==void 0&&(t.object.decay=this.decay),this.penumbra!==void 0&&(t.object.penumbra=this.penumbra),this.shadow!==void 0&&(t.object.shadow=this.shadow.toJSON()),this.target!==void 0&&(t.object.target=this.target.uuid),t}}class Sg extends gu{constructor(e,t,n){super(e,n),this.isHemisphereLight=!0,this.type="HemisphereLight",this.position.copy(Yt.DEFAULT_UP),this.updateMatrix(),this.groundColor=new ft(t)}copy(e,t){return super.copy(e,t),this.groundColor.copy(e.groundColor),this}}const Da=new Ut,cc=new Y,uc=new Y;class yg{constructor(e){this.camera=e,this.intensity=1,this.bias=0,this.normalBias=0,this.radius=1,this.blurSamples=8,this.mapSize=new nt(512,512),this.mapType=Un,this.map=null,this.mapPass=null,this.matrix=new Ut,this.autoUpdate=!0,this.needsUpdate=!1,this._frustum=new zo,this._frameExtents=new nt(1,1),this._viewportCount=1,this._viewports=[new It(0,0,1,1)]}getViewportCount(){return this._viewportCount}getFrustum(){return this._frustum}updateMatrices(e){const t=this.camera,n=this.matrix;cc.setFromMatrixPosition(e.matrixWorld),t.position.copy(cc),uc.setFromMatrixPosition(e.target.matrixWorld),t.lookAt(uc),t.updateMatrixWorld(),Da.multiplyMatrices(t.projectionMatrix,t.matrixWorldInverse),this._frustum.setFromProjectionMatrix(Da,t.coordinateSystem,t.reversedDepth),t.reversedDepth?n.set(.5,0,0,.5,0,.5,0,.5,0,0,1,0,0,0,0,1):n.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),n.multiply(Da)}getViewport(e){return this._viewports[e]}getFrameExtents(){return this._frameExtents}dispose(){this.map&&this.map.dispose(),this.mapPass&&this.mapPass.dispose()}copy(e){return this.camera=e.camera.clone(),this.intensity=e.intensity,this.bias=e.bias,this.radius=e.radius,this.autoUpdate=e.autoUpdate,this.needsUpdate=e.needsUpdate,this.normalBias=e.normalBias,this.blurSamples=e.blurSamples,this.mapSize.copy(e.mapSize),this}clone(){return new this.constructor().copy(this)}toJSON(){const e={};return this.intensity!==1&&(e.intensity=this.intensity),this.bias!==0&&(e.bias=this.bias),this.normalBias!==0&&(e.normalBias=this.normalBias),this.radius!==1&&(e.radius=this.radius),(this.mapSize.x!==512||this.mapSize.y!==512)&&(e.mapSize=this.mapSize.toArray()),e.camera=this.camera.toJSON(!1).object,delete e.camera.matrix,e}}class vu extends fu{constructor(e=-1,t=1,n=1,a=-1,o=.1,u=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=t,this.top=n,this.bottom=a,this.near=o,this.far=u,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,t,n,a,o,u){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=a,this.view.width=o,this.view.height=u,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=(this.right-this.left)/(2*this.zoom),t=(this.top-this.bottom)/(2*this.zoom),n=(this.right+this.left)/2,a=(this.top+this.bottom)/2;let o=n-e,u=n+e,h=a+t,p=a-t;if(this.view!==null&&this.view.enabled){const f=(this.right-this.left)/this.view.fullWidth/this.zoom,g=(this.top-this.bottom)/this.view.fullHeight/this.zoom;o+=f*this.view.offsetX,u=o+f*this.view.width,h-=g*this.view.offsetY,p=h-g*this.view.height}this.projectionMatrix.makeOrthographic(o,u,h,p,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.zoom=this.zoom,t.object.left=this.left,t.object.right=this.right,t.object.top=this.top,t.object.bottom=this.bottom,t.object.near=this.near,t.object.far=this.far,this.view!==null&&(t.object.view=Object.assign({},this.view)),t}}class Mg extends yg{constructor(){super(new vu(-5,5,5,-5,.5,500)),this.isDirectionalLightShadow=!0}}class Tg extends gu{constructor(e,t){super(e,t),this.isDirectionalLight=!0,this.type="DirectionalLight",this.position.copy(Yt.DEFAULT_UP),this.updateMatrix(),this.target=new Yt,this.shadow=new Mg}dispose(){this.shadow.dispose()}copy(e){return super.copy(e),this.target=e.target.clone(),this.shadow=e.shadow.clone(),this}}class wg extends mn{constructor(e=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=e}}class hc{constructor(e=1,t=0,n=0){this.radius=e,this.phi=t,this.theta=n}set(e,t,n){return this.radius=e,this.phi=t,this.theta=n,this}copy(e){return this.radius=e.radius,this.phi=e.phi,this.theta=e.theta,this}makeSafe(){return this.phi=ut(this.phi,1e-6,Math.PI-1e-6),this}setFromVector3(e){return this.setFromCartesianCoords(e.x,e.y,e.z)}setFromCartesianCoords(e,t,n){return this.radius=Math.sqrt(e*e+t*t+n*n),this.radius===0?(this.theta=0,this.phi=0):(this.theta=Math.atan2(e,n),this.phi=Math.acos(ut(t/this.radius,-1,1))),this}clone(){return new this.constructor().copy(this)}}class bg extends Fi{constructor(e,t=null){super(),this.object=e,this.domElement=t,this.enabled=!0,this.state=-1,this.keys={},this.mouseButtons={LEFT:null,MIDDLE:null,RIGHT:null},this.touches={ONE:null,TWO:null}}connect(e){if(e===void 0){console.warn("THREE.Controls: connect() now requires an element.");return}this.domElement!==null&&this.disconnect(),this.domElement=e}disconnect(){}dispose(){}update(){}}function dc(r,e,t,n){const a=Ag(n);switch(t){case Qc:return r*e;case tu:return r*e/a.components*a.byteLength;case Io:return r*e/a.components*a.byteLength;case nu:return r*e*2/a.components*a.byteLength;case Uo:return r*e*2/a.components*a.byteLength;case eu:return r*e*3/a.components*a.byteLength;case Tn:return r*e*4/a.components*a.byteLength;case No:return r*e*4/a.components*a.byteLength;case ws:case bs:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*8;case As:case Rs:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*16;case Ja:case eo:return Math.max(r,16)*Math.max(e,8)/4;case Za:case Qa:return Math.max(r,8)*Math.max(e,8)/2;case to:case no:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*8;case io:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*16;case ro:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*16;case so:return Math.floor((r+4)/5)*Math.floor((e+3)/4)*16;case ao:return Math.floor((r+4)/5)*Math.floor((e+4)/5)*16;case oo:return Math.floor((r+5)/6)*Math.floor((e+4)/5)*16;case lo:return Math.floor((r+5)/6)*Math.floor((e+5)/6)*16;case co:return Math.floor((r+7)/8)*Math.floor((e+4)/5)*16;case uo:return Math.floor((r+7)/8)*Math.floor((e+5)/6)*16;case ho:return Math.floor((r+7)/8)*Math.floor((e+7)/8)*16;case fo:return Math.floor((r+9)/10)*Math.floor((e+4)/5)*16;case po:return Math.floor((r+9)/10)*Math.floor((e+5)/6)*16;case mo:return Math.floor((r+9)/10)*Math.floor((e+7)/8)*16;case _o:return Math.floor((r+9)/10)*Math.floor((e+9)/10)*16;case go:return Math.floor((r+11)/12)*Math.floor((e+9)/10)*16;case vo:return Math.floor((r+11)/12)*Math.floor((e+11)/12)*16;case xo:case Eo:case So:return Math.ceil(r/4)*Math.ceil(e/4)*16;case yo:case Mo:return Math.ceil(r/4)*Math.ceil(e/4)*8;case To:case wo:return Math.ceil(r/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${t} format.`)}function Ag(r){switch(r){case Un:case Yc:return{byteLength:1,components:1};case Er:case Kc:case Cr:return{byteLength:2,components:1};case Lo:case Fo:return{byteLength:2,components:4};case Pi:case Do:case qn:return{byteLength:4,components:1};case Zc:case Jc:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${r}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:Po}}));typeof window<"u"&&(window.__THREE__?console.warn("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=Po);/**
 * @license
 * Copyright 2010-2025 Three.js Authors
 * SPDX-License-Identifier: MIT
 */function xu(){let r=null,e=!1,t=null,n=null;function a(o,u){t(o,u),n=r.requestAnimationFrame(a)}return{start:function(){e!==!0&&t!==null&&(n=r.requestAnimationFrame(a),e=!0)},stop:function(){r.cancelAnimationFrame(n),e=!1},setAnimationLoop:function(o){t=o},setContext:function(o){r=o}}}function Rg(r){const e=new WeakMap;function t(h,p){const f=h.array,g=h.usage,v=f.byteLength,x=r.createBuffer();r.bindBuffer(p,x),r.bufferData(p,f,g),h.onUploadCallback();let y;if(f instanceof Float32Array)y=r.FLOAT;else if(typeof Float16Array<"u"&&f instanceof Float16Array)y=r.HALF_FLOAT;else if(f instanceof Uint16Array)h.isFloat16BufferAttribute?y=r.HALF_FLOAT:y=r.UNSIGNED_SHORT;else if(f instanceof Int16Array)y=r.SHORT;else if(f instanceof Uint32Array)y=r.UNSIGNED_INT;else if(f instanceof Int32Array)y=r.INT;else if(f instanceof Int8Array)y=r.BYTE;else if(f instanceof Uint8Array)y=r.UNSIGNED_BYTE;else if(f instanceof Uint8ClampedArray)y=r.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+f);return{buffer:x,type:y,bytesPerElement:f.BYTES_PER_ELEMENT,version:h.version,size:v}}function n(h,p,f){const g=p.array,v=p.updateRanges;if(r.bindBuffer(f,h),v.length===0)r.bufferSubData(f,0,g);else{v.sort((y,R)=>y.start-R.start);let x=0;for(let y=1;y<v.length;y++){const R=v[x],C=v[y];C.start<=R.start+R.count+1?R.count=Math.max(R.count,C.start+C.count-R.start):(++x,v[x]=C)}v.length=x+1;for(let y=0,R=v.length;y<R;y++){const C=v[y];r.bufferSubData(f,C.start*g.BYTES_PER_ELEMENT,g,C.start,C.count)}p.clearUpdateRanges()}p.onUploadCallback()}function a(h){return h.isInterleavedBufferAttribute&&(h=h.data),e.get(h)}function o(h){h.isInterleavedBufferAttribute&&(h=h.data);const p=e.get(h);p&&(r.deleteBuffer(p.buffer),e.delete(h))}function u(h,p){if(h.isInterleavedBufferAttribute&&(h=h.data),h.isGLBufferAttribute){const g=e.get(h);(!g||g.version<h.version)&&e.set(h,{buffer:h.buffer,type:h.type,bytesPerElement:h.elementSize,version:h.version});return}const f=e.get(h);if(f===void 0)e.set(h,t(h,p));else if(f.version<h.version){if(f.size!==h.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");n(f.buffer,h,p),f.version=h.version}}return{get:a,remove:o,update:u}}var Cg=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,Pg=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,Dg=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,Lg=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Fg=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,Ig=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,Ug=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,Ng=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,Og=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec3 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 ).rgb;
	}
#endif`,kg=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,Bg=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,zg=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,Hg=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,Vg=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,Gg=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,Wg=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,Xg=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,$g=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,jg=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,qg=`#if defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#elif defined( USE_COLOR )
	diffuseColor.rgb *= vColor;
#endif`,Yg=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR )
	varying vec3 vColor;
#endif`,Kg=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec3 vColor;
#endif`,Zg=`#if defined( USE_COLOR_ALPHA )
	vColor = vec4( 1.0 );
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec3( 1.0 );
#endif
#ifdef USE_COLOR
	vColor *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.xyz *= instanceColor.xyz;
#endif
#ifdef USE_BATCHING_COLOR
	vec3 batchingColor = getBatchingColor( getIndirectIndex( gl_DrawID ) );
	vColor.xyz *= batchingColor.xyz;
#endif`,Jg=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
mat3 transposeMat3( const in mat3 m ) {
	mat3 tmp;
	tmp[ 0 ] = vec3( m[ 0 ].x, m[ 1 ].x, m[ 2 ].x );
	tmp[ 1 ] = vec3( m[ 0 ].y, m[ 1 ].y, m[ 2 ].y );
	tmp[ 2 ] = vec3( m[ 0 ].z, m[ 1 ].z, m[ 2 ].z );
	return tmp;
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,Qg=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,ev=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,tv=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,nv=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,iv=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,rv=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,sv="gl_FragColor = linearToOutputTexel( gl_FragColor );",av=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,ov=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
	#else
		vec4 envColor = vec4( 0.0 );
	#endif
	#ifdef ENVMAP_BLENDING_MULTIPLY
		outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_MIX )
		outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_ADD )
		outgoingLight += envColor.xyz * specularStrength * reflectivity;
	#endif
#endif`,lv=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
	
#endif`,cv=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,uv=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,hv=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,dv=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,fv=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,pv=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,mv=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,_v=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,gv=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,vv=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,xv=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,Ev=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,Sv=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, roughness * roughness) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,yv=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,Mv=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,Tv=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,wv=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,bv=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb * ( 1.0 - metalnessFactor );
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = mix( min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = mix( vec3( 0.04 ), diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.07, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,Av=`struct PhysicalMaterial {
	vec3 diffuseColor;
	float roughness;
	vec3 specularColor;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return saturate(v);
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColor;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transposeMat3( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float a = roughness < 0.25 ? -339.2 * r2 + 161.4 * roughness - 25.9 : -8.48 * r2 + 14.3 * roughness - 9.95;
	float b = roughness < 0.25 ? 44.0 * r2 - 23.7 * roughness + 3.26 : 1.97 * r2 - 3.27 * roughness + 0.72;
	float DG = exp( a * dotNV + b ) + ( roughness < 0.25 ? 0.0 : 0.1 * ( roughness - 0.25 ) );
	return saturate( DG * RECIPROCAL_PI );
}
vec2 DFGApprox( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	const vec4 c0 = vec4( - 1, - 0.0275, - 0.572, 0.022 );
	const vec4 c1 = vec4( 1, 0.0425, 1.04, - 0.04 );
	vec4 r = roughness * c0 + c1;
	float a004 = min( r.x * r.x, exp2( - 9.28 * dotNV ) ) * r.x + r.y;
	vec2 fab = vec2( - 1.04, 1.04 ) * a004 + r.zw;
	return fab;
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColor * t2.x + ( vec3( 1.0 ) - material.specularColor ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseColor * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
	#endif
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnel, material.roughness, singleScattering, multiScattering );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScattering, multiScattering );
	#endif
	vec3 totalScattering = singleScattering + multiScattering;
	vec3 diffuse = material.diffuseColor * ( 1.0 - max( max( totalScattering.r, totalScattering.g ), totalScattering.b ) );
	reflectedLight.indirectSpecular += radiance * singleScattering;
	reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;
	reflectedLight.indirectDiffuse += diffuse * cosineWeightedIrradiance;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,Rv=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnel = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,Cv=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
		iblIrradiance += getIBLIrradiance( geometryNormal );
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,Pv=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,Dv=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,Lv=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,Fv=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,Iv=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,Uv=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,Nv=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,Ov=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,kv=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Bv=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,zv=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,Hv=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,Vv=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,Gv=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Wv=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,Xv=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,$v=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,jv=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,qv=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Yv=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Kv=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,Zv=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Jv=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,Qv=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,e0=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,t0=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,n0=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,i0=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return depth * ( near - far ) - near;
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return ( near * far ) / ( ( far - near ) * depth - far );
}`,r0=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,s0=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,a0=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,o0=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,l0=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,c0=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,u0=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform sampler2D pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	float texture2DCompare( sampler2D depths, vec2 uv, float compare ) {
		float depth = unpackRGBAToDepth( texture2D( depths, uv ) );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			return step( depth, compare );
		#else
			return step( compare, depth );
		#endif
	}
	vec2 texture2DDistribution( sampler2D shadow, vec2 uv ) {
		return unpackRGBATo2Half( texture2D( shadow, uv ) );
	}
	float VSMShadow( sampler2D shadow, vec2 uv, float compare ) {
		float occlusion = 1.0;
		vec2 distribution = texture2DDistribution( shadow, uv );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			float hard_shadow = step( distribution.x, compare );
		#else
			float hard_shadow = step( compare, distribution.x );
		#endif
		if ( hard_shadow != 1.0 ) {
			float distance = compare - distribution.x;
			float variance = max( 0.00000, distribution.y * distribution.y );
			float softness_probability = variance / (variance + distance * distance );			softness_probability = clamp( ( softness_probability - 0.3 ) / ( 0.95 - 0.3 ), 0.0, 1.0 );			occlusion = clamp( max( hard_shadow, softness_probability ), 0.0, 1.0 );
		}
		return occlusion;
	}
	float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		float shadow = 1.0;
		shadowCoord.xyz /= shadowCoord.w;
		shadowCoord.z += shadowBias;
		bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
		bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
		if ( frustumTest ) {
		#if defined( SHADOWMAP_TYPE_PCF )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx0 = - texelSize.x * shadowRadius;
			float dy0 = - texelSize.y * shadowRadius;
			float dx1 = + texelSize.x * shadowRadius;
			float dy1 = + texelSize.y * shadowRadius;
			float dx2 = dx0 / 2.0;
			float dy2 = dy0 / 2.0;
			float dx3 = dx1 / 2.0;
			float dy3 = dy1 / 2.0;
			shadow = (
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy1 ), shadowCoord.z )
			) * ( 1.0 / 17.0 );
		#elif defined( SHADOWMAP_TYPE_PCF_SOFT )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx = texelSize.x;
			float dy = texelSize.y;
			vec2 uv = shadowCoord.xy;
			vec2 f = fract( uv * shadowMapSize + 0.5 );
			uv -= f * texelSize;
			shadow = (
				texture2DCompare( shadowMap, uv, shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( dx, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( 0.0, dy ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, 0.0 ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 0.0 ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, dy ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( 0.0, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 0.0, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( texture2DCompare( shadowMap, uv + vec2( dx, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( dx, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( mix( texture2DCompare( shadowMap, uv + vec2( -dx, -dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, -dy ), shadowCoord.z ),
						  f.x ),
					 mix( texture2DCompare( shadowMap, uv + vec2( -dx, 2.0 * dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 2.0 * dy ), shadowCoord.z ),
						  f.x ),
					 f.y )
			) * ( 1.0 / 9.0 );
		#elif defined( SHADOWMAP_TYPE_VSM )
			shadow = VSMShadow( shadowMap, shadowCoord.xy, shadowCoord.z );
		#else
			shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );
		#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	vec2 cubeToUV( vec3 v, float texelSizeY ) {
		vec3 absV = abs( v );
		float scaleToCube = 1.0 / max( absV.x, max( absV.y, absV.z ) );
		absV *= scaleToCube;
		v *= scaleToCube * ( 1.0 - 2.0 * texelSizeY );
		vec2 planar = v.xy;
		float almostATexel = 1.5 * texelSizeY;
		float almostOne = 1.0 - almostATexel;
		if ( absV.z >= almostOne ) {
			if ( v.z > 0.0 )
				planar.x = 4.0 - v.x;
		} else if ( absV.x >= almostOne ) {
			float signX = sign( v.x );
			planar.x = v.z * signX + 2.0 * signX;
		} else if ( absV.y >= almostOne ) {
			float signY = sign( v.y );
			planar.x = v.x + 2.0 * signY + 2.0;
			planar.y = v.z * signY - 2.0;
		}
		return vec2( 0.125, 0.25 ) * planar + vec2( 0.375, 0.75 );
	}
	float getPointShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		
		float lightToPositionLength = length( lightToPosition );
		if ( lightToPositionLength - shadowCameraFar <= 0.0 && lightToPositionLength - shadowCameraNear >= 0.0 ) {
			float dp = ( lightToPositionLength - shadowCameraNear ) / ( shadowCameraFar - shadowCameraNear );			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			vec2 texelSize = vec2( 1.0 ) / ( shadowMapSize * vec2( 4.0, 2.0 ) );
			#if defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_PCF_SOFT ) || defined( SHADOWMAP_TYPE_VSM )
				vec2 offset = vec2( - 1, 1 ) * shadowRadius * texelSize.y;
				shadow = (
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxx, texelSize.y ), dp )
				) * ( 1.0 / 9.0 );
			#else
				shadow = texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp );
			#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
#endif`,h0=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,d0=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,f0=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,p0=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,m0=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,_0=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,g0=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,v0=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,x0=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,E0=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,S0=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,y0=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseColor, material.specularColor, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,M0=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,T0=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,w0=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,b0=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,A0=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const R0=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,C0=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,P0=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,D0=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,L0=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,F0=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,I0=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,U0=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,N0=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,O0=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = packDepthToRGBA( dist );
}`,k0=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,B0=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,z0=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,H0=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,V0=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,G0=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,W0=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,X0=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,$0=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,j0=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,q0=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,Y0=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <packing>
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( packNormalToRGB( normal ), diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,K0=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Z0=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,J0=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,Q0=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
		float sheenEnergyComp = 1.0 - 0.157 * max3( material.sheenColor );
		outgoingLight = outgoingLight * sheenEnergyComp + sheenSpecularDirect + sheenSpecularIndirect;
	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,ex=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,tx=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,nx=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,ix=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,rx=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,sx=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <packing>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,ax=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,ox=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,at={alphahash_fragment:Cg,alphahash_pars_fragment:Pg,alphamap_fragment:Dg,alphamap_pars_fragment:Lg,alphatest_fragment:Fg,alphatest_pars_fragment:Ig,aomap_fragment:Ug,aomap_pars_fragment:Ng,batching_pars_vertex:Og,batching_vertex:kg,begin_vertex:Bg,beginnormal_vertex:zg,bsdfs:Hg,iridescence_fragment:Vg,bumpmap_pars_fragment:Gg,clipping_planes_fragment:Wg,clipping_planes_pars_fragment:Xg,clipping_planes_pars_vertex:$g,clipping_planes_vertex:jg,color_fragment:qg,color_pars_fragment:Yg,color_pars_vertex:Kg,color_vertex:Zg,common:Jg,cube_uv_reflection_fragment:Qg,defaultnormal_vertex:ev,displacementmap_pars_vertex:tv,displacementmap_vertex:nv,emissivemap_fragment:iv,emissivemap_pars_fragment:rv,colorspace_fragment:sv,colorspace_pars_fragment:av,envmap_fragment:ov,envmap_common_pars_fragment:lv,envmap_pars_fragment:cv,envmap_pars_vertex:uv,envmap_physical_pars_fragment:Sv,envmap_vertex:hv,fog_vertex:dv,fog_pars_vertex:fv,fog_fragment:pv,fog_pars_fragment:mv,gradientmap_pars_fragment:_v,lightmap_pars_fragment:gv,lights_lambert_fragment:vv,lights_lambert_pars_fragment:xv,lights_pars_begin:Ev,lights_toon_fragment:yv,lights_toon_pars_fragment:Mv,lights_phong_fragment:Tv,lights_phong_pars_fragment:wv,lights_physical_fragment:bv,lights_physical_pars_fragment:Av,lights_fragment_begin:Rv,lights_fragment_maps:Cv,lights_fragment_end:Pv,logdepthbuf_fragment:Dv,logdepthbuf_pars_fragment:Lv,logdepthbuf_pars_vertex:Fv,logdepthbuf_vertex:Iv,map_fragment:Uv,map_pars_fragment:Nv,map_particle_fragment:Ov,map_particle_pars_fragment:kv,metalnessmap_fragment:Bv,metalnessmap_pars_fragment:zv,morphinstance_vertex:Hv,morphcolor_vertex:Vv,morphnormal_vertex:Gv,morphtarget_pars_vertex:Wv,morphtarget_vertex:Xv,normal_fragment_begin:$v,normal_fragment_maps:jv,normal_pars_fragment:qv,normal_pars_vertex:Yv,normal_vertex:Kv,normalmap_pars_fragment:Zv,clearcoat_normal_fragment_begin:Jv,clearcoat_normal_fragment_maps:Qv,clearcoat_pars_fragment:e0,iridescence_pars_fragment:t0,opaque_fragment:n0,packing:i0,premultiplied_alpha_fragment:r0,project_vertex:s0,dithering_fragment:a0,dithering_pars_fragment:o0,roughnessmap_fragment:l0,roughnessmap_pars_fragment:c0,shadowmap_pars_fragment:u0,shadowmap_pars_vertex:h0,shadowmap_vertex:d0,shadowmask_pars_fragment:f0,skinbase_vertex:p0,skinning_pars_vertex:m0,skinning_vertex:_0,skinnormal_vertex:g0,specularmap_fragment:v0,specularmap_pars_fragment:x0,tonemapping_fragment:E0,tonemapping_pars_fragment:S0,transmission_fragment:y0,transmission_pars_fragment:M0,uv_pars_fragment:T0,uv_pars_vertex:w0,uv_vertex:b0,worldpos_vertex:A0,background_vert:R0,background_frag:C0,backgroundCube_vert:P0,backgroundCube_frag:D0,cube_vert:L0,cube_frag:F0,depth_vert:I0,depth_frag:U0,distanceRGBA_vert:N0,distanceRGBA_frag:O0,equirect_vert:k0,equirect_frag:B0,linedashed_vert:z0,linedashed_frag:H0,meshbasic_vert:V0,meshbasic_frag:G0,meshlambert_vert:W0,meshlambert_frag:X0,meshmatcap_vert:$0,meshmatcap_frag:j0,meshnormal_vert:q0,meshnormal_frag:Y0,meshphong_vert:K0,meshphong_frag:Z0,meshphysical_vert:J0,meshphysical_frag:Q0,meshtoon_vert:ex,meshtoon_frag:tx,points_vert:nx,points_frag:ix,shadow_vert:rx,shadow_frag:sx,sprite_vert:ax,sprite_frag:ox},Re={common:{diffuse:{value:new ft(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new it},alphaMap:{value:null},alphaMapTransform:{value:new it},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new it}},envmap:{envMap:{value:null},envMapRotation:{value:new it},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new it}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new it}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new it},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new it},normalScale:{value:new nt(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new it},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new it}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new it}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new it}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new ft(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMap:{value:[]},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotShadowMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMap:{value:[]},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new ft(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new it},alphaTest:{value:0},uvTransform:{value:new it}},sprite:{diffuse:{value:new ft(16777215)},opacity:{value:1},center:{value:new nt(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new it},alphaMap:{value:null},alphaMapTransform:{value:new it},alphaTest:{value:0}}},Dn={basic:{uniforms:rn([Re.common,Re.specularmap,Re.envmap,Re.aomap,Re.lightmap,Re.fog]),vertexShader:at.meshbasic_vert,fragmentShader:at.meshbasic_frag},lambert:{uniforms:rn([Re.common,Re.specularmap,Re.envmap,Re.aomap,Re.lightmap,Re.emissivemap,Re.bumpmap,Re.normalmap,Re.displacementmap,Re.fog,Re.lights,{emissive:{value:new ft(0)}}]),vertexShader:at.meshlambert_vert,fragmentShader:at.meshlambert_frag},phong:{uniforms:rn([Re.common,Re.specularmap,Re.envmap,Re.aomap,Re.lightmap,Re.emissivemap,Re.bumpmap,Re.normalmap,Re.displacementmap,Re.fog,Re.lights,{emissive:{value:new ft(0)},specular:{value:new ft(1118481)},shininess:{value:30}}]),vertexShader:at.meshphong_vert,fragmentShader:at.meshphong_frag},standard:{uniforms:rn([Re.common,Re.envmap,Re.aomap,Re.lightmap,Re.emissivemap,Re.bumpmap,Re.normalmap,Re.displacementmap,Re.roughnessmap,Re.metalnessmap,Re.fog,Re.lights,{emissive:{value:new ft(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:at.meshphysical_vert,fragmentShader:at.meshphysical_frag},toon:{uniforms:rn([Re.common,Re.aomap,Re.lightmap,Re.emissivemap,Re.bumpmap,Re.normalmap,Re.displacementmap,Re.gradientmap,Re.fog,Re.lights,{emissive:{value:new ft(0)}}]),vertexShader:at.meshtoon_vert,fragmentShader:at.meshtoon_frag},matcap:{uniforms:rn([Re.common,Re.bumpmap,Re.normalmap,Re.displacementmap,Re.fog,{matcap:{value:null}}]),vertexShader:at.meshmatcap_vert,fragmentShader:at.meshmatcap_frag},points:{uniforms:rn([Re.points,Re.fog]),vertexShader:at.points_vert,fragmentShader:at.points_frag},dashed:{uniforms:rn([Re.common,Re.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:at.linedashed_vert,fragmentShader:at.linedashed_frag},depth:{uniforms:rn([Re.common,Re.displacementmap]),vertexShader:at.depth_vert,fragmentShader:at.depth_frag},normal:{uniforms:rn([Re.common,Re.bumpmap,Re.normalmap,Re.displacementmap,{opacity:{value:1}}]),vertexShader:at.meshnormal_vert,fragmentShader:at.meshnormal_frag},sprite:{uniforms:rn([Re.sprite,Re.fog]),vertexShader:at.sprite_vert,fragmentShader:at.sprite_frag},background:{uniforms:{uvTransform:{value:new it},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:at.background_vert,fragmentShader:at.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new it}},vertexShader:at.backgroundCube_vert,fragmentShader:at.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:at.cube_vert,fragmentShader:at.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:at.equirect_vert,fragmentShader:at.equirect_frag},distanceRGBA:{uniforms:rn([Re.common,Re.displacementmap,{referencePosition:{value:new Y},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:at.distanceRGBA_vert,fragmentShader:at.distanceRGBA_frag},shadow:{uniforms:rn([Re.lights,Re.fog,{color:{value:new ft(0)},opacity:{value:1}}]),vertexShader:at.shadow_vert,fragmentShader:at.shadow_frag}};Dn.physical={uniforms:rn([Dn.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new it},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new it},clearcoatNormalScale:{value:new nt(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new it},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new it},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new it},sheen:{value:0},sheenColor:{value:new ft(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new it},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new it},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new it},transmissionSamplerSize:{value:new nt},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new it},attenuationDistance:{value:0},attenuationColor:{value:new ft(0)},specularColor:{value:new ft(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new it},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new it},anisotropyVector:{value:new nt},anisotropyMap:{value:null},anisotropyMapTransform:{value:new it}}]),vertexShader:at.meshphysical_vert,fragmentShader:at.meshphysical_frag};const Ss={r:0,b:0,g:0},Mi=new Nn,lx=new Ut;function cx(r,e,t,n,a,o,u){const h=new ft(0);let p=o===!0?0:1,f,g,v=null,x=0,y=null;function R(U){let L=U.isScene===!0?U.background:null;return L&&L.isTexture&&(L=(U.backgroundBlurriness>0?t:e).get(L)),L}function C(U){let L=!1;const B=R(U);B===null?m(h,p):B&&B.isColor&&(m(B,1),L=!0);const D=r.xr.getEnvironmentBlendMode();D==="additive"?n.buffers.color.setClear(0,0,0,1,u):D==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,u),(r.autoClear||L)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),r.clear(r.autoClearColor,r.autoClearDepth,r.autoClearStencil))}function E(U,L){const B=R(L);B&&(B.isCubeTexture||B.mapping===Bs)?(g===void 0&&(g=new _n(new Fr(1,1,1),new ui({name:"BackgroundCubeMaterial",uniforms:sr(Dn.backgroundCube.uniforms),vertexShader:Dn.backgroundCube.vertexShader,fragmentShader:Dn.backgroundCube.fragmentShader,side:cn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),g.geometry.deleteAttribute("normal"),g.geometry.deleteAttribute("uv"),g.onBeforeRender=function(D,H,q){this.matrixWorld.copyPosition(q.matrixWorld)},Object.defineProperty(g.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),a.update(g)),Mi.copy(L.backgroundRotation),Mi.x*=-1,Mi.y*=-1,Mi.z*=-1,B.isCubeTexture&&B.isRenderTargetTexture===!1&&(Mi.y*=-1,Mi.z*=-1),g.material.uniforms.envMap.value=B,g.material.uniforms.flipEnvMap.value=B.isCubeTexture&&B.isRenderTargetTexture===!1?-1:1,g.material.uniforms.backgroundBlurriness.value=L.backgroundBlurriness,g.material.uniforms.backgroundIntensity.value=L.backgroundIntensity,g.material.uniforms.backgroundRotation.value.setFromMatrix4(lx.makeRotationFromEuler(Mi)),g.material.toneMapped=gt.getTransfer(B.colorSpace)!==Tt,(v!==B||x!==B.version||y!==r.toneMapping)&&(g.material.needsUpdate=!0,v=B,x=B.version,y=r.toneMapping),g.layers.enableAll(),U.unshift(g,g.geometry,g.material,0,0,null)):B&&B.isTexture&&(f===void 0&&(f=new _n(new ar(2,2),new ui({name:"BackgroundMaterial",uniforms:sr(Dn.background.uniforms),vertexShader:Dn.background.vertexShader,fragmentShader:Dn.background.fragmentShader,side:ci,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),f.geometry.deleteAttribute("normal"),Object.defineProperty(f.material,"map",{get:function(){return this.uniforms.t2D.value}}),a.update(f)),f.material.uniforms.t2D.value=B,f.material.uniforms.backgroundIntensity.value=L.backgroundIntensity,f.material.toneMapped=gt.getTransfer(B.colorSpace)!==Tt,B.matrixAutoUpdate===!0&&B.updateMatrix(),f.material.uniforms.uvTransform.value.copy(B.matrix),(v!==B||x!==B.version||y!==r.toneMapping)&&(f.material.needsUpdate=!0,v=B,x=B.version,y=r.toneMapping),f.layers.enableAll(),U.unshift(f,f.geometry,f.material,0,0,null))}function m(U,L){U.getRGB(Ss,du(r)),n.buffers.color.setClear(Ss.r,Ss.g,Ss.b,L,u)}function O(){g!==void 0&&(g.geometry.dispose(),g.material.dispose(),g=void 0),f!==void 0&&(f.geometry.dispose(),f.material.dispose(),f=void 0)}return{getClearColor:function(){return h},setClearColor:function(U,L=1){h.set(U),p=L,m(h,p)},getClearAlpha:function(){return p},setClearAlpha:function(U){p=U,m(h,p)},render:C,addToRenderList:E,dispose:O}}function ux(r,e){const t=r.getParameter(r.MAX_VERTEX_ATTRIBS),n={},a=x(null);let o=a,u=!1;function h(T,z,K,te,Q){let ue=!1;const se=v(te,K,z);o!==se&&(o=se,f(o.object)),ue=y(T,te,K,Q),ue&&R(T,te,K,Q),Q!==null&&e.update(Q,r.ELEMENT_ARRAY_BUFFER),(ue||u)&&(u=!1,L(T,z,K,te),Q!==null&&r.bindBuffer(r.ELEMENT_ARRAY_BUFFER,e.get(Q).buffer))}function p(){return r.createVertexArray()}function f(T){return r.bindVertexArray(T)}function g(T){return r.deleteVertexArray(T)}function v(T,z,K){const te=K.wireframe===!0;let Q=n[T.id];Q===void 0&&(Q={},n[T.id]=Q);let ue=Q[z.id];ue===void 0&&(ue={},Q[z.id]=ue);let se=ue[te];return se===void 0&&(se=x(p()),ue[te]=se),se}function x(T){const z=[],K=[],te=[];for(let Q=0;Q<t;Q++)z[Q]=0,K[Q]=0,te[Q]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:z,enabledAttributes:K,attributeDivisors:te,object:T,attributes:{},index:null}}function y(T,z,K,te){const Q=o.attributes,ue=z.attributes;let se=0;const ve=K.getAttributes();for(const ne in ve)if(ve[ne].location>=0){const Pe=Q[ne];let Be=ue[ne];if(Be===void 0&&(ne==="instanceMatrix"&&T.instanceMatrix&&(Be=T.instanceMatrix),ne==="instanceColor"&&T.instanceColor&&(Be=T.instanceColor)),Pe===void 0||Pe.attribute!==Be||Be&&Pe.data!==Be.data)return!0;se++}return o.attributesNum!==se||o.index!==te}function R(T,z,K,te){const Q={},ue=z.attributes;let se=0;const ve=K.getAttributes();for(const ne in ve)if(ve[ne].location>=0){let Pe=ue[ne];Pe===void 0&&(ne==="instanceMatrix"&&T.instanceMatrix&&(Pe=T.instanceMatrix),ne==="instanceColor"&&T.instanceColor&&(Pe=T.instanceColor));const Be={};Be.attribute=Pe,Pe&&Pe.data&&(Be.data=Pe.data),Q[ne]=Be,se++}o.attributes=Q,o.attributesNum=se,o.index=te}function C(){const T=o.newAttributes;for(let z=0,K=T.length;z<K;z++)T[z]=0}function E(T){m(T,0)}function m(T,z){const K=o.newAttributes,te=o.enabledAttributes,Q=o.attributeDivisors;K[T]=1,te[T]===0&&(r.enableVertexAttribArray(T),te[T]=1),Q[T]!==z&&(r.vertexAttribDivisor(T,z),Q[T]=z)}function O(){const T=o.newAttributes,z=o.enabledAttributes;for(let K=0,te=z.length;K<te;K++)z[K]!==T[K]&&(r.disableVertexAttribArray(K),z[K]=0)}function U(T,z,K,te,Q,ue,se){se===!0?r.vertexAttribIPointer(T,z,K,Q,ue):r.vertexAttribPointer(T,z,K,te,Q,ue)}function L(T,z,K,te){C();const Q=te.attributes,ue=K.getAttributes(),se=z.defaultAttributeValues;for(const ve in ue){const ne=ue[ve];if(ne.location>=0){let we=Q[ve];if(we===void 0&&(ve==="instanceMatrix"&&T.instanceMatrix&&(we=T.instanceMatrix),ve==="instanceColor"&&T.instanceColor&&(we=T.instanceColor)),we!==void 0){const Pe=we.normalized,Be=we.itemSize,Ze=e.get(we);if(Ze===void 0)continue;const _t=Ze.buffer,tt=Ze.type,Qe=Ze.bytesPerElement,ce=tt===r.INT||tt===r.UNSIGNED_INT||we.gpuType===Do;if(we.isInterleavedBufferAttribute){const he=we.data,oe=he.stride,ye=we.offset;if(he.isInstancedInterleavedBuffer){for(let He=0;He<ne.locationSize;He++)m(ne.location+He,he.meshPerAttribute);T.isInstancedMesh!==!0&&te._maxInstanceCount===void 0&&(te._maxInstanceCount=he.meshPerAttribute*he.count)}else for(let He=0;He<ne.locationSize;He++)E(ne.location+He);r.bindBuffer(r.ARRAY_BUFFER,_t);for(let He=0;He<ne.locationSize;He++)U(ne.location+He,Be/ne.locationSize,tt,Pe,oe*Qe,(ye+Be/ne.locationSize*He)*Qe,ce)}else{if(we.isInstancedBufferAttribute){for(let he=0;he<ne.locationSize;he++)m(ne.location+he,we.meshPerAttribute);T.isInstancedMesh!==!0&&te._maxInstanceCount===void 0&&(te._maxInstanceCount=we.meshPerAttribute*we.count)}else for(let he=0;he<ne.locationSize;he++)E(ne.location+he);r.bindBuffer(r.ARRAY_BUFFER,_t);for(let he=0;he<ne.locationSize;he++)U(ne.location+he,Be/ne.locationSize,tt,Pe,Be*Qe,Be/ne.locationSize*he*Qe,ce)}}else if(se!==void 0){const Pe=se[ve];if(Pe!==void 0)switch(Pe.length){case 2:r.vertexAttrib2fv(ne.location,Pe);break;case 3:r.vertexAttrib3fv(ne.location,Pe);break;case 4:r.vertexAttrib4fv(ne.location,Pe);break;default:r.vertexAttrib1fv(ne.location,Pe)}}}}O()}function B(){q();for(const T in n){const z=n[T];for(const K in z){const te=z[K];for(const Q in te)g(te[Q].object),delete te[Q];delete z[K]}delete n[T]}}function D(T){if(n[T.id]===void 0)return;const z=n[T.id];for(const K in z){const te=z[K];for(const Q in te)g(te[Q].object),delete te[Q];delete z[K]}delete n[T.id]}function H(T){for(const z in n){const K=n[z];if(K[T.id]===void 0)continue;const te=K[T.id];for(const Q in te)g(te[Q].object),delete te[Q];delete K[T.id]}}function q(){P(),u=!0,o!==a&&(o=a,f(o.object))}function P(){a.geometry=null,a.program=null,a.wireframe=!1}return{setup:h,reset:q,resetDefaultState:P,dispose:B,releaseStatesOfGeometry:D,releaseStatesOfProgram:H,initAttributes:C,enableAttribute:E,disableUnusedAttributes:O}}function hx(r,e,t){let n;function a(f){n=f}function o(f,g){r.drawArrays(n,f,g),t.update(g,n,1)}function u(f,g,v){v!==0&&(r.drawArraysInstanced(n,f,g,v),t.update(g,n,v))}function h(f,g,v){if(v===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(n,f,0,g,0,v);let y=0;for(let R=0;R<v;R++)y+=g[R];t.update(y,n,1)}function p(f,g,v,x){if(v===0)return;const y=e.get("WEBGL_multi_draw");if(y===null)for(let R=0;R<f.length;R++)u(f[R],g[R],x[R]);else{y.multiDrawArraysInstancedWEBGL(n,f,0,g,0,x,0,v);let R=0;for(let C=0;C<v;C++)R+=g[C]*x[C];t.update(R,n,1)}}this.setMode=a,this.render=o,this.renderInstances=u,this.renderMultiDraw=h,this.renderMultiDrawInstances=p}function dx(r,e,t,n){let a;function o(){if(a!==void 0)return a;if(e.has("EXT_texture_filter_anisotropic")===!0){const H=e.get("EXT_texture_filter_anisotropic");a=r.getParameter(H.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else a=0;return a}function u(H){return!(H!==Tn&&n.convert(H)!==r.getParameter(r.IMPLEMENTATION_COLOR_READ_FORMAT))}function h(H){const q=H===Cr&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(H!==Un&&n.convert(H)!==r.getParameter(r.IMPLEMENTATION_COLOR_READ_TYPE)&&H!==qn&&!q)}function p(H){if(H==="highp"){if(r.getShaderPrecisionFormat(r.VERTEX_SHADER,r.HIGH_FLOAT).precision>0&&r.getShaderPrecisionFormat(r.FRAGMENT_SHADER,r.HIGH_FLOAT).precision>0)return"highp";H="mediump"}return H==="mediump"&&r.getShaderPrecisionFormat(r.VERTEX_SHADER,r.MEDIUM_FLOAT).precision>0&&r.getShaderPrecisionFormat(r.FRAGMENT_SHADER,r.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let f=t.precision!==void 0?t.precision:"highp";const g=p(f);g!==f&&(console.warn("THREE.WebGLRenderer:",f,"not supported, using",g,"instead."),f=g);const v=t.logarithmicDepthBuffer===!0,x=t.reversedDepthBuffer===!0&&e.has("EXT_clip_control"),y=r.getParameter(r.MAX_TEXTURE_IMAGE_UNITS),R=r.getParameter(r.MAX_VERTEX_TEXTURE_IMAGE_UNITS),C=r.getParameter(r.MAX_TEXTURE_SIZE),E=r.getParameter(r.MAX_CUBE_MAP_TEXTURE_SIZE),m=r.getParameter(r.MAX_VERTEX_ATTRIBS),O=r.getParameter(r.MAX_VERTEX_UNIFORM_VECTORS),U=r.getParameter(r.MAX_VARYING_VECTORS),L=r.getParameter(r.MAX_FRAGMENT_UNIFORM_VECTORS),B=R>0,D=r.getParameter(r.MAX_SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:o,getMaxPrecision:p,textureFormatReadable:u,textureTypeReadable:h,precision:f,logarithmicDepthBuffer:v,reversedDepthBuffer:x,maxTextures:y,maxVertexTextures:R,maxTextureSize:C,maxCubemapSize:E,maxAttributes:m,maxVertexUniforms:O,maxVaryings:U,maxFragmentUniforms:L,vertexTextures:B,maxSamples:D}}function fx(r){const e=this;let t=null,n=0,a=!1,o=!1;const u=new ri,h=new it,p={value:null,needsUpdate:!1};this.uniform=p,this.numPlanes=0,this.numIntersection=0,this.init=function(v,x){const y=v.length!==0||x||n!==0||a;return a=x,n=v.length,y},this.beginShadows=function(){o=!0,g(null)},this.endShadows=function(){o=!1},this.setGlobalState=function(v,x){t=g(v,x,0)},this.setState=function(v,x,y){const R=v.clippingPlanes,C=v.clipIntersection,E=v.clipShadows,m=r.get(v);if(!a||R===null||R.length===0||o&&!E)o?g(null):f();else{const O=o?0:n,U=O*4;let L=m.clippingState||null;p.value=L,L=g(R,x,U,y);for(let B=0;B!==U;++B)L[B]=t[B];m.clippingState=L,this.numIntersection=C?this.numPlanes:0,this.numPlanes+=O}};function f(){p.value!==t&&(p.value=t,p.needsUpdate=n>0),e.numPlanes=n,e.numIntersection=0}function g(v,x,y,R){const C=v!==null?v.length:0;let E=null;if(C!==0){if(E=p.value,R!==!0||E===null){const m=y+C*4,O=x.matrixWorldInverse;h.getNormalMatrix(O),(E===null||E.length<m)&&(E=new Float32Array(m));for(let U=0,L=y;U!==C;++U,L+=4)u.copy(v[U]).applyMatrix4(O,h),u.normal.toArray(E,L),E[L+3]=u.constant}p.value=E,p.needsUpdate=!0}return e.numPlanes=C,e.numIntersection=0,E}}function px(r){let e=new WeakMap;function t(u,h){return h===qa?u.mapping=nr:h===Ya&&(u.mapping=ir),u}function n(u){if(u&&u.isTexture){const h=u.mapping;if(h===qa||h===Ya)if(e.has(u)){const p=e.get(u).texture;return t(p,u.mapping)}else{const p=u.image;if(p&&p.height>0){const f=new dg(p.height);return f.fromEquirectangularTexture(r,u),e.set(u,f),u.addEventListener("dispose",a),t(f.texture,u.mapping)}else return null}}return u}function a(u){const h=u.target;h.removeEventListener("dispose",a);const p=e.get(h);p!==void 0&&(e.delete(h),p.dispose())}function o(){e=new WeakMap}return{get:n,dispose:o}}const Zi=4,fc=[.125,.215,.35,.446,.526,.582],Ai=20,La=new vu,pc=new ft;let Fa=null,Ia=0,Ua=0,Na=!1;const wi=(1+Math.sqrt(5))/2,qi=1/wi,mc=[new Y(-wi,qi,0),new Y(wi,qi,0),new Y(-qi,0,wi),new Y(qi,0,wi),new Y(0,wi,-qi),new Y(0,wi,qi),new Y(-1,1,-1),new Y(1,1,-1),new Y(-1,1,1),new Y(1,1,1)],mx=new Y;class _c{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._lodPlanes=[],this._sizeLods=[],this._sigmas=[],this._blurMaterial=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._compileMaterial(this._blurMaterial)}fromScene(e,t=0,n=.1,a=100,o={}){const{size:u=256,position:h=mx}=o;Fa=this._renderer.getRenderTarget(),Ia=this._renderer.getActiveCubeFace(),Ua=this._renderer.getActiveMipmapLevel(),Na=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(u);const p=this._allocateTargets();return p.depthBuffer=!0,this._sceneToCubeUV(e,n,a,p,h),t>0&&this._blur(p,0,0,t),this._applyPMREM(p),this._cleanup(p),p}fromEquirectangular(e,t=null){return this._fromTexture(e,t)}fromCubemap(e,t=null){return this._fromTexture(e,t)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=xc(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=vc(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose()}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodPlanes.length;e++)this._lodPlanes[e].dispose()}_cleanup(e){this._renderer.setRenderTarget(Fa,Ia,Ua),this._renderer.xr.enabled=Na,e.scissorTest=!1,ys(e,0,0,e.width,e.height)}_fromTexture(e,t){e.mapping===nr||e.mapping===ir?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),Fa=this._renderer.getRenderTarget(),Ia=this._renderer.getActiveCubeFace(),Ua=this._renderer.getActiveMipmapLevel(),Na=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const n=t||this._allocateTargets();return this._textureToCubeUV(e,n),this._applyPMREM(n),this._cleanup(n),n}_allocateTargets(){const e=3*Math.max(this._cubeSize,112),t=4*this._cubeSize,n={magFilter:Ln,minFilter:Ln,generateMipmaps:!1,type:Cr,format:Tn,colorSpace:rr,depthBuffer:!1},a=gc(e,t,n);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==t){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=gc(e,t,n);const{_lodMax:o}=this;({sizeLods:this._sizeLods,lodPlanes:this._lodPlanes,sigmas:this._sigmas}=_x(o)),this._blurMaterial=gx(o,e,t)}return a}_compileMaterial(e){const t=new _n(this._lodPlanes[0],e);this._renderer.compile(t,La)}_sceneToCubeUV(e,t,n,a,o){const p=new mn(90,1,t,n),f=[1,-1,1,1,1,1],g=[1,1,1,-1,-1,-1],v=this._renderer,x=v.autoClear,y=v.toneMapping;v.getClearColor(pc),v.toneMapping=oi,v.autoClear=!1,v.state.buffers.depth.getReversed()&&(v.setRenderTarget(a),v.clearDepth(),v.setRenderTarget(null));const C=new Ns({name:"PMREM.Background",side:cn,depthWrite:!1,depthTest:!1}),E=new _n(new Fr,C);let m=!1;const O=e.background;O?O.isColor&&(C.color.copy(O),e.background=null,m=!0):(C.color.copy(pc),m=!0);for(let U=0;U<6;U++){const L=U%3;L===0?(p.up.set(0,f[U],0),p.position.set(o.x,o.y,o.z),p.lookAt(o.x+g[U],o.y,o.z)):L===1?(p.up.set(0,0,f[U]),p.position.set(o.x,o.y,o.z),p.lookAt(o.x,o.y+g[U],o.z)):(p.up.set(0,f[U],0),p.position.set(o.x,o.y,o.z),p.lookAt(o.x,o.y,o.z+g[U]));const B=this._cubeSize;ys(a,L*B,U>2?B:0,B,B),v.setRenderTarget(a),m&&v.render(E,p),v.render(e,p)}E.geometry.dispose(),E.material.dispose(),v.toneMapping=y,v.autoClear=x,e.background=O}_textureToCubeUV(e,t){const n=this._renderer,a=e.mapping===nr||e.mapping===ir;a?(this._cubemapMaterial===null&&(this._cubemapMaterial=xc()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=vc());const o=a?this._cubemapMaterial:this._equirectMaterial,u=new _n(this._lodPlanes[0],o),h=o.uniforms;h.envMap.value=e;const p=this._cubeSize;ys(t,0,0,3*p,2*p),n.setRenderTarget(t),n.render(u,La)}_applyPMREM(e){const t=this._renderer,n=t.autoClear;t.autoClear=!1;const a=this._lodPlanes.length;for(let o=1;o<a;o++){const u=Math.sqrt(this._sigmas[o]*this._sigmas[o]-this._sigmas[o-1]*this._sigmas[o-1]),h=mc[(a-o-1)%mc.length];this._blur(e,o-1,o,u,h)}t.autoClear=n}_blur(e,t,n,a,o){const u=this._pingPongRenderTarget;this._halfBlur(e,u,t,n,a,"latitudinal",o),this._halfBlur(u,e,n,n,a,"longitudinal",o)}_halfBlur(e,t,n,a,o,u,h){const p=this._renderer,f=this._blurMaterial;u!=="latitudinal"&&u!=="longitudinal"&&console.error("blur direction must be either latitudinal or longitudinal!");const g=3,v=new _n(this._lodPlanes[a],f),x=f.uniforms,y=this._sizeLods[n]-1,R=isFinite(o)?Math.PI/(2*y):2*Math.PI/(2*Ai-1),C=o/R,E=isFinite(o)?1+Math.floor(g*C):Ai;E>Ai&&console.warn(`sigmaRadians, ${o}, is too large and will clip, as it requested ${E} samples when the maximum is set to ${Ai}`);const m=[];let O=0;for(let H=0;H<Ai;++H){const q=H/C,P=Math.exp(-q*q/2);m.push(P),H===0?O+=P:H<E&&(O+=2*P)}for(let H=0;H<m.length;H++)m[H]=m[H]/O;x.envMap.value=e.texture,x.samples.value=E,x.weights.value=m,x.latitudinal.value=u==="latitudinal",h&&(x.poleAxis.value=h);const{_lodMax:U}=this;x.dTheta.value=R,x.mipInt.value=U-n;const L=this._sizeLods[a],B=3*L*(a>U-Zi?a-U+Zi:0),D=4*(this._cubeSize-L);ys(t,B,D,3*L,2*L),p.setRenderTarget(t),p.render(v,La)}}function _x(r){const e=[],t=[],n=[];let a=r;const o=r-Zi+1+fc.length;for(let u=0;u<o;u++){const h=Math.pow(2,a);t.push(h);let p=1/h;u>r-Zi?p=fc[u-r+Zi-1]:u===0&&(p=0),n.push(p);const f=1/(h-2),g=-f,v=1+f,x=[g,g,v,g,v,v,g,g,v,v,g,v],y=6,R=6,C=3,E=2,m=1,O=new Float32Array(C*R*y),U=new Float32Array(E*R*y),L=new Float32Array(m*R*y);for(let D=0;D<y;D++){const H=D%3*2/3-1,q=D>2?0:-1,P=[H,q,0,H+2/3,q,0,H+2/3,q+1,0,H,q,0,H+2/3,q+1,0,H,q+1,0];O.set(P,C*R*D),U.set(x,E*R*D);const T=[D,D,D,D,D,D];L.set(T,m*R*D)}const B=new hi;B.setAttribute("position",new bn(O,C)),B.setAttribute("uv",new bn(U,E)),B.setAttribute("faceIndex",new bn(L,m)),e.push(B),a>Zi&&a--}return{lodPlanes:e,sizeLods:t,sigmas:n}}function gc(r,e,t){const n=new Li(r,e,t);return n.texture.mapping=Bs,n.texture.name="PMREM.cubeUv",n.scissorTest=!0,n}function ys(r,e,t,n,a){r.viewport.set(e,t,n,a),r.scissor.set(e,t,n,a)}function gx(r,e,t){const n=new Float32Array(Ai),a=new Y(0,1,0);return new ui({name:"SphericalGaussianBlur",defines:{n:Ai,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/t,CUBEUV_MAX_MIP:`${r}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:n},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:a}},vertexShader:Ho(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:ai,depthTest:!1,depthWrite:!1})}function vc(){return new ui({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:Ho(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:ai,depthTest:!1,depthWrite:!1})}function xc(){return new ui({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:Ho(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:ai,depthTest:!1,depthWrite:!1})}function Ho(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}function vx(r){let e=new WeakMap,t=null;function n(h){if(h&&h.isTexture){const p=h.mapping,f=p===qa||p===Ya,g=p===nr||p===ir;if(f||g){let v=e.get(h);const x=v!==void 0?v.texture.pmremVersion:0;if(h.isRenderTargetTexture&&h.pmremVersion!==x)return t===null&&(t=new _c(r)),v=f?t.fromEquirectangular(h,v):t.fromCubemap(h,v),v.texture.pmremVersion=h.pmremVersion,e.set(h,v),v.texture;if(v!==void 0)return v.texture;{const y=h.image;return f&&y&&y.height>0||g&&y&&a(y)?(t===null&&(t=new _c(r)),v=f?t.fromEquirectangular(h):t.fromCubemap(h),v.texture.pmremVersion=h.pmremVersion,e.set(h,v),h.addEventListener("dispose",o),v.texture):null}}}return h}function a(h){let p=0;const f=6;for(let g=0;g<f;g++)h[g]!==void 0&&p++;return p===f}function o(h){const p=h.target;p.removeEventListener("dispose",o);const f=e.get(p);f!==void 0&&(e.delete(p),f.dispose())}function u(){e=new WeakMap,t!==null&&(t.dispose(),t=null)}return{get:n,dispose:u}}function xx(r){const e={};function t(n){if(e[n]!==void 0)return e[n];let a;switch(n){case"WEBGL_depth_texture":a=r.getExtension("WEBGL_depth_texture")||r.getExtension("MOZ_WEBGL_depth_texture")||r.getExtension("WEBKIT_WEBGL_depth_texture");break;case"EXT_texture_filter_anisotropic":a=r.getExtension("EXT_texture_filter_anisotropic")||r.getExtension("MOZ_EXT_texture_filter_anisotropic")||r.getExtension("WEBKIT_EXT_texture_filter_anisotropic");break;case"WEBGL_compressed_texture_s3tc":a=r.getExtension("WEBGL_compressed_texture_s3tc")||r.getExtension("MOZ_WEBGL_compressed_texture_s3tc")||r.getExtension("WEBKIT_WEBGL_compressed_texture_s3tc");break;case"WEBGL_compressed_texture_pvrtc":a=r.getExtension("WEBGL_compressed_texture_pvrtc")||r.getExtension("WEBKIT_WEBGL_compressed_texture_pvrtc");break;default:a=r.getExtension(n)}return e[n]=a,a}return{has:function(n){return t(n)!==null},init:function(){t("EXT_color_buffer_float"),t("WEBGL_clip_cull_distance"),t("OES_texture_float_linear"),t("EXT_color_buffer_half_float"),t("WEBGL_multisampled_render_to_texture"),t("WEBGL_render_shared_exponent")},get:function(n){const a=t(n);return a===null&&Tr("THREE.WebGLRenderer: "+n+" extension not supported."),a}}}function Ex(r,e,t,n){const a={},o=new WeakMap;function u(v){const x=v.target;x.index!==null&&e.remove(x.index);for(const R in x.attributes)e.remove(x.attributes[R]);x.removeEventListener("dispose",u),delete a[x.id];const y=o.get(x);y&&(e.remove(y),o.delete(x)),n.releaseStatesOfGeometry(x),x.isInstancedBufferGeometry===!0&&delete x._maxInstanceCount,t.memory.geometries--}function h(v,x){return a[x.id]===!0||(x.addEventListener("dispose",u),a[x.id]=!0,t.memory.geometries++),x}function p(v){const x=v.attributes;for(const y in x)e.update(x[y],r.ARRAY_BUFFER)}function f(v){const x=[],y=v.index,R=v.attributes.position;let C=0;if(y!==null){const O=y.array;C=y.version;for(let U=0,L=O.length;U<L;U+=3){const B=O[U+0],D=O[U+1],H=O[U+2];x.push(B,D,D,H,H,B)}}else if(R!==void 0){const O=R.array;C=R.version;for(let U=0,L=O.length/3-1;U<L;U+=3){const B=U+0,D=U+1,H=U+2;x.push(B,D,D,H,H,B)}}else return;const E=new(su(x)?hu:uu)(x,1);E.version=C;const m=o.get(v);m&&e.remove(m),o.set(v,E)}function g(v){const x=o.get(v);if(x){const y=v.index;y!==null&&x.version<y.version&&f(v)}else f(v);return o.get(v)}return{get:h,update:p,getWireframeAttribute:g}}function Sx(r,e,t){let n;function a(x){n=x}let o,u;function h(x){o=x.type,u=x.bytesPerElement}function p(x,y){r.drawElements(n,y,o,x*u),t.update(y,n,1)}function f(x,y,R){R!==0&&(r.drawElementsInstanced(n,y,o,x*u,R),t.update(y,n,R))}function g(x,y,R){if(R===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(n,y,0,o,x,0,R);let E=0;for(let m=0;m<R;m++)E+=y[m];t.update(E,n,1)}function v(x,y,R,C){if(R===0)return;const E=e.get("WEBGL_multi_draw");if(E===null)for(let m=0;m<x.length;m++)f(x[m]/u,y[m],C[m]);else{E.multiDrawElementsInstancedWEBGL(n,y,0,o,x,0,C,0,R);let m=0;for(let O=0;O<R;O++)m+=y[O]*C[O];t.update(m,n,1)}}this.setMode=a,this.setIndex=h,this.render=p,this.renderInstances=f,this.renderMultiDraw=g,this.renderMultiDrawInstances=v}function yx(r){const e={geometries:0,textures:0},t={frame:0,calls:0,triangles:0,points:0,lines:0};function n(o,u,h){switch(t.calls++,u){case r.TRIANGLES:t.triangles+=h*(o/3);break;case r.LINES:t.lines+=h*(o/2);break;case r.LINE_STRIP:t.lines+=h*(o-1);break;case r.LINE_LOOP:t.lines+=h*o;break;case r.POINTS:t.points+=h*o;break;default:console.error("THREE.WebGLInfo: Unknown draw mode:",u);break}}function a(){t.calls=0,t.triangles=0,t.points=0,t.lines=0}return{memory:e,render:t,programs:null,autoReset:!0,reset:a,update:n}}function Mx(r,e,t){const n=new WeakMap,a=new It;function o(u,h,p){const f=u.morphTargetInfluences,g=h.morphAttributes.position||h.morphAttributes.normal||h.morphAttributes.color,v=g!==void 0?g.length:0;let x=n.get(h);if(x===void 0||x.count!==v){let P=function(){H.dispose(),n.delete(h),h.removeEventListener("dispose",P)};x!==void 0&&x.texture.dispose();const y=h.morphAttributes.position!==void 0,R=h.morphAttributes.normal!==void 0,C=h.morphAttributes.color!==void 0,E=h.morphAttributes.position||[],m=h.morphAttributes.normal||[],O=h.morphAttributes.color||[];let U=0;y===!0&&(U=1),R===!0&&(U=2),C===!0&&(U=3);let L=h.attributes.position.count*U,B=1;L>e.maxTextureSize&&(B=Math.ceil(L/e.maxTextureSize),L=e.maxTextureSize);const D=new Float32Array(L*B*4*v),H=new au(D,L,B,v);H.type=qn,H.needsUpdate=!0;const q=U*4;for(let T=0;T<v;T++){const z=E[T],K=m[T],te=O[T],Q=L*B*4*T;for(let ue=0;ue<z.count;ue++){const se=ue*q;y===!0&&(a.fromBufferAttribute(z,ue),D[Q+se+0]=a.x,D[Q+se+1]=a.y,D[Q+se+2]=a.z,D[Q+se+3]=0),R===!0&&(a.fromBufferAttribute(K,ue),D[Q+se+4]=a.x,D[Q+se+5]=a.y,D[Q+se+6]=a.z,D[Q+se+7]=0),C===!0&&(a.fromBufferAttribute(te,ue),D[Q+se+8]=a.x,D[Q+se+9]=a.y,D[Q+se+10]=a.z,D[Q+se+11]=te.itemSize===4?a.w:1)}}x={count:v,texture:H,size:new nt(L,B)},n.set(h,x),h.addEventListener("dispose",P)}if(u.isInstancedMesh===!0&&u.morphTexture!==null)p.getUniforms().setValue(r,"morphTexture",u.morphTexture,t);else{let y=0;for(let C=0;C<f.length;C++)y+=f[C];const R=h.morphTargetsRelative?1:1-y;p.getUniforms().setValue(r,"morphTargetBaseInfluence",R),p.getUniforms().setValue(r,"morphTargetInfluences",f)}p.getUniforms().setValue(r,"morphTargetsTexture",x.texture,t),p.getUniforms().setValue(r,"morphTargetsTextureSize",x.size)}return{update:o}}function Tx(r,e,t,n){let a=new WeakMap;function o(p){const f=n.render.frame,g=p.geometry,v=e.get(p,g);if(a.get(v)!==f&&(e.update(v),a.set(v,f)),p.isInstancedMesh&&(p.hasEventListener("dispose",h)===!1&&p.addEventListener("dispose",h),a.get(p)!==f&&(t.update(p.instanceMatrix,r.ARRAY_BUFFER),p.instanceColor!==null&&t.update(p.instanceColor,r.ARRAY_BUFFER),a.set(p,f))),p.isSkinnedMesh){const x=p.skeleton;a.get(x)!==f&&(x.update(),a.set(x,f))}return v}function u(){a=new WeakMap}function h(p){const f=p.target;f.removeEventListener("dispose",h),t.remove(f.instanceMatrix),f.instanceColor!==null&&t.remove(f.instanceColor)}return{update:o,dispose:u}}const Eu=new sn,Ec=new mu(1,1),Su=new au,yu=new Y_,Mu=new pu,Sc=[],yc=[],Mc=new Float32Array(16),Tc=new Float32Array(9),wc=new Float32Array(4);function or(r,e,t){const n=r[0];if(n<=0||n>0)return r;const a=e*t;let o=Sc[a];if(o===void 0&&(o=new Float32Array(a),Sc[a]=o),e!==0){n.toArray(o,0);for(let u=1,h=0;u!==e;++u)h+=t,r[u].toArray(o,h)}return o}function Wt(r,e){if(r.length!==e.length)return!1;for(let t=0,n=r.length;t<n;t++)if(r[t]!==e[t])return!1;return!0}function Xt(r,e){for(let t=0,n=e.length;t<n;t++)r[t]=e[t]}function zs(r,e){let t=yc[e];t===void 0&&(t=new Int32Array(e),yc[e]=t);for(let n=0;n!==e;++n)t[n]=r.allocateTextureUnit();return t}function wx(r,e){const t=this.cache;t[0]!==e&&(r.uniform1f(this.addr,e),t[0]=e)}function bx(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(r.uniform2f(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(Wt(t,e))return;r.uniform2fv(this.addr,e),Xt(t,e)}}function Ax(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(r.uniform3f(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else if(e.r!==void 0)(t[0]!==e.r||t[1]!==e.g||t[2]!==e.b)&&(r.uniform3f(this.addr,e.r,e.g,e.b),t[0]=e.r,t[1]=e.g,t[2]=e.b);else{if(Wt(t,e))return;r.uniform3fv(this.addr,e),Xt(t,e)}}function Rx(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(r.uniform4f(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(Wt(t,e))return;r.uniform4fv(this.addr,e),Xt(t,e)}}function Cx(r,e){const t=this.cache,n=e.elements;if(n===void 0){if(Wt(t,e))return;r.uniformMatrix2fv(this.addr,!1,e),Xt(t,e)}else{if(Wt(t,n))return;wc.set(n),r.uniformMatrix2fv(this.addr,!1,wc),Xt(t,n)}}function Px(r,e){const t=this.cache,n=e.elements;if(n===void 0){if(Wt(t,e))return;r.uniformMatrix3fv(this.addr,!1,e),Xt(t,e)}else{if(Wt(t,n))return;Tc.set(n),r.uniformMatrix3fv(this.addr,!1,Tc),Xt(t,n)}}function Dx(r,e){const t=this.cache,n=e.elements;if(n===void 0){if(Wt(t,e))return;r.uniformMatrix4fv(this.addr,!1,e),Xt(t,e)}else{if(Wt(t,n))return;Mc.set(n),r.uniformMatrix4fv(this.addr,!1,Mc),Xt(t,n)}}function Lx(r,e){const t=this.cache;t[0]!==e&&(r.uniform1i(this.addr,e),t[0]=e)}function Fx(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(r.uniform2i(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(Wt(t,e))return;r.uniform2iv(this.addr,e),Xt(t,e)}}function Ix(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(r.uniform3i(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(Wt(t,e))return;r.uniform3iv(this.addr,e),Xt(t,e)}}function Ux(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(r.uniform4i(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(Wt(t,e))return;r.uniform4iv(this.addr,e),Xt(t,e)}}function Nx(r,e){const t=this.cache;t[0]!==e&&(r.uniform1ui(this.addr,e),t[0]=e)}function Ox(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(r.uniform2ui(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(Wt(t,e))return;r.uniform2uiv(this.addr,e),Xt(t,e)}}function kx(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(r.uniform3ui(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(Wt(t,e))return;r.uniform3uiv(this.addr,e),Xt(t,e)}}function Bx(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(r.uniform4ui(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(Wt(t,e))return;r.uniform4uiv(this.addr,e),Xt(t,e)}}function zx(r,e,t){const n=this.cache,a=t.allocateTextureUnit();n[0]!==a&&(r.uniform1i(this.addr,a),n[0]=a);let o;this.type===r.SAMPLER_2D_SHADOW?(Ec.compareFunction=ru,o=Ec):o=Eu,t.setTexture2D(e||o,a)}function Hx(r,e,t){const n=this.cache,a=t.allocateTextureUnit();n[0]!==a&&(r.uniform1i(this.addr,a),n[0]=a),t.setTexture3D(e||yu,a)}function Vx(r,e,t){const n=this.cache,a=t.allocateTextureUnit();n[0]!==a&&(r.uniform1i(this.addr,a),n[0]=a),t.setTextureCube(e||Mu,a)}function Gx(r,e,t){const n=this.cache,a=t.allocateTextureUnit();n[0]!==a&&(r.uniform1i(this.addr,a),n[0]=a),t.setTexture2DArray(e||Su,a)}function Wx(r){switch(r){case 5126:return wx;case 35664:return bx;case 35665:return Ax;case 35666:return Rx;case 35674:return Cx;case 35675:return Px;case 35676:return Dx;case 5124:case 35670:return Lx;case 35667:case 35671:return Fx;case 35668:case 35672:return Ix;case 35669:case 35673:return Ux;case 5125:return Nx;case 36294:return Ox;case 36295:return kx;case 36296:return Bx;case 35678:case 36198:case 36298:case 36306:case 35682:return zx;case 35679:case 36299:case 36307:return Hx;case 35680:case 36300:case 36308:case 36293:return Vx;case 36289:case 36303:case 36311:case 36292:return Gx}}function Xx(r,e){r.uniform1fv(this.addr,e)}function $x(r,e){const t=or(e,this.size,2);r.uniform2fv(this.addr,t)}function jx(r,e){const t=or(e,this.size,3);r.uniform3fv(this.addr,t)}function qx(r,e){const t=or(e,this.size,4);r.uniform4fv(this.addr,t)}function Yx(r,e){const t=or(e,this.size,4);r.uniformMatrix2fv(this.addr,!1,t)}function Kx(r,e){const t=or(e,this.size,9);r.uniformMatrix3fv(this.addr,!1,t)}function Zx(r,e){const t=or(e,this.size,16);r.uniformMatrix4fv(this.addr,!1,t)}function Jx(r,e){r.uniform1iv(this.addr,e)}function Qx(r,e){r.uniform2iv(this.addr,e)}function eE(r,e){r.uniform3iv(this.addr,e)}function tE(r,e){r.uniform4iv(this.addr,e)}function nE(r,e){r.uniform1uiv(this.addr,e)}function iE(r,e){r.uniform2uiv(this.addr,e)}function rE(r,e){r.uniform3uiv(this.addr,e)}function sE(r,e){r.uniform4uiv(this.addr,e)}function aE(r,e,t){const n=this.cache,a=e.length,o=zs(t,a);Wt(n,o)||(r.uniform1iv(this.addr,o),Xt(n,o));for(let u=0;u!==a;++u)t.setTexture2D(e[u]||Eu,o[u])}function oE(r,e,t){const n=this.cache,a=e.length,o=zs(t,a);Wt(n,o)||(r.uniform1iv(this.addr,o),Xt(n,o));for(let u=0;u!==a;++u)t.setTexture3D(e[u]||yu,o[u])}function lE(r,e,t){const n=this.cache,a=e.length,o=zs(t,a);Wt(n,o)||(r.uniform1iv(this.addr,o),Xt(n,o));for(let u=0;u!==a;++u)t.setTextureCube(e[u]||Mu,o[u])}function cE(r,e,t){const n=this.cache,a=e.length,o=zs(t,a);Wt(n,o)||(r.uniform1iv(this.addr,o),Xt(n,o));for(let u=0;u!==a;++u)t.setTexture2DArray(e[u]||Su,o[u])}function uE(r){switch(r){case 5126:return Xx;case 35664:return $x;case 35665:return jx;case 35666:return qx;case 35674:return Yx;case 35675:return Kx;case 35676:return Zx;case 5124:case 35670:return Jx;case 35667:case 35671:return Qx;case 35668:case 35672:return eE;case 35669:case 35673:return tE;case 5125:return nE;case 36294:return iE;case 36295:return rE;case 36296:return sE;case 35678:case 36198:case 36298:case 36306:case 35682:return aE;case 35679:case 36299:case 36307:return oE;case 35680:case 36300:case 36308:case 36293:return lE;case 36289:case 36303:case 36311:case 36292:return cE}}class hE{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.setValue=Wx(t.type)}}class dE{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.size=t.size,this.setValue=uE(t.type)}}class fE{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,t,n){const a=this.seq;for(let o=0,u=a.length;o!==u;++o){const h=a[o];h.setValue(e,t[h.id],n)}}}const Oa=/(\w+)(\])?(\[|\.)?/g;function bc(r,e){r.seq.push(e),r.map[e.id]=e}function pE(r,e,t){const n=r.name,a=n.length;for(Oa.lastIndex=0;;){const o=Oa.exec(n),u=Oa.lastIndex;let h=o[1];const p=o[2]==="]",f=o[3];if(p&&(h=h|0),f===void 0||f==="["&&u+2===a){bc(t,f===void 0?new hE(h,r,e):new dE(h,r,e));break}else{let v=t.map[h];v===void 0&&(v=new fE(h),bc(t,v)),t=v}}}class Ps{constructor(e,t){this.seq=[],this.map={};const n=e.getProgramParameter(t,e.ACTIVE_UNIFORMS);for(let a=0;a<n;++a){const o=e.getActiveUniform(t,a),u=e.getUniformLocation(t,o.name);pE(o,u,this)}}setValue(e,t,n,a){const o=this.map[t];o!==void 0&&o.setValue(e,n,a)}setOptional(e,t,n){const a=t[n];a!==void 0&&this.setValue(e,n,a)}static upload(e,t,n,a){for(let o=0,u=t.length;o!==u;++o){const h=t[o],p=n[h.id];p.needsUpdate!==!1&&h.setValue(e,p.value,a)}}static seqWithValue(e,t){const n=[];for(let a=0,o=e.length;a!==o;++a){const u=e[a];u.id in t&&n.push(u)}return n}}function Ac(r,e,t){const n=r.createShader(e);return r.shaderSource(n,t),r.compileShader(n),n}const mE=37297;let _E=0;function gE(r,e){const t=r.split(`
`),n=[],a=Math.max(e-6,0),o=Math.min(e+6,t.length);for(let u=a;u<o;u++){const h=u+1;n.push(`${h===e?">":" "} ${h}: ${t[u]}`)}return n.join(`
`)}const Rc=new it;function vE(r){gt._getMatrix(Rc,gt.workingColorSpace,r);const e=`mat3( ${Rc.elements.map(t=>t.toFixed(4))} )`;switch(gt.getTransfer(r)){case Fs:return[e,"LinearTransferOETF"];case Tt:return[e,"sRGBTransferOETF"];default:return console.warn("THREE.WebGLProgram: Unsupported color space: ",r),[e,"LinearTransferOETF"]}}function Cc(r,e,t){const n=r.getShaderParameter(e,r.COMPILE_STATUS),o=(r.getShaderInfoLog(e)||"").trim();if(n&&o==="")return"";const u=/ERROR: 0:(\d+)/.exec(o);if(u){const h=parseInt(u[1]);return t.toUpperCase()+`

`+o+`

`+gE(r.getShaderSource(e),h)}else return o}function xE(r,e){const t=vE(e);return[`vec4 ${r}( vec4 value ) {`,`	return ${t[1]}( vec4( value.rgb * ${t[0]}, value.a ) );`,"}"].join(`
`)}function EE(r,e){let t;switch(e){case y_:t="Linear";break;case M_:t="Reinhard";break;case T_:t="Cineon";break;case w_:t="ACESFilmic";break;case A_:t="AgX";break;case R_:t="Neutral";break;case b_:t="Custom";break;default:console.warn("THREE.WebGLProgram: Unsupported toneMapping:",e),t="Linear"}return"vec3 "+r+"( vec3 color ) { return "+t+"ToneMapping( color ); }"}const Ms=new Y;function SE(){gt.getLuminanceCoefficients(Ms);const r=Ms.x.toFixed(4),e=Ms.y.toFixed(4),t=Ms.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${r}, ${e}, ${t} );`,"	return dot( weights, rgb );","}"].join(`
`)}function yE(r){return[r.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",r.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(vr).join(`
`)}function ME(r){const e=[];for(const t in r){const n=r[t];n!==!1&&e.push("#define "+t+" "+n)}return e.join(`
`)}function TE(r,e){const t={},n=r.getProgramParameter(e,r.ACTIVE_ATTRIBUTES);for(let a=0;a<n;a++){const o=r.getActiveAttrib(e,a),u=o.name;let h=1;o.type===r.FLOAT_MAT2&&(h=2),o.type===r.FLOAT_MAT3&&(h=3),o.type===r.FLOAT_MAT4&&(h=4),t[u]={type:o.type,location:r.getAttribLocation(e,u),locationSize:h}}return t}function vr(r){return r!==""}function Pc(r,e){const t=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return r.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,t).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function Dc(r,e){return r.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}const wE=/^[ \t]*#include +<([\w\d./]+)>/gm;function Ao(r){return r.replace(wE,AE)}const bE=new Map;function AE(r,e){let t=at[e];if(t===void 0){const n=bE.get(e);if(n!==void 0)t=at[n],console.warn('THREE.WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,n);else throw new Error("Can not resolve #include <"+e+">")}return Ao(t)}const RE=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function Lc(r){return r.replace(RE,CE)}function CE(r,e,t,n){let a="";for(let o=parseInt(e);o<parseInt(t);o++)a+=n.replace(/\[\s*i\s*\]/g,"[ "+o+" ]").replace(/UNROLLED_LOOP_INDEX/g,o);return a}function Fc(r){let e=`precision ${r.precision} float;
	precision ${r.precision} int;
	precision ${r.precision} sampler2D;
	precision ${r.precision} samplerCube;
	precision ${r.precision} sampler3D;
	precision ${r.precision} sampler2DArray;
	precision ${r.precision} sampler2DShadow;
	precision ${r.precision} samplerCubeShadow;
	precision ${r.precision} sampler2DArrayShadow;
	precision ${r.precision} isampler2D;
	precision ${r.precision} isampler3D;
	precision ${r.precision} isamplerCube;
	precision ${r.precision} isampler2DArray;
	precision ${r.precision} usampler2D;
	precision ${r.precision} usampler3D;
	precision ${r.precision} usamplerCube;
	precision ${r.precision} usampler2DArray;
	`;return r.precision==="highp"?e+=`
#define HIGH_PRECISION`:r.precision==="mediump"?e+=`
#define MEDIUM_PRECISION`:r.precision==="lowp"&&(e+=`
#define LOW_PRECISION`),e}function PE(r){let e="SHADOWMAP_TYPE_BASIC";return r.shadowMapType===$c?e="SHADOWMAP_TYPE_PCF":r.shadowMapType===t_?e="SHADOWMAP_TYPE_PCF_SOFT":r.shadowMapType===$n&&(e="SHADOWMAP_TYPE_VSM"),e}function DE(r){let e="ENVMAP_TYPE_CUBE";if(r.envMap)switch(r.envMapMode){case nr:case ir:e="ENVMAP_TYPE_CUBE";break;case Bs:e="ENVMAP_TYPE_CUBE_UV";break}return e}function LE(r){let e="ENVMAP_MODE_REFLECTION";if(r.envMap)switch(r.envMapMode){case ir:e="ENVMAP_MODE_REFRACTION";break}return e}function FE(r){let e="ENVMAP_BLENDING_NONE";if(r.envMap)switch(r.combine){case jc:e="ENVMAP_BLENDING_MULTIPLY";break;case E_:e="ENVMAP_BLENDING_MIX";break;case S_:e="ENVMAP_BLENDING_ADD";break}return e}function IE(r){const e=r.envMapCubeUVHeight;if(e===null)return null;const t=Math.log2(e)-2,n=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,t),112)),texelHeight:n,maxMip:t}}function UE(r,e,t,n){const a=r.getContext(),o=t.defines;let u=t.vertexShader,h=t.fragmentShader;const p=PE(t),f=DE(t),g=LE(t),v=FE(t),x=IE(t),y=yE(t),R=ME(o),C=a.createProgram();let E,m,O=t.glslVersion?"#version "+t.glslVersion+`
`:"";t.isRawShaderMaterial?(E=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,R].filter(vr).join(`
`),E.length>0&&(E+=`
`),m=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,R].filter(vr).join(`
`),m.length>0&&(m+=`
`)):(E=[Fc(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,R,t.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",t.batching?"#define USE_BATCHING":"",t.batchingColor?"#define USE_BATCHING_COLOR":"",t.instancing?"#define USE_INSTANCING":"",t.instancingColor?"#define USE_INSTANCING_COLOR":"",t.instancingMorph?"#define USE_INSTANCING_MORPH":"",t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.map?"#define USE_MAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+g:"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.displacementMap?"#define USE_DISPLACEMENTMAP":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.mapUv?"#define MAP_UV "+t.mapUv:"",t.alphaMapUv?"#define ALPHAMAP_UV "+t.alphaMapUv:"",t.lightMapUv?"#define LIGHTMAP_UV "+t.lightMapUv:"",t.aoMapUv?"#define AOMAP_UV "+t.aoMapUv:"",t.emissiveMapUv?"#define EMISSIVEMAP_UV "+t.emissiveMapUv:"",t.bumpMapUv?"#define BUMPMAP_UV "+t.bumpMapUv:"",t.normalMapUv?"#define NORMALMAP_UV "+t.normalMapUv:"",t.displacementMapUv?"#define DISPLACEMENTMAP_UV "+t.displacementMapUv:"",t.metalnessMapUv?"#define METALNESSMAP_UV "+t.metalnessMapUv:"",t.roughnessMapUv?"#define ROUGHNESSMAP_UV "+t.roughnessMapUv:"",t.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+t.anisotropyMapUv:"",t.clearcoatMapUv?"#define CLEARCOATMAP_UV "+t.clearcoatMapUv:"",t.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+t.clearcoatNormalMapUv:"",t.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+t.clearcoatRoughnessMapUv:"",t.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+t.iridescenceMapUv:"",t.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+t.iridescenceThicknessMapUv:"",t.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+t.sheenColorMapUv:"",t.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+t.sheenRoughnessMapUv:"",t.specularMapUv?"#define SPECULARMAP_UV "+t.specularMapUv:"",t.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+t.specularColorMapUv:"",t.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+t.specularIntensityMapUv:"",t.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+t.transmissionMapUv:"",t.thicknessMapUv?"#define THICKNESSMAP_UV "+t.thicknessMapUv:"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.flatShading?"#define FLAT_SHADED":"",t.skinning?"#define USE_SKINNING":"",t.morphTargets?"#define USE_MORPHTARGETS":"",t.morphNormals&&t.flatShading===!1?"#define USE_MORPHNORMALS":"",t.morphColors?"#define USE_MORPHCOLORS":"",t.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+t.morphTextureStride:"",t.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+t.morphTargetsCount:"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+p:"",t.sizeAttenuation?"#define USE_SIZEATTENUATION":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",t.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(vr).join(`
`),m=[Fc(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,R,t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",t.map?"#define USE_MAP":"",t.matcap?"#define USE_MATCAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+f:"",t.envMap?"#define "+g:"",t.envMap?"#define "+v:"",x?"#define CUBEUV_TEXEL_WIDTH "+x.texelWidth:"",x?"#define CUBEUV_TEXEL_HEIGHT "+x.texelHeight:"",x?"#define CUBEUV_MAX_MIP "+x.maxMip+".0":"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoat?"#define USE_CLEARCOAT":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.dispersion?"#define USE_DISPERSION":"",t.iridescence?"#define USE_IRIDESCENCE":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaTest?"#define USE_ALPHATEST":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.sheen?"#define USE_SHEEN":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors||t.instancingColor||t.batchingColor?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.gradientMap?"#define USE_GRADIENTMAP":"",t.flatShading?"#define FLAT_SHADED":"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+p:"",t.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",t.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",t.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",t.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",t.toneMapping!==oi?"#define TONE_MAPPING":"",t.toneMapping!==oi?at.tonemapping_pars_fragment:"",t.toneMapping!==oi?EE("toneMapping",t.toneMapping):"",t.dithering?"#define DITHERING":"",t.opaque?"#define OPAQUE":"",at.colorspace_pars_fragment,xE("linearToOutputTexel",t.outputColorSpace),SE(),t.useDepthPacking?"#define DEPTH_PACKING "+t.depthPacking:"",`
`].filter(vr).join(`
`)),u=Ao(u),u=Pc(u,t),u=Dc(u,t),h=Ao(h),h=Pc(h,t),h=Dc(h,t),u=Lc(u),h=Lc(h),t.isRawShaderMaterial!==!0&&(O=`#version 300 es
`,E=[y,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+E,m=["#define varying in",t.glslVersion===Wl?"":"layout(location = 0) out highp vec4 pc_fragColor;",t.glslVersion===Wl?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+m);const U=O+E+u,L=O+m+h,B=Ac(a,a.VERTEX_SHADER,U),D=Ac(a,a.FRAGMENT_SHADER,L);a.attachShader(C,B),a.attachShader(C,D),t.index0AttributeName!==void 0?a.bindAttribLocation(C,0,t.index0AttributeName):t.morphTargets===!0&&a.bindAttribLocation(C,0,"position"),a.linkProgram(C);function H(z){if(r.debug.checkShaderErrors){const K=a.getProgramInfoLog(C)||"",te=a.getShaderInfoLog(B)||"",Q=a.getShaderInfoLog(D)||"",ue=K.trim(),se=te.trim(),ve=Q.trim();let ne=!0,we=!0;if(a.getProgramParameter(C,a.LINK_STATUS)===!1)if(ne=!1,typeof r.debug.onShaderError=="function")r.debug.onShaderError(a,C,B,D);else{const Pe=Cc(a,B,"vertex"),Be=Cc(a,D,"fragment");console.error("THREE.WebGLProgram: Shader Error "+a.getError()+" - VALIDATE_STATUS "+a.getProgramParameter(C,a.VALIDATE_STATUS)+`

Material Name: `+z.name+`
Material Type: `+z.type+`

Program Info Log: `+ue+`
`+Pe+`
`+Be)}else ue!==""?console.warn("THREE.WebGLProgram: Program Info Log:",ue):(se===""||ve==="")&&(we=!1);we&&(z.diagnostics={runnable:ne,programLog:ue,vertexShader:{log:se,prefix:E},fragmentShader:{log:ve,prefix:m}})}a.deleteShader(B),a.deleteShader(D),q=new Ps(a,C),P=TE(a,C)}let q;this.getUniforms=function(){return q===void 0&&H(this),q};let P;this.getAttributes=function(){return P===void 0&&H(this),P};let T=t.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return T===!1&&(T=a.getProgramParameter(C,mE)),T},this.destroy=function(){n.releaseStatesOfProgram(this),a.deleteProgram(C),this.program=void 0},this.type=t.shaderType,this.name=t.shaderName,this.id=_E++,this.cacheKey=e,this.usedTimes=1,this.program=C,this.vertexShader=B,this.fragmentShader=D,this}let NE=0;class OE{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e){const t=e.vertexShader,n=e.fragmentShader,a=this._getShaderStage(t),o=this._getShaderStage(n),u=this._getShaderCacheForMaterial(e);return u.has(a)===!1&&(u.add(a),a.usedTimes++),u.has(o)===!1&&(u.add(o),o.usedTimes++),this}remove(e){const t=this.materialCache.get(e);for(const n of t)n.usedTimes--,n.usedTimes===0&&this.shaderCache.delete(n.code);return this.materialCache.delete(e),this}getVertexShaderID(e){return this._getShaderStage(e.vertexShader).id}getFragmentShaderID(e){return this._getShaderStage(e.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){const t=this.materialCache;let n=t.get(e);return n===void 0&&(n=new Set,t.set(e,n)),n}_getShaderStage(e){const t=this.shaderCache;let n=t.get(e);return n===void 0&&(n=new kE(e),t.set(e,n)),n}}class kE{constructor(e){this.id=NE++,this.code=e,this.usedTimes=0}}function BE(r,e,t,n,a,o,u){const h=new lu,p=new OE,f=new Set,g=[],v=a.logarithmicDepthBuffer,x=a.vertexTextures;let y=a.precision;const R={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distanceRGBA",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function C(P){return f.add(P),P===0?"uv":`uv${P}`}function E(P,T,z,K,te){const Q=K.fog,ue=te.geometry,se=P.isMeshStandardMaterial?K.environment:null,ve=(P.isMeshStandardMaterial?t:e).get(P.envMap||se),ne=ve&&ve.mapping===Bs?ve.image.height:null,we=R[P.type];P.precision!==null&&(y=a.getMaxPrecision(P.precision),y!==P.precision&&console.warn("THREE.WebGLProgram.getParameters:",P.precision,"not supported, using",y,"instead."));const Pe=ue.morphAttributes.position||ue.morphAttributes.normal||ue.morphAttributes.color,Be=Pe!==void 0?Pe.length:0;let Ze=0;ue.morphAttributes.position!==void 0&&(Ze=1),ue.morphAttributes.normal!==void 0&&(Ze=2),ue.morphAttributes.color!==void 0&&(Ze=3);let _t,tt,Qe,ce;if(we){const rt=Dn[we];_t=rt.vertexShader,tt=rt.fragmentShader}else _t=P.vertexShader,tt=P.fragmentShader,p.update(P),Qe=p.getVertexShaderID(P),ce=p.getFragmentShaderID(P);const he=r.getRenderTarget(),oe=r.state.buffers.depth.getReversed(),ye=te.isInstancedMesh===!0,He=te.isBatchedMesh===!0,ot=!!P.map,bt=!!P.matcap,N=!!ve,xt=!!P.aoMap,Je=!!P.lightMap,qe=!!P.bumpMap,Ne=!!P.normalMap,Rt=!!P.displacementMap,Fe=!!P.emissiveMap,Ye=!!P.metalnessMap,Pt=!!P.roughnessMap,St=P.anisotropy>0,I=P.clearcoat>0,b=P.dispersion>0,$=P.iridescence>0,ie=P.sheen>0,fe=P.transmission>0,ae=St&&!!P.anisotropyMap,Ve=I&&!!P.clearcoatMap,Me=I&&!!P.clearcoatNormalMap,Oe=I&&!!P.clearcoatRoughnessMap,ze=$&&!!P.iridescenceMap,Ee=$&&!!P.iridescenceThicknessMap,Ce=ie&&!!P.sheenColorMap,$e=ie&&!!P.sheenRoughnessMap,ke=!!P.specularMap,be=!!P.specularColorMap,et=!!P.specularIntensityMap,V=fe&&!!P.transmissionMap,Se=fe&&!!P.thicknessMap,Te=!!P.gradientMap,Le=!!P.alphaMap,G=P.alphaTest>0,k=!!P.alphaHash,De=!!P.extensions;let Ke=oi;P.toneMapped&&(he===null||he.isXRRenderTarget===!0)&&(Ke=r.toneMapping);const pt={shaderID:we,shaderType:P.type,shaderName:P.name,vertexShader:_t,fragmentShader:tt,defines:P.defines,customVertexShaderID:Qe,customFragmentShaderID:ce,isRawShaderMaterial:P.isRawShaderMaterial===!0,glslVersion:P.glslVersion,precision:y,batching:He,batchingColor:He&&te._colorsTexture!==null,instancing:ye,instancingColor:ye&&te.instanceColor!==null,instancingMorph:ye&&te.morphTexture!==null,supportsVertexTextures:x,outputColorSpace:he===null?r.outputColorSpace:he.isXRRenderTarget===!0?he.texture.colorSpace:rr,alphaToCoverage:!!P.alphaToCoverage,map:ot,matcap:bt,envMap:N,envMapMode:N&&ve.mapping,envMapCubeUVHeight:ne,aoMap:xt,lightMap:Je,bumpMap:qe,normalMap:Ne,displacementMap:x&&Rt,emissiveMap:Fe,normalMapObjectSpace:Ne&&P.normalMapType===L_,normalMapTangentSpace:Ne&&P.normalMapType===iu,metalnessMap:Ye,roughnessMap:Pt,anisotropy:St,anisotropyMap:ae,clearcoat:I,clearcoatMap:Ve,clearcoatNormalMap:Me,clearcoatRoughnessMap:Oe,dispersion:b,iridescence:$,iridescenceMap:ze,iridescenceThicknessMap:Ee,sheen:ie,sheenColorMap:Ce,sheenRoughnessMap:$e,specularMap:ke,specularColorMap:be,specularIntensityMap:et,transmission:fe,transmissionMap:V,thicknessMap:Se,gradientMap:Te,opaque:P.transparent===!1&&P.blending===Qi&&P.alphaToCoverage===!1,alphaMap:Le,alphaTest:G,alphaHash:k,combine:P.combine,mapUv:ot&&C(P.map.channel),aoMapUv:xt&&C(P.aoMap.channel),lightMapUv:Je&&C(P.lightMap.channel),bumpMapUv:qe&&C(P.bumpMap.channel),normalMapUv:Ne&&C(P.normalMap.channel),displacementMapUv:Rt&&C(P.displacementMap.channel),emissiveMapUv:Fe&&C(P.emissiveMap.channel),metalnessMapUv:Ye&&C(P.metalnessMap.channel),roughnessMapUv:Pt&&C(P.roughnessMap.channel),anisotropyMapUv:ae&&C(P.anisotropyMap.channel),clearcoatMapUv:Ve&&C(P.clearcoatMap.channel),clearcoatNormalMapUv:Me&&C(P.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:Oe&&C(P.clearcoatRoughnessMap.channel),iridescenceMapUv:ze&&C(P.iridescenceMap.channel),iridescenceThicknessMapUv:Ee&&C(P.iridescenceThicknessMap.channel),sheenColorMapUv:Ce&&C(P.sheenColorMap.channel),sheenRoughnessMapUv:$e&&C(P.sheenRoughnessMap.channel),specularMapUv:ke&&C(P.specularMap.channel),specularColorMapUv:be&&C(P.specularColorMap.channel),specularIntensityMapUv:et&&C(P.specularIntensityMap.channel),transmissionMapUv:V&&C(P.transmissionMap.channel),thicknessMapUv:Se&&C(P.thicknessMap.channel),alphaMapUv:Le&&C(P.alphaMap.channel),vertexTangents:!!ue.attributes.tangent&&(Ne||St),vertexColors:P.vertexColors,vertexAlphas:P.vertexColors===!0&&!!ue.attributes.color&&ue.attributes.color.itemSize===4,pointsUvs:te.isPoints===!0&&!!ue.attributes.uv&&(ot||Le),fog:!!Q,useFog:P.fog===!0,fogExp2:!!Q&&Q.isFogExp2,flatShading:P.flatShading===!0&&P.wireframe===!1,sizeAttenuation:P.sizeAttenuation===!0,logarithmicDepthBuffer:v,reversedDepthBuffer:oe,skinning:te.isSkinnedMesh===!0,morphTargets:ue.morphAttributes.position!==void 0,morphNormals:ue.morphAttributes.normal!==void 0,morphColors:ue.morphAttributes.color!==void 0,morphTargetsCount:Be,morphTextureStride:Ze,numDirLights:T.directional.length,numPointLights:T.point.length,numSpotLights:T.spot.length,numSpotLightMaps:T.spotLightMap.length,numRectAreaLights:T.rectArea.length,numHemiLights:T.hemi.length,numDirLightShadows:T.directionalShadowMap.length,numPointLightShadows:T.pointShadowMap.length,numSpotLightShadows:T.spotShadowMap.length,numSpotLightShadowsWithMaps:T.numSpotLightShadowsWithMaps,numLightProbes:T.numLightProbes,numClippingPlanes:u.numPlanes,numClipIntersection:u.numIntersection,dithering:P.dithering,shadowMapEnabled:r.shadowMap.enabled&&z.length>0,shadowMapType:r.shadowMap.type,toneMapping:Ke,decodeVideoTexture:ot&&P.map.isVideoTexture===!0&&gt.getTransfer(P.map.colorSpace)===Tt,decodeVideoTextureEmissive:Fe&&P.emissiveMap.isVideoTexture===!0&&gt.getTransfer(P.emissiveMap.colorSpace)===Tt,premultipliedAlpha:P.premultipliedAlpha,doubleSided:P.side===jn,flipSided:P.side===cn,useDepthPacking:P.depthPacking>=0,depthPacking:P.depthPacking||0,index0AttributeName:P.index0AttributeName,extensionClipCullDistance:De&&P.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(De&&P.extensions.multiDraw===!0||He)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:P.customProgramCacheKey()};return pt.vertexUv1s=f.has(1),pt.vertexUv2s=f.has(2),pt.vertexUv3s=f.has(3),f.clear(),pt}function m(P){const T=[];if(P.shaderID?T.push(P.shaderID):(T.push(P.customVertexShaderID),T.push(P.customFragmentShaderID)),P.defines!==void 0)for(const z in P.defines)T.push(z),T.push(P.defines[z]);return P.isRawShaderMaterial===!1&&(O(T,P),U(T,P),T.push(r.outputColorSpace)),T.push(P.customProgramCacheKey),T.join()}function O(P,T){P.push(T.precision),P.push(T.outputColorSpace),P.push(T.envMapMode),P.push(T.envMapCubeUVHeight),P.push(T.mapUv),P.push(T.alphaMapUv),P.push(T.lightMapUv),P.push(T.aoMapUv),P.push(T.bumpMapUv),P.push(T.normalMapUv),P.push(T.displacementMapUv),P.push(T.emissiveMapUv),P.push(T.metalnessMapUv),P.push(T.roughnessMapUv),P.push(T.anisotropyMapUv),P.push(T.clearcoatMapUv),P.push(T.clearcoatNormalMapUv),P.push(T.clearcoatRoughnessMapUv),P.push(T.iridescenceMapUv),P.push(T.iridescenceThicknessMapUv),P.push(T.sheenColorMapUv),P.push(T.sheenRoughnessMapUv),P.push(T.specularMapUv),P.push(T.specularColorMapUv),P.push(T.specularIntensityMapUv),P.push(T.transmissionMapUv),P.push(T.thicknessMapUv),P.push(T.combine),P.push(T.fogExp2),P.push(T.sizeAttenuation),P.push(T.morphTargetsCount),P.push(T.morphAttributeCount),P.push(T.numDirLights),P.push(T.numPointLights),P.push(T.numSpotLights),P.push(T.numSpotLightMaps),P.push(T.numHemiLights),P.push(T.numRectAreaLights),P.push(T.numDirLightShadows),P.push(T.numPointLightShadows),P.push(T.numSpotLightShadows),P.push(T.numSpotLightShadowsWithMaps),P.push(T.numLightProbes),P.push(T.shadowMapType),P.push(T.toneMapping),P.push(T.numClippingPlanes),P.push(T.numClipIntersection),P.push(T.depthPacking)}function U(P,T){h.disableAll(),T.supportsVertexTextures&&h.enable(0),T.instancing&&h.enable(1),T.instancingColor&&h.enable(2),T.instancingMorph&&h.enable(3),T.matcap&&h.enable(4),T.envMap&&h.enable(5),T.normalMapObjectSpace&&h.enable(6),T.normalMapTangentSpace&&h.enable(7),T.clearcoat&&h.enable(8),T.iridescence&&h.enable(9),T.alphaTest&&h.enable(10),T.vertexColors&&h.enable(11),T.vertexAlphas&&h.enable(12),T.vertexUv1s&&h.enable(13),T.vertexUv2s&&h.enable(14),T.vertexUv3s&&h.enable(15),T.vertexTangents&&h.enable(16),T.anisotropy&&h.enable(17),T.alphaHash&&h.enable(18),T.batching&&h.enable(19),T.dispersion&&h.enable(20),T.batchingColor&&h.enable(21),T.gradientMap&&h.enable(22),P.push(h.mask),h.disableAll(),T.fog&&h.enable(0),T.useFog&&h.enable(1),T.flatShading&&h.enable(2),T.logarithmicDepthBuffer&&h.enable(3),T.reversedDepthBuffer&&h.enable(4),T.skinning&&h.enable(5),T.morphTargets&&h.enable(6),T.morphNormals&&h.enable(7),T.morphColors&&h.enable(8),T.premultipliedAlpha&&h.enable(9),T.shadowMapEnabled&&h.enable(10),T.doubleSided&&h.enable(11),T.flipSided&&h.enable(12),T.useDepthPacking&&h.enable(13),T.dithering&&h.enable(14),T.transmission&&h.enable(15),T.sheen&&h.enable(16),T.opaque&&h.enable(17),T.pointsUvs&&h.enable(18),T.decodeVideoTexture&&h.enable(19),T.decodeVideoTextureEmissive&&h.enable(20),T.alphaToCoverage&&h.enable(21),P.push(h.mask)}function L(P){const T=R[P.type];let z;if(T){const K=Dn[T];z=lg.clone(K.uniforms)}else z=P.uniforms;return z}function B(P,T){let z;for(let K=0,te=g.length;K<te;K++){const Q=g[K];if(Q.cacheKey===T){z=Q,++z.usedTimes;break}}return z===void 0&&(z=new UE(r,T,P,o),g.push(z)),z}function D(P){if(--P.usedTimes===0){const T=g.indexOf(P);g[T]=g[g.length-1],g.pop(),P.destroy()}}function H(P){p.remove(P)}function q(){p.dispose()}return{getParameters:E,getProgramCacheKey:m,getUniforms:L,acquireProgram:B,releaseProgram:D,releaseShaderCache:H,programs:g,dispose:q}}function zE(){let r=new WeakMap;function e(u){return r.has(u)}function t(u){let h=r.get(u);return h===void 0&&(h={},r.set(u,h)),h}function n(u){r.delete(u)}function a(u,h,p){r.get(u)[h]=p}function o(){r=new WeakMap}return{has:e,get:t,remove:n,update:a,dispose:o}}function HE(r,e){return r.groupOrder!==e.groupOrder?r.groupOrder-e.groupOrder:r.renderOrder!==e.renderOrder?r.renderOrder-e.renderOrder:r.material.id!==e.material.id?r.material.id-e.material.id:r.z!==e.z?r.z-e.z:r.id-e.id}function Ic(r,e){return r.groupOrder!==e.groupOrder?r.groupOrder-e.groupOrder:r.renderOrder!==e.renderOrder?r.renderOrder-e.renderOrder:r.z!==e.z?e.z-r.z:r.id-e.id}function Uc(){const r=[];let e=0;const t=[],n=[],a=[];function o(){e=0,t.length=0,n.length=0,a.length=0}function u(v,x,y,R,C,E){let m=r[e];return m===void 0?(m={id:v.id,object:v,geometry:x,material:y,groupOrder:R,renderOrder:v.renderOrder,z:C,group:E},r[e]=m):(m.id=v.id,m.object=v,m.geometry=x,m.material=y,m.groupOrder=R,m.renderOrder=v.renderOrder,m.z=C,m.group=E),e++,m}function h(v,x,y,R,C,E){const m=u(v,x,y,R,C,E);y.transmission>0?n.push(m):y.transparent===!0?a.push(m):t.push(m)}function p(v,x,y,R,C,E){const m=u(v,x,y,R,C,E);y.transmission>0?n.unshift(m):y.transparent===!0?a.unshift(m):t.unshift(m)}function f(v,x){t.length>1&&t.sort(v||HE),n.length>1&&n.sort(x||Ic),a.length>1&&a.sort(x||Ic)}function g(){for(let v=e,x=r.length;v<x;v++){const y=r[v];if(y.id===null)break;y.id=null,y.object=null,y.geometry=null,y.material=null,y.group=null}}return{opaque:t,transmissive:n,transparent:a,init:o,push:h,unshift:p,finish:g,sort:f}}function VE(){let r=new WeakMap;function e(n,a){const o=r.get(n);let u;return o===void 0?(u=new Uc,r.set(n,[u])):a>=o.length?(u=new Uc,o.push(u)):u=o[a],u}function t(){r=new WeakMap}return{get:e,dispose:t}}function GE(){const r={};return{get:function(e){if(r[e.id]!==void 0)return r[e.id];let t;switch(e.type){case"DirectionalLight":t={direction:new Y,color:new ft};break;case"SpotLight":t={position:new Y,direction:new Y,color:new ft,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":t={position:new Y,color:new ft,distance:0,decay:0};break;case"HemisphereLight":t={direction:new Y,skyColor:new ft,groundColor:new ft};break;case"RectAreaLight":t={color:new ft,position:new Y,halfWidth:new Y,halfHeight:new Y};break}return r[e.id]=t,t}}}function WE(){const r={};return{get:function(e){if(r[e.id]!==void 0)return r[e.id];let t;switch(e.type){case"DirectionalLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new nt};break;case"SpotLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new nt};break;case"PointLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new nt,shadowCameraNear:1,shadowCameraFar:1e3};break}return r[e.id]=t,t}}}let XE=0;function $E(r,e){return(e.castShadow?2:0)-(r.castShadow?2:0)+(e.map?1:0)-(r.map?1:0)}function jE(r){const e=new GE,t=WE(),n={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let f=0;f<9;f++)n.probe.push(new Y);const a=new Y,o=new Ut,u=new Ut;function h(f){let g=0,v=0,x=0;for(let P=0;P<9;P++)n.probe[P].set(0,0,0);let y=0,R=0,C=0,E=0,m=0,O=0,U=0,L=0,B=0,D=0,H=0;f.sort($E);for(let P=0,T=f.length;P<T;P++){const z=f[P],K=z.color,te=z.intensity,Q=z.distance,ue=z.shadow&&z.shadow.map?z.shadow.map.texture:null;if(z.isAmbientLight)g+=K.r*te,v+=K.g*te,x+=K.b*te;else if(z.isLightProbe){for(let se=0;se<9;se++)n.probe[se].addScaledVector(z.sh.coefficients[se],te);H++}else if(z.isDirectionalLight){const se=e.get(z);if(se.color.copy(z.color).multiplyScalar(z.intensity),z.castShadow){const ve=z.shadow,ne=t.get(z);ne.shadowIntensity=ve.intensity,ne.shadowBias=ve.bias,ne.shadowNormalBias=ve.normalBias,ne.shadowRadius=ve.radius,ne.shadowMapSize=ve.mapSize,n.directionalShadow[y]=ne,n.directionalShadowMap[y]=ue,n.directionalShadowMatrix[y]=z.shadow.matrix,O++}n.directional[y]=se,y++}else if(z.isSpotLight){const se=e.get(z);se.position.setFromMatrixPosition(z.matrixWorld),se.color.copy(K).multiplyScalar(te),se.distance=Q,se.coneCos=Math.cos(z.angle),se.penumbraCos=Math.cos(z.angle*(1-z.penumbra)),se.decay=z.decay,n.spot[C]=se;const ve=z.shadow;if(z.map&&(n.spotLightMap[B]=z.map,B++,ve.updateMatrices(z),z.castShadow&&D++),n.spotLightMatrix[C]=ve.matrix,z.castShadow){const ne=t.get(z);ne.shadowIntensity=ve.intensity,ne.shadowBias=ve.bias,ne.shadowNormalBias=ve.normalBias,ne.shadowRadius=ve.radius,ne.shadowMapSize=ve.mapSize,n.spotShadow[C]=ne,n.spotShadowMap[C]=ue,L++}C++}else if(z.isRectAreaLight){const se=e.get(z);se.color.copy(K).multiplyScalar(te),se.halfWidth.set(z.width*.5,0,0),se.halfHeight.set(0,z.height*.5,0),n.rectArea[E]=se,E++}else if(z.isPointLight){const se=e.get(z);if(se.color.copy(z.color).multiplyScalar(z.intensity),se.distance=z.distance,se.decay=z.decay,z.castShadow){const ve=z.shadow,ne=t.get(z);ne.shadowIntensity=ve.intensity,ne.shadowBias=ve.bias,ne.shadowNormalBias=ve.normalBias,ne.shadowRadius=ve.radius,ne.shadowMapSize=ve.mapSize,ne.shadowCameraNear=ve.camera.near,ne.shadowCameraFar=ve.camera.far,n.pointShadow[R]=ne,n.pointShadowMap[R]=ue,n.pointShadowMatrix[R]=z.shadow.matrix,U++}n.point[R]=se,R++}else if(z.isHemisphereLight){const se=e.get(z);se.skyColor.copy(z.color).multiplyScalar(te),se.groundColor.copy(z.groundColor).multiplyScalar(te),n.hemi[m]=se,m++}}E>0&&(r.has("OES_texture_float_linear")===!0?(n.rectAreaLTC1=Re.LTC_FLOAT_1,n.rectAreaLTC2=Re.LTC_FLOAT_2):(n.rectAreaLTC1=Re.LTC_HALF_1,n.rectAreaLTC2=Re.LTC_HALF_2)),n.ambient[0]=g,n.ambient[1]=v,n.ambient[2]=x;const q=n.hash;(q.directionalLength!==y||q.pointLength!==R||q.spotLength!==C||q.rectAreaLength!==E||q.hemiLength!==m||q.numDirectionalShadows!==O||q.numPointShadows!==U||q.numSpotShadows!==L||q.numSpotMaps!==B||q.numLightProbes!==H)&&(n.directional.length=y,n.spot.length=C,n.rectArea.length=E,n.point.length=R,n.hemi.length=m,n.directionalShadow.length=O,n.directionalShadowMap.length=O,n.pointShadow.length=U,n.pointShadowMap.length=U,n.spotShadow.length=L,n.spotShadowMap.length=L,n.directionalShadowMatrix.length=O,n.pointShadowMatrix.length=U,n.spotLightMatrix.length=L+B-D,n.spotLightMap.length=B,n.numSpotLightShadowsWithMaps=D,n.numLightProbes=H,q.directionalLength=y,q.pointLength=R,q.spotLength=C,q.rectAreaLength=E,q.hemiLength=m,q.numDirectionalShadows=O,q.numPointShadows=U,q.numSpotShadows=L,q.numSpotMaps=B,q.numLightProbes=H,n.version=XE++)}function p(f,g){let v=0,x=0,y=0,R=0,C=0;const E=g.matrixWorldInverse;for(let m=0,O=f.length;m<O;m++){const U=f[m];if(U.isDirectionalLight){const L=n.directional[v];L.direction.setFromMatrixPosition(U.matrixWorld),a.setFromMatrixPosition(U.target.matrixWorld),L.direction.sub(a),L.direction.transformDirection(E),v++}else if(U.isSpotLight){const L=n.spot[y];L.position.setFromMatrixPosition(U.matrixWorld),L.position.applyMatrix4(E),L.direction.setFromMatrixPosition(U.matrixWorld),a.setFromMatrixPosition(U.target.matrixWorld),L.direction.sub(a),L.direction.transformDirection(E),y++}else if(U.isRectAreaLight){const L=n.rectArea[R];L.position.setFromMatrixPosition(U.matrixWorld),L.position.applyMatrix4(E),u.identity(),o.copy(U.matrixWorld),o.premultiply(E),u.extractRotation(o),L.halfWidth.set(U.width*.5,0,0),L.halfHeight.set(0,U.height*.5,0),L.halfWidth.applyMatrix4(u),L.halfHeight.applyMatrix4(u),R++}else if(U.isPointLight){const L=n.point[x];L.position.setFromMatrixPosition(U.matrixWorld),L.position.applyMatrix4(E),x++}else if(U.isHemisphereLight){const L=n.hemi[C];L.direction.setFromMatrixPosition(U.matrixWorld),L.direction.transformDirection(E),C++}}}return{setup:h,setupView:p,state:n}}function Nc(r){const e=new jE(r),t=[],n=[];function a(g){f.camera=g,t.length=0,n.length=0}function o(g){t.push(g)}function u(g){n.push(g)}function h(){e.setup(t)}function p(g){e.setupView(t,g)}const f={lightsArray:t,shadowsArray:n,camera:null,lights:e,transmissionRenderTarget:{}};return{init:a,state:f,setupLights:h,setupLightsView:p,pushLight:o,pushShadow:u}}function qE(r){let e=new WeakMap;function t(a,o=0){const u=e.get(a);let h;return u===void 0?(h=new Nc(r),e.set(a,[h])):o>=u.length?(h=new Nc(r),u.push(h)):h=u[o],h}function n(){e=new WeakMap}return{get:t,dispose:n}}const YE=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,KE=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
#include <packing>
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = unpackRGBATo2Half( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ) );
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = unpackRGBAToDepth( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ) );
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( squared_mean - mean * mean );
	gl_FragColor = pack2HalfToRGBA( vec2( mean, std_dev ) );
}`;function ZE(r,e,t){let n=new zo;const a=new nt,o=new nt,u=new It,h=new xg({depthPacking:D_}),p=new Eg,f={},g=t.maxTextureSize,v={[ci]:cn,[cn]:ci,[jn]:jn},x=new ui({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new nt},radius:{value:4}},vertexShader:YE,fragmentShader:KE}),y=x.clone();y.defines.HORIZONTAL_PASS=1;const R=new hi;R.setAttribute("position",new bn(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const C=new _n(R,x),E=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=$c;let m=this.type;this.render=function(D,H,q){if(E.enabled===!1||E.autoUpdate===!1&&E.needsUpdate===!1||D.length===0)return;const P=r.getRenderTarget(),T=r.getActiveCubeFace(),z=r.getActiveMipmapLevel(),K=r.state;K.setBlending(ai),K.buffers.depth.getReversed()===!0?K.buffers.color.setClear(0,0,0,0):K.buffers.color.setClear(1,1,1,1),K.buffers.depth.setTest(!0),K.setScissorTest(!1);const te=m!==$n&&this.type===$n,Q=m===$n&&this.type!==$n;for(let ue=0,se=D.length;ue<se;ue++){const ve=D[ue],ne=ve.shadow;if(ne===void 0){console.warn("THREE.WebGLShadowMap:",ve,"has no shadow.");continue}if(ne.autoUpdate===!1&&ne.needsUpdate===!1)continue;a.copy(ne.mapSize);const we=ne.getFrameExtents();if(a.multiply(we),o.copy(ne.mapSize),(a.x>g||a.y>g)&&(a.x>g&&(o.x=Math.floor(g/we.x),a.x=o.x*we.x,ne.mapSize.x=o.x),a.y>g&&(o.y=Math.floor(g/we.y),a.y=o.y*we.y,ne.mapSize.y=o.y)),ne.map===null||te===!0||Q===!0){const Be=this.type!==$n?{minFilter:wn,magFilter:wn}:{};ne.map!==null&&ne.map.dispose(),ne.map=new Li(a.x,a.y,Be),ne.map.texture.name=ve.name+".shadowMap",ne.camera.updateProjectionMatrix()}r.setRenderTarget(ne.map),r.clear();const Pe=ne.getViewportCount();for(let Be=0;Be<Pe;Be++){const Ze=ne.getViewport(Be);u.set(o.x*Ze.x,o.y*Ze.y,o.x*Ze.z,o.y*Ze.w),K.viewport(u),ne.updateMatrices(ve,Be),n=ne.getFrustum(),L(H,q,ne.camera,ve,this.type)}ne.isPointLightShadow!==!0&&this.type===$n&&O(ne,q),ne.needsUpdate=!1}m=this.type,E.needsUpdate=!1,r.setRenderTarget(P,T,z)};function O(D,H){const q=e.update(C);x.defines.VSM_SAMPLES!==D.blurSamples&&(x.defines.VSM_SAMPLES=D.blurSamples,y.defines.VSM_SAMPLES=D.blurSamples,x.needsUpdate=!0,y.needsUpdate=!0),D.mapPass===null&&(D.mapPass=new Li(a.x,a.y)),x.uniforms.shadow_pass.value=D.map.texture,x.uniforms.resolution.value=D.mapSize,x.uniforms.radius.value=D.radius,r.setRenderTarget(D.mapPass),r.clear(),r.renderBufferDirect(H,null,q,x,C,null),y.uniforms.shadow_pass.value=D.mapPass.texture,y.uniforms.resolution.value=D.mapSize,y.uniforms.radius.value=D.radius,r.setRenderTarget(D.map),r.clear(),r.renderBufferDirect(H,null,q,y,C,null)}function U(D,H,q,P){let T=null;const z=q.isPointLight===!0?D.customDistanceMaterial:D.customDepthMaterial;if(z!==void 0)T=z;else if(T=q.isPointLight===!0?p:h,r.localClippingEnabled&&H.clipShadows===!0&&Array.isArray(H.clippingPlanes)&&H.clippingPlanes.length!==0||H.displacementMap&&H.displacementScale!==0||H.alphaMap&&H.alphaTest>0||H.map&&H.alphaTest>0||H.alphaToCoverage===!0){const K=T.uuid,te=H.uuid;let Q=f[K];Q===void 0&&(Q={},f[K]=Q);let ue=Q[te];ue===void 0&&(ue=T.clone(),Q[te]=ue,H.addEventListener("dispose",B)),T=ue}if(T.visible=H.visible,T.wireframe=H.wireframe,P===$n?T.side=H.shadowSide!==null?H.shadowSide:H.side:T.side=H.shadowSide!==null?H.shadowSide:v[H.side],T.alphaMap=H.alphaMap,T.alphaTest=H.alphaToCoverage===!0?.5:H.alphaTest,T.map=H.map,T.clipShadows=H.clipShadows,T.clippingPlanes=H.clippingPlanes,T.clipIntersection=H.clipIntersection,T.displacementMap=H.displacementMap,T.displacementScale=H.displacementScale,T.displacementBias=H.displacementBias,T.wireframeLinewidth=H.wireframeLinewidth,T.linewidth=H.linewidth,q.isPointLight===!0&&T.isMeshDistanceMaterial===!0){const K=r.properties.get(T);K.light=q}return T}function L(D,H,q,P,T){if(D.visible===!1)return;if(D.layers.test(H.layers)&&(D.isMesh||D.isLine||D.isPoints)&&(D.castShadow||D.receiveShadow&&T===$n)&&(!D.frustumCulled||n.intersectsObject(D))){D.modelViewMatrix.multiplyMatrices(q.matrixWorldInverse,D.matrixWorld);const te=e.update(D),Q=D.material;if(Array.isArray(Q)){const ue=te.groups;for(let se=0,ve=ue.length;se<ve;se++){const ne=ue[se],we=Q[ne.materialIndex];if(we&&we.visible){const Pe=U(D,we,P,T);D.onBeforeShadow(r,D,H,q,te,Pe,ne),r.renderBufferDirect(q,null,te,Pe,D,ne),D.onAfterShadow(r,D,H,q,te,Pe,ne)}}}else if(Q.visible){const ue=U(D,Q,P,T);D.onBeforeShadow(r,D,H,q,te,ue,null),r.renderBufferDirect(q,null,te,ue,D,null),D.onAfterShadow(r,D,H,q,te,ue,null)}}const K=D.children;for(let te=0,Q=K.length;te<Q;te++)L(K[te],H,q,P,T)}function B(D){D.target.removeEventListener("dispose",B);for(const q in f){const P=f[q],T=D.target.uuid;T in P&&(P[T].dispose(),delete P[T])}}}const JE={[Ha]:Va,[Ga]:$a,[Wa]:ja,[tr]:Xa,[Va]:Ha,[$a]:Ga,[ja]:Wa,[Xa]:tr};function QE(r,e){function t(){let V=!1;const Se=new It;let Te=null;const Le=new It(0,0,0,0);return{setMask:function(G){Te!==G&&!V&&(r.colorMask(G,G,G,G),Te=G)},setLocked:function(G){V=G},setClear:function(G,k,De,Ke,pt){pt===!0&&(G*=Ke,k*=Ke,De*=Ke),Se.set(G,k,De,Ke),Le.equals(Se)===!1&&(r.clearColor(G,k,De,Ke),Le.copy(Se))},reset:function(){V=!1,Te=null,Le.set(-1,0,0,0)}}}function n(){let V=!1,Se=!1,Te=null,Le=null,G=null;return{setReversed:function(k){if(Se!==k){const De=e.get("EXT_clip_control");k?De.clipControlEXT(De.LOWER_LEFT_EXT,De.ZERO_TO_ONE_EXT):De.clipControlEXT(De.LOWER_LEFT_EXT,De.NEGATIVE_ONE_TO_ONE_EXT),Se=k;const Ke=G;G=null,this.setClear(Ke)}},getReversed:function(){return Se},setTest:function(k){k?he(r.DEPTH_TEST):oe(r.DEPTH_TEST)},setMask:function(k){Te!==k&&!V&&(r.depthMask(k),Te=k)},setFunc:function(k){if(Se&&(k=JE[k]),Le!==k){switch(k){case Ha:r.depthFunc(r.NEVER);break;case Va:r.depthFunc(r.ALWAYS);break;case Ga:r.depthFunc(r.LESS);break;case tr:r.depthFunc(r.LEQUAL);break;case Wa:r.depthFunc(r.EQUAL);break;case Xa:r.depthFunc(r.GEQUAL);break;case $a:r.depthFunc(r.GREATER);break;case ja:r.depthFunc(r.NOTEQUAL);break;default:r.depthFunc(r.LEQUAL)}Le=k}},setLocked:function(k){V=k},setClear:function(k){G!==k&&(Se&&(k=1-k),r.clearDepth(k),G=k)},reset:function(){V=!1,Te=null,Le=null,G=null,Se=!1}}}function a(){let V=!1,Se=null,Te=null,Le=null,G=null,k=null,De=null,Ke=null,pt=null;return{setTest:function(rt){V||(rt?he(r.STENCIL_TEST):oe(r.STENCIL_TEST))},setMask:function(rt){Se!==rt&&!V&&(r.stencilMask(rt),Se=rt)},setFunc:function(rt,gn,Nt){(Te!==rt||Le!==gn||G!==Nt)&&(r.stencilFunc(rt,gn,Nt),Te=rt,Le=gn,G=Nt)},setOp:function(rt,gn,Nt){(k!==rt||De!==gn||Ke!==Nt)&&(r.stencilOp(rt,gn,Nt),k=rt,De=gn,Ke=Nt)},setLocked:function(rt){V=rt},setClear:function(rt){pt!==rt&&(r.clearStencil(rt),pt=rt)},reset:function(){V=!1,Se=null,Te=null,Le=null,G=null,k=null,De=null,Ke=null,pt=null}}}const o=new t,u=new n,h=new a,p=new WeakMap,f=new WeakMap;let g={},v={},x=new WeakMap,y=[],R=null,C=!1,E=null,m=null,O=null,U=null,L=null,B=null,D=null,H=new ft(0,0,0),q=0,P=!1,T=null,z=null,K=null,te=null,Q=null;const ue=r.getParameter(r.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let se=!1,ve=0;const ne=r.getParameter(r.VERSION);ne.indexOf("WebGL")!==-1?(ve=parseFloat(/^WebGL (\d)/.exec(ne)[1]),se=ve>=1):ne.indexOf("OpenGL ES")!==-1&&(ve=parseFloat(/^OpenGL ES (\d)/.exec(ne)[1]),se=ve>=2);let we=null,Pe={};const Be=r.getParameter(r.SCISSOR_BOX),Ze=r.getParameter(r.VIEWPORT),_t=new It().fromArray(Be),tt=new It().fromArray(Ze);function Qe(V,Se,Te,Le){const G=new Uint8Array(4),k=r.createTexture();r.bindTexture(V,k),r.texParameteri(V,r.TEXTURE_MIN_FILTER,r.NEAREST),r.texParameteri(V,r.TEXTURE_MAG_FILTER,r.NEAREST);for(let De=0;De<Te;De++)V===r.TEXTURE_3D||V===r.TEXTURE_2D_ARRAY?r.texImage3D(Se,0,r.RGBA,1,1,Le,0,r.RGBA,r.UNSIGNED_BYTE,G):r.texImage2D(Se+De,0,r.RGBA,1,1,0,r.RGBA,r.UNSIGNED_BYTE,G);return k}const ce={};ce[r.TEXTURE_2D]=Qe(r.TEXTURE_2D,r.TEXTURE_2D,1),ce[r.TEXTURE_CUBE_MAP]=Qe(r.TEXTURE_CUBE_MAP,r.TEXTURE_CUBE_MAP_POSITIVE_X,6),ce[r.TEXTURE_2D_ARRAY]=Qe(r.TEXTURE_2D_ARRAY,r.TEXTURE_2D_ARRAY,1,1),ce[r.TEXTURE_3D]=Qe(r.TEXTURE_3D,r.TEXTURE_3D,1,1),o.setClear(0,0,0,1),u.setClear(1),h.setClear(0),he(r.DEPTH_TEST),u.setFunc(tr),qe(!1),Ne(kl),he(r.CULL_FACE),xt(ai);function he(V){g[V]!==!0&&(r.enable(V),g[V]=!0)}function oe(V){g[V]!==!1&&(r.disable(V),g[V]=!1)}function ye(V,Se){return v[V]!==Se?(r.bindFramebuffer(V,Se),v[V]=Se,V===r.DRAW_FRAMEBUFFER&&(v[r.FRAMEBUFFER]=Se),V===r.FRAMEBUFFER&&(v[r.DRAW_FRAMEBUFFER]=Se),!0):!1}function He(V,Se){let Te=y,Le=!1;if(V){Te=x.get(Se),Te===void 0&&(Te=[],x.set(Se,Te));const G=V.textures;if(Te.length!==G.length||Te[0]!==r.COLOR_ATTACHMENT0){for(let k=0,De=G.length;k<De;k++)Te[k]=r.COLOR_ATTACHMENT0+k;Te.length=G.length,Le=!0}}else Te[0]!==r.BACK&&(Te[0]=r.BACK,Le=!0);Le&&r.drawBuffers(Te)}function ot(V){return R!==V?(r.useProgram(V),R=V,!0):!1}const bt={[bi]:r.FUNC_ADD,[i_]:r.FUNC_SUBTRACT,[r_]:r.FUNC_REVERSE_SUBTRACT};bt[s_]=r.MIN,bt[a_]=r.MAX;const N={[o_]:r.ZERO,[l_]:r.ONE,[c_]:r.SRC_COLOR,[Ba]:r.SRC_ALPHA,[m_]:r.SRC_ALPHA_SATURATE,[f_]:r.DST_COLOR,[h_]:r.DST_ALPHA,[u_]:r.ONE_MINUS_SRC_COLOR,[za]:r.ONE_MINUS_SRC_ALPHA,[p_]:r.ONE_MINUS_DST_COLOR,[d_]:r.ONE_MINUS_DST_ALPHA,[__]:r.CONSTANT_COLOR,[g_]:r.ONE_MINUS_CONSTANT_COLOR,[v_]:r.CONSTANT_ALPHA,[x_]:r.ONE_MINUS_CONSTANT_ALPHA};function xt(V,Se,Te,Le,G,k,De,Ke,pt,rt){if(V===ai){C===!0&&(oe(r.BLEND),C=!1);return}if(C===!1&&(he(r.BLEND),C=!0),V!==n_){if(V!==E||rt!==P){if((m!==bi||L!==bi)&&(r.blendEquation(r.FUNC_ADD),m=bi,L=bi),rt)switch(V){case Qi:r.blendFuncSeparate(r.ONE,r.ONE_MINUS_SRC_ALPHA,r.ONE,r.ONE_MINUS_SRC_ALPHA);break;case Bl:r.blendFunc(r.ONE,r.ONE);break;case zl:r.blendFuncSeparate(r.ZERO,r.ONE_MINUS_SRC_COLOR,r.ZERO,r.ONE);break;case Hl:r.blendFuncSeparate(r.DST_COLOR,r.ONE_MINUS_SRC_ALPHA,r.ZERO,r.ONE);break;default:console.error("THREE.WebGLState: Invalid blending: ",V);break}else switch(V){case Qi:r.blendFuncSeparate(r.SRC_ALPHA,r.ONE_MINUS_SRC_ALPHA,r.ONE,r.ONE_MINUS_SRC_ALPHA);break;case Bl:r.blendFuncSeparate(r.SRC_ALPHA,r.ONE,r.ONE,r.ONE);break;case zl:console.error("THREE.WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case Hl:console.error("THREE.WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:console.error("THREE.WebGLState: Invalid blending: ",V);break}O=null,U=null,B=null,D=null,H.set(0,0,0),q=0,E=V,P=rt}return}G=G||Se,k=k||Te,De=De||Le,(Se!==m||G!==L)&&(r.blendEquationSeparate(bt[Se],bt[G]),m=Se,L=G),(Te!==O||Le!==U||k!==B||De!==D)&&(r.blendFuncSeparate(N[Te],N[Le],N[k],N[De]),O=Te,U=Le,B=k,D=De),(Ke.equals(H)===!1||pt!==q)&&(r.blendColor(Ke.r,Ke.g,Ke.b,pt),H.copy(Ke),q=pt),E=V,P=!1}function Je(V,Se){V.side===jn?oe(r.CULL_FACE):he(r.CULL_FACE);let Te=V.side===cn;Se&&(Te=!Te),qe(Te),V.blending===Qi&&V.transparent===!1?xt(ai):xt(V.blending,V.blendEquation,V.blendSrc,V.blendDst,V.blendEquationAlpha,V.blendSrcAlpha,V.blendDstAlpha,V.blendColor,V.blendAlpha,V.premultipliedAlpha),u.setFunc(V.depthFunc),u.setTest(V.depthTest),u.setMask(V.depthWrite),o.setMask(V.colorWrite);const Le=V.stencilWrite;h.setTest(Le),Le&&(h.setMask(V.stencilWriteMask),h.setFunc(V.stencilFunc,V.stencilRef,V.stencilFuncMask),h.setOp(V.stencilFail,V.stencilZFail,V.stencilZPass)),Fe(V.polygonOffset,V.polygonOffsetFactor,V.polygonOffsetUnits),V.alphaToCoverage===!0?he(r.SAMPLE_ALPHA_TO_COVERAGE):oe(r.SAMPLE_ALPHA_TO_COVERAGE)}function qe(V){T!==V&&(V?r.frontFace(r.CW):r.frontFace(r.CCW),T=V)}function Ne(V){V!==Qm?(he(r.CULL_FACE),V!==z&&(V===kl?r.cullFace(r.BACK):V===e_?r.cullFace(r.FRONT):r.cullFace(r.FRONT_AND_BACK))):oe(r.CULL_FACE),z=V}function Rt(V){V!==K&&(se&&r.lineWidth(V),K=V)}function Fe(V,Se,Te){V?(he(r.POLYGON_OFFSET_FILL),(te!==Se||Q!==Te)&&(r.polygonOffset(Se,Te),te=Se,Q=Te)):oe(r.POLYGON_OFFSET_FILL)}function Ye(V){V?he(r.SCISSOR_TEST):oe(r.SCISSOR_TEST)}function Pt(V){V===void 0&&(V=r.TEXTURE0+ue-1),we!==V&&(r.activeTexture(V),we=V)}function St(V,Se,Te){Te===void 0&&(we===null?Te=r.TEXTURE0+ue-1:Te=we);let Le=Pe[Te];Le===void 0&&(Le={type:void 0,texture:void 0},Pe[Te]=Le),(Le.type!==V||Le.texture!==Se)&&(we!==Te&&(r.activeTexture(Te),we=Te),r.bindTexture(V,Se||ce[V]),Le.type=V,Le.texture=Se)}function I(){const V=Pe[we];V!==void 0&&V.type!==void 0&&(r.bindTexture(V.type,null),V.type=void 0,V.texture=void 0)}function b(){try{r.compressedTexImage2D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function $(){try{r.compressedTexImage3D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function ie(){try{r.texSubImage2D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function fe(){try{r.texSubImage3D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function ae(){try{r.compressedTexSubImage2D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function Ve(){try{r.compressedTexSubImage3D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function Me(){try{r.texStorage2D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function Oe(){try{r.texStorage3D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function ze(){try{r.texImage2D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function Ee(){try{r.texImage3D(...arguments)}catch(V){console.error("THREE.WebGLState:",V)}}function Ce(V){_t.equals(V)===!1&&(r.scissor(V.x,V.y,V.z,V.w),_t.copy(V))}function $e(V){tt.equals(V)===!1&&(r.viewport(V.x,V.y,V.z,V.w),tt.copy(V))}function ke(V,Se){let Te=f.get(Se);Te===void 0&&(Te=new WeakMap,f.set(Se,Te));let Le=Te.get(V);Le===void 0&&(Le=r.getUniformBlockIndex(Se,V.name),Te.set(V,Le))}function be(V,Se){const Le=f.get(Se).get(V);p.get(Se)!==Le&&(r.uniformBlockBinding(Se,Le,V.__bindingPointIndex),p.set(Se,Le))}function et(){r.disable(r.BLEND),r.disable(r.CULL_FACE),r.disable(r.DEPTH_TEST),r.disable(r.POLYGON_OFFSET_FILL),r.disable(r.SCISSOR_TEST),r.disable(r.STENCIL_TEST),r.disable(r.SAMPLE_ALPHA_TO_COVERAGE),r.blendEquation(r.FUNC_ADD),r.blendFunc(r.ONE,r.ZERO),r.blendFuncSeparate(r.ONE,r.ZERO,r.ONE,r.ZERO),r.blendColor(0,0,0,0),r.colorMask(!0,!0,!0,!0),r.clearColor(0,0,0,0),r.depthMask(!0),r.depthFunc(r.LESS),u.setReversed(!1),r.clearDepth(1),r.stencilMask(4294967295),r.stencilFunc(r.ALWAYS,0,4294967295),r.stencilOp(r.KEEP,r.KEEP,r.KEEP),r.clearStencil(0),r.cullFace(r.BACK),r.frontFace(r.CCW),r.polygonOffset(0,0),r.activeTexture(r.TEXTURE0),r.bindFramebuffer(r.FRAMEBUFFER,null),r.bindFramebuffer(r.DRAW_FRAMEBUFFER,null),r.bindFramebuffer(r.READ_FRAMEBUFFER,null),r.useProgram(null),r.lineWidth(1),r.scissor(0,0,r.canvas.width,r.canvas.height),r.viewport(0,0,r.canvas.width,r.canvas.height),g={},we=null,Pe={},v={},x=new WeakMap,y=[],R=null,C=!1,E=null,m=null,O=null,U=null,L=null,B=null,D=null,H=new ft(0,0,0),q=0,P=!1,T=null,z=null,K=null,te=null,Q=null,_t.set(0,0,r.canvas.width,r.canvas.height),tt.set(0,0,r.canvas.width,r.canvas.height),o.reset(),u.reset(),h.reset()}return{buffers:{color:o,depth:u,stencil:h},enable:he,disable:oe,bindFramebuffer:ye,drawBuffers:He,useProgram:ot,setBlending:xt,setMaterial:Je,setFlipSided:qe,setCullFace:Ne,setLineWidth:Rt,setPolygonOffset:Fe,setScissorTest:Ye,activeTexture:Pt,bindTexture:St,unbindTexture:I,compressedTexImage2D:b,compressedTexImage3D:$,texImage2D:ze,texImage3D:Ee,updateUBOMapping:ke,uniformBlockBinding:be,texStorage2D:Me,texStorage3D:Oe,texSubImage2D:ie,texSubImage3D:fe,compressedTexSubImage2D:ae,compressedTexSubImage3D:Ve,scissor:Ce,viewport:$e,reset:et}}function eS(r,e,t,n,a,o,u){const h=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,p=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),f=new nt,g=new WeakMap;let v;const x=new WeakMap;let y=!1;try{y=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function R(I,b){return y?new OffscreenCanvas(I,b):Us("canvas")}function C(I,b,$){let ie=1;const fe=St(I);if((fe.width>$||fe.height>$)&&(ie=$/Math.max(fe.width,fe.height)),ie<1)if(typeof HTMLImageElement<"u"&&I instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&I instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&I instanceof ImageBitmap||typeof VideoFrame<"u"&&I instanceof VideoFrame){const ae=Math.floor(ie*fe.width),Ve=Math.floor(ie*fe.height);v===void 0&&(v=R(ae,Ve));const Me=b?R(ae,Ve):v;return Me.width=ae,Me.height=Ve,Me.getContext("2d").drawImage(I,0,0,ae,Ve),console.warn("THREE.WebGLRenderer: Texture has been resized from ("+fe.width+"x"+fe.height+") to ("+ae+"x"+Ve+")."),Me}else return"data"in I&&console.warn("THREE.WebGLRenderer: Image in DataTexture is too big ("+fe.width+"x"+fe.height+")."),I;return I}function E(I){return I.generateMipmaps}function m(I){r.generateMipmap(I)}function O(I){return I.isWebGLCubeRenderTarget?r.TEXTURE_CUBE_MAP:I.isWebGL3DRenderTarget?r.TEXTURE_3D:I.isWebGLArrayRenderTarget||I.isCompressedArrayTexture?r.TEXTURE_2D_ARRAY:r.TEXTURE_2D}function U(I,b,$,ie,fe=!1){if(I!==null){if(r[I]!==void 0)return r[I];console.warn("THREE.WebGLRenderer: Attempt to use non-existing WebGL internal format '"+I+"'")}let ae=b;if(b===r.RED&&($===r.FLOAT&&(ae=r.R32F),$===r.HALF_FLOAT&&(ae=r.R16F),$===r.UNSIGNED_BYTE&&(ae=r.R8)),b===r.RED_INTEGER&&($===r.UNSIGNED_BYTE&&(ae=r.R8UI),$===r.UNSIGNED_SHORT&&(ae=r.R16UI),$===r.UNSIGNED_INT&&(ae=r.R32UI),$===r.BYTE&&(ae=r.R8I),$===r.SHORT&&(ae=r.R16I),$===r.INT&&(ae=r.R32I)),b===r.RG&&($===r.FLOAT&&(ae=r.RG32F),$===r.HALF_FLOAT&&(ae=r.RG16F),$===r.UNSIGNED_BYTE&&(ae=r.RG8)),b===r.RG_INTEGER&&($===r.UNSIGNED_BYTE&&(ae=r.RG8UI),$===r.UNSIGNED_SHORT&&(ae=r.RG16UI),$===r.UNSIGNED_INT&&(ae=r.RG32UI),$===r.BYTE&&(ae=r.RG8I),$===r.SHORT&&(ae=r.RG16I),$===r.INT&&(ae=r.RG32I)),b===r.RGB_INTEGER&&($===r.UNSIGNED_BYTE&&(ae=r.RGB8UI),$===r.UNSIGNED_SHORT&&(ae=r.RGB16UI),$===r.UNSIGNED_INT&&(ae=r.RGB32UI),$===r.BYTE&&(ae=r.RGB8I),$===r.SHORT&&(ae=r.RGB16I),$===r.INT&&(ae=r.RGB32I)),b===r.RGBA_INTEGER&&($===r.UNSIGNED_BYTE&&(ae=r.RGBA8UI),$===r.UNSIGNED_SHORT&&(ae=r.RGBA16UI),$===r.UNSIGNED_INT&&(ae=r.RGBA32UI),$===r.BYTE&&(ae=r.RGBA8I),$===r.SHORT&&(ae=r.RGBA16I),$===r.INT&&(ae=r.RGBA32I)),b===r.RGB&&($===r.UNSIGNED_INT_5_9_9_9_REV&&(ae=r.RGB9_E5),$===r.UNSIGNED_INT_10F_11F_11F_REV&&(ae=r.R11F_G11F_B10F)),b===r.RGBA){const Ve=fe?Fs:gt.getTransfer(ie);$===r.FLOAT&&(ae=r.RGBA32F),$===r.HALF_FLOAT&&(ae=r.RGBA16F),$===r.UNSIGNED_BYTE&&(ae=Ve===Tt?r.SRGB8_ALPHA8:r.RGBA8),$===r.UNSIGNED_SHORT_4_4_4_4&&(ae=r.RGBA4),$===r.UNSIGNED_SHORT_5_5_5_1&&(ae=r.RGB5_A1)}return(ae===r.R16F||ae===r.R32F||ae===r.RG16F||ae===r.RG32F||ae===r.RGBA16F||ae===r.RGBA32F)&&e.get("EXT_color_buffer_float"),ae}function L(I,b){let $;return I?b===null||b===Pi||b===Sr?$=r.DEPTH24_STENCIL8:b===qn?$=r.DEPTH32F_STENCIL8:b===Er&&($=r.DEPTH24_STENCIL8,console.warn("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):b===null||b===Pi||b===Sr?$=r.DEPTH_COMPONENT24:b===qn?$=r.DEPTH_COMPONENT32F:b===Er&&($=r.DEPTH_COMPONENT16),$}function B(I,b){return E(I)===!0||I.isFramebufferTexture&&I.minFilter!==wn&&I.minFilter!==Ln?Math.log2(Math.max(b.width,b.height))+1:I.mipmaps!==void 0&&I.mipmaps.length>0?I.mipmaps.length:I.isCompressedTexture&&Array.isArray(I.image)?b.mipmaps.length:1}function D(I){const b=I.target;b.removeEventListener("dispose",D),q(b),b.isVideoTexture&&g.delete(b)}function H(I){const b=I.target;b.removeEventListener("dispose",H),T(b)}function q(I){const b=n.get(I);if(b.__webglInit===void 0)return;const $=I.source,ie=x.get($);if(ie){const fe=ie[b.__cacheKey];fe.usedTimes--,fe.usedTimes===0&&P(I),Object.keys(ie).length===0&&x.delete($)}n.remove(I)}function P(I){const b=n.get(I);r.deleteTexture(b.__webglTexture);const $=I.source,ie=x.get($);delete ie[b.__cacheKey],u.memory.textures--}function T(I){const b=n.get(I);if(I.depthTexture&&(I.depthTexture.dispose(),n.remove(I.depthTexture)),I.isWebGLCubeRenderTarget)for(let ie=0;ie<6;ie++){if(Array.isArray(b.__webglFramebuffer[ie]))for(let fe=0;fe<b.__webglFramebuffer[ie].length;fe++)r.deleteFramebuffer(b.__webglFramebuffer[ie][fe]);else r.deleteFramebuffer(b.__webglFramebuffer[ie]);b.__webglDepthbuffer&&r.deleteRenderbuffer(b.__webglDepthbuffer[ie])}else{if(Array.isArray(b.__webglFramebuffer))for(let ie=0;ie<b.__webglFramebuffer.length;ie++)r.deleteFramebuffer(b.__webglFramebuffer[ie]);else r.deleteFramebuffer(b.__webglFramebuffer);if(b.__webglDepthbuffer&&r.deleteRenderbuffer(b.__webglDepthbuffer),b.__webglMultisampledFramebuffer&&r.deleteFramebuffer(b.__webglMultisampledFramebuffer),b.__webglColorRenderbuffer)for(let ie=0;ie<b.__webglColorRenderbuffer.length;ie++)b.__webglColorRenderbuffer[ie]&&r.deleteRenderbuffer(b.__webglColorRenderbuffer[ie]);b.__webglDepthRenderbuffer&&r.deleteRenderbuffer(b.__webglDepthRenderbuffer)}const $=I.textures;for(let ie=0,fe=$.length;ie<fe;ie++){const ae=n.get($[ie]);ae.__webglTexture&&(r.deleteTexture(ae.__webglTexture),u.memory.textures--),n.remove($[ie])}n.remove(I)}let z=0;function K(){z=0}function te(){const I=z;return I>=a.maxTextures&&console.warn("THREE.WebGLTextures: Trying to use "+I+" texture units while this GPU supports only "+a.maxTextures),z+=1,I}function Q(I){const b=[];return b.push(I.wrapS),b.push(I.wrapT),b.push(I.wrapR||0),b.push(I.magFilter),b.push(I.minFilter),b.push(I.anisotropy),b.push(I.internalFormat),b.push(I.format),b.push(I.type),b.push(I.generateMipmaps),b.push(I.premultiplyAlpha),b.push(I.flipY),b.push(I.unpackAlignment),b.push(I.colorSpace),b.join()}function ue(I,b){const $=n.get(I);if(I.isVideoTexture&&Ye(I),I.isRenderTargetTexture===!1&&I.isExternalTexture!==!0&&I.version>0&&$.__version!==I.version){const ie=I.image;if(ie===null)console.warn("THREE.WebGLRenderer: Texture marked for update but no image data found.");else if(ie.complete===!1)console.warn("THREE.WebGLRenderer: Texture marked for update but image is incomplete");else{ce($,I,b);return}}else I.isExternalTexture&&($.__webglTexture=I.sourceTexture?I.sourceTexture:null);t.bindTexture(r.TEXTURE_2D,$.__webglTexture,r.TEXTURE0+b)}function se(I,b){const $=n.get(I);if(I.isRenderTargetTexture===!1&&I.version>0&&$.__version!==I.version){ce($,I,b);return}t.bindTexture(r.TEXTURE_2D_ARRAY,$.__webglTexture,r.TEXTURE0+b)}function ve(I,b){const $=n.get(I);if(I.isRenderTargetTexture===!1&&I.version>0&&$.__version!==I.version){ce($,I,b);return}t.bindTexture(r.TEXTURE_3D,$.__webglTexture,r.TEXTURE0+b)}function ne(I,b){const $=n.get(I);if(I.version>0&&$.__version!==I.version){he($,I,b);return}t.bindTexture(r.TEXTURE_CUBE_MAP,$.__webglTexture,r.TEXTURE0+b)}const we={[Ls]:r.REPEAT,[Ri]:r.CLAMP_TO_EDGE,[Ka]:r.MIRRORED_REPEAT},Pe={[wn]:r.NEAREST,[C_]:r.NEAREST_MIPMAP_NEAREST,[ns]:r.NEAREST_MIPMAP_LINEAR,[Ln]:r.LINEAR,[oa]:r.LINEAR_MIPMAP_NEAREST,[Ci]:r.LINEAR_MIPMAP_LINEAR},Be={[F_]:r.NEVER,[B_]:r.ALWAYS,[I_]:r.LESS,[ru]:r.LEQUAL,[U_]:r.EQUAL,[k_]:r.GEQUAL,[N_]:r.GREATER,[O_]:r.NOTEQUAL};function Ze(I,b){if(b.type===qn&&e.has("OES_texture_float_linear")===!1&&(b.magFilter===Ln||b.magFilter===oa||b.magFilter===ns||b.magFilter===Ci||b.minFilter===Ln||b.minFilter===oa||b.minFilter===ns||b.minFilter===Ci)&&console.warn("THREE.WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),r.texParameteri(I,r.TEXTURE_WRAP_S,we[b.wrapS]),r.texParameteri(I,r.TEXTURE_WRAP_T,we[b.wrapT]),(I===r.TEXTURE_3D||I===r.TEXTURE_2D_ARRAY)&&r.texParameteri(I,r.TEXTURE_WRAP_R,we[b.wrapR]),r.texParameteri(I,r.TEXTURE_MAG_FILTER,Pe[b.magFilter]),r.texParameteri(I,r.TEXTURE_MIN_FILTER,Pe[b.minFilter]),b.compareFunction&&(r.texParameteri(I,r.TEXTURE_COMPARE_MODE,r.COMPARE_REF_TO_TEXTURE),r.texParameteri(I,r.TEXTURE_COMPARE_FUNC,Be[b.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(b.magFilter===wn||b.minFilter!==ns&&b.minFilter!==Ci||b.type===qn&&e.has("OES_texture_float_linear")===!1)return;if(b.anisotropy>1||n.get(b).__currentAnisotropy){const $=e.get("EXT_texture_filter_anisotropic");r.texParameterf(I,$.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(b.anisotropy,a.getMaxAnisotropy())),n.get(b).__currentAnisotropy=b.anisotropy}}}function _t(I,b){let $=!1;I.__webglInit===void 0&&(I.__webglInit=!0,b.addEventListener("dispose",D));const ie=b.source;let fe=x.get(ie);fe===void 0&&(fe={},x.set(ie,fe));const ae=Q(b);if(ae!==I.__cacheKey){fe[ae]===void 0&&(fe[ae]={texture:r.createTexture(),usedTimes:0},u.memory.textures++,$=!0),fe[ae].usedTimes++;const Ve=fe[I.__cacheKey];Ve!==void 0&&(fe[I.__cacheKey].usedTimes--,Ve.usedTimes===0&&P(b)),I.__cacheKey=ae,I.__webglTexture=fe[ae].texture}return $}function tt(I,b,$){return Math.floor(Math.floor(I/$)/b)}function Qe(I,b,$,ie){const ae=I.updateRanges;if(ae.length===0)t.texSubImage2D(r.TEXTURE_2D,0,0,0,b.width,b.height,$,ie,b.data);else{ae.sort((Ee,Ce)=>Ee.start-Ce.start);let Ve=0;for(let Ee=1;Ee<ae.length;Ee++){const Ce=ae[Ve],$e=ae[Ee],ke=Ce.start+Ce.count,be=tt($e.start,b.width,4),et=tt(Ce.start,b.width,4);$e.start<=ke+1&&be===et&&tt($e.start+$e.count-1,b.width,4)===be?Ce.count=Math.max(Ce.count,$e.start+$e.count-Ce.start):(++Ve,ae[Ve]=$e)}ae.length=Ve+1;const Me=r.getParameter(r.UNPACK_ROW_LENGTH),Oe=r.getParameter(r.UNPACK_SKIP_PIXELS),ze=r.getParameter(r.UNPACK_SKIP_ROWS);r.pixelStorei(r.UNPACK_ROW_LENGTH,b.width);for(let Ee=0,Ce=ae.length;Ee<Ce;Ee++){const $e=ae[Ee],ke=Math.floor($e.start/4),be=Math.ceil($e.count/4),et=ke%b.width,V=Math.floor(ke/b.width),Se=be,Te=1;r.pixelStorei(r.UNPACK_SKIP_PIXELS,et),r.pixelStorei(r.UNPACK_SKIP_ROWS,V),t.texSubImage2D(r.TEXTURE_2D,0,et,V,Se,Te,$,ie,b.data)}I.clearUpdateRanges(),r.pixelStorei(r.UNPACK_ROW_LENGTH,Me),r.pixelStorei(r.UNPACK_SKIP_PIXELS,Oe),r.pixelStorei(r.UNPACK_SKIP_ROWS,ze)}}function ce(I,b,$){let ie=r.TEXTURE_2D;(b.isDataArrayTexture||b.isCompressedArrayTexture)&&(ie=r.TEXTURE_2D_ARRAY),b.isData3DTexture&&(ie=r.TEXTURE_3D);const fe=_t(I,b),ae=b.source;t.bindTexture(ie,I.__webglTexture,r.TEXTURE0+$);const Ve=n.get(ae);if(ae.version!==Ve.__version||fe===!0){t.activeTexture(r.TEXTURE0+$);const Me=gt.getPrimaries(gt.workingColorSpace),Oe=b.colorSpace===si?null:gt.getPrimaries(b.colorSpace),ze=b.colorSpace===si||Me===Oe?r.NONE:r.BROWSER_DEFAULT_WEBGL;r.pixelStorei(r.UNPACK_FLIP_Y_WEBGL,b.flipY),r.pixelStorei(r.UNPACK_PREMULTIPLY_ALPHA_WEBGL,b.premultiplyAlpha),r.pixelStorei(r.UNPACK_ALIGNMENT,b.unpackAlignment),r.pixelStorei(r.UNPACK_COLORSPACE_CONVERSION_WEBGL,ze);let Ee=C(b.image,!1,a.maxTextureSize);Ee=Pt(b,Ee);const Ce=o.convert(b.format,b.colorSpace),$e=o.convert(b.type);let ke=U(b.internalFormat,Ce,$e,b.colorSpace,b.isVideoTexture);Ze(ie,b);let be;const et=b.mipmaps,V=b.isVideoTexture!==!0,Se=Ve.__version===void 0||fe===!0,Te=ae.dataReady,Le=B(b,Ee);if(b.isDepthTexture)ke=L(b.format===Mr,b.type),Se&&(V?t.texStorage2D(r.TEXTURE_2D,1,ke,Ee.width,Ee.height):t.texImage2D(r.TEXTURE_2D,0,ke,Ee.width,Ee.height,0,Ce,$e,null));else if(b.isDataTexture)if(et.length>0){V&&Se&&t.texStorage2D(r.TEXTURE_2D,Le,ke,et[0].width,et[0].height);for(let G=0,k=et.length;G<k;G++)be=et[G],V?Te&&t.texSubImage2D(r.TEXTURE_2D,G,0,0,be.width,be.height,Ce,$e,be.data):t.texImage2D(r.TEXTURE_2D,G,ke,be.width,be.height,0,Ce,$e,be.data);b.generateMipmaps=!1}else V?(Se&&t.texStorage2D(r.TEXTURE_2D,Le,ke,Ee.width,Ee.height),Te&&Qe(b,Ee,Ce,$e)):t.texImage2D(r.TEXTURE_2D,0,ke,Ee.width,Ee.height,0,Ce,$e,Ee.data);else if(b.isCompressedTexture)if(b.isCompressedArrayTexture){V&&Se&&t.texStorage3D(r.TEXTURE_2D_ARRAY,Le,ke,et[0].width,et[0].height,Ee.depth);for(let G=0,k=et.length;G<k;G++)if(be=et[G],b.format!==Tn)if(Ce!==null)if(V){if(Te)if(b.layerUpdates.size>0){const De=dc(be.width,be.height,b.format,b.type);for(const Ke of b.layerUpdates){const pt=be.data.subarray(Ke*De/be.data.BYTES_PER_ELEMENT,(Ke+1)*De/be.data.BYTES_PER_ELEMENT);t.compressedTexSubImage3D(r.TEXTURE_2D_ARRAY,G,0,0,Ke,be.width,be.height,1,Ce,pt)}b.clearLayerUpdates()}else t.compressedTexSubImage3D(r.TEXTURE_2D_ARRAY,G,0,0,0,be.width,be.height,Ee.depth,Ce,be.data)}else t.compressedTexImage3D(r.TEXTURE_2D_ARRAY,G,ke,be.width,be.height,Ee.depth,0,be.data,0,0);else console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else V?Te&&t.texSubImage3D(r.TEXTURE_2D_ARRAY,G,0,0,0,be.width,be.height,Ee.depth,Ce,$e,be.data):t.texImage3D(r.TEXTURE_2D_ARRAY,G,ke,be.width,be.height,Ee.depth,0,Ce,$e,be.data)}else{V&&Se&&t.texStorage2D(r.TEXTURE_2D,Le,ke,et[0].width,et[0].height);for(let G=0,k=et.length;G<k;G++)be=et[G],b.format!==Tn?Ce!==null?V?Te&&t.compressedTexSubImage2D(r.TEXTURE_2D,G,0,0,be.width,be.height,Ce,be.data):t.compressedTexImage2D(r.TEXTURE_2D,G,ke,be.width,be.height,0,be.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):V?Te&&t.texSubImage2D(r.TEXTURE_2D,G,0,0,be.width,be.height,Ce,$e,be.data):t.texImage2D(r.TEXTURE_2D,G,ke,be.width,be.height,0,Ce,$e,be.data)}else if(b.isDataArrayTexture)if(V){if(Se&&t.texStorage3D(r.TEXTURE_2D_ARRAY,Le,ke,Ee.width,Ee.height,Ee.depth),Te)if(b.layerUpdates.size>0){const G=dc(Ee.width,Ee.height,b.format,b.type);for(const k of b.layerUpdates){const De=Ee.data.subarray(k*G/Ee.data.BYTES_PER_ELEMENT,(k+1)*G/Ee.data.BYTES_PER_ELEMENT);t.texSubImage3D(r.TEXTURE_2D_ARRAY,0,0,0,k,Ee.width,Ee.height,1,Ce,$e,De)}b.clearLayerUpdates()}else t.texSubImage3D(r.TEXTURE_2D_ARRAY,0,0,0,0,Ee.width,Ee.height,Ee.depth,Ce,$e,Ee.data)}else t.texImage3D(r.TEXTURE_2D_ARRAY,0,ke,Ee.width,Ee.height,Ee.depth,0,Ce,$e,Ee.data);else if(b.isData3DTexture)V?(Se&&t.texStorage3D(r.TEXTURE_3D,Le,ke,Ee.width,Ee.height,Ee.depth),Te&&t.texSubImage3D(r.TEXTURE_3D,0,0,0,0,Ee.width,Ee.height,Ee.depth,Ce,$e,Ee.data)):t.texImage3D(r.TEXTURE_3D,0,ke,Ee.width,Ee.height,Ee.depth,0,Ce,$e,Ee.data);else if(b.isFramebufferTexture){if(Se)if(V)t.texStorage2D(r.TEXTURE_2D,Le,ke,Ee.width,Ee.height);else{let G=Ee.width,k=Ee.height;for(let De=0;De<Le;De++)t.texImage2D(r.TEXTURE_2D,De,ke,G,k,0,Ce,$e,null),G>>=1,k>>=1}}else if(et.length>0){if(V&&Se){const G=St(et[0]);t.texStorage2D(r.TEXTURE_2D,Le,ke,G.width,G.height)}for(let G=0,k=et.length;G<k;G++)be=et[G],V?Te&&t.texSubImage2D(r.TEXTURE_2D,G,0,0,Ce,$e,be):t.texImage2D(r.TEXTURE_2D,G,ke,Ce,$e,be);b.generateMipmaps=!1}else if(V){if(Se){const G=St(Ee);t.texStorage2D(r.TEXTURE_2D,Le,ke,G.width,G.height)}Te&&t.texSubImage2D(r.TEXTURE_2D,0,0,0,Ce,$e,Ee)}else t.texImage2D(r.TEXTURE_2D,0,ke,Ce,$e,Ee);E(b)&&m(ie),Ve.__version=ae.version,b.onUpdate&&b.onUpdate(b)}I.__version=b.version}function he(I,b,$){if(b.image.length!==6)return;const ie=_t(I,b),fe=b.source;t.bindTexture(r.TEXTURE_CUBE_MAP,I.__webglTexture,r.TEXTURE0+$);const ae=n.get(fe);if(fe.version!==ae.__version||ie===!0){t.activeTexture(r.TEXTURE0+$);const Ve=gt.getPrimaries(gt.workingColorSpace),Me=b.colorSpace===si?null:gt.getPrimaries(b.colorSpace),Oe=b.colorSpace===si||Ve===Me?r.NONE:r.BROWSER_DEFAULT_WEBGL;r.pixelStorei(r.UNPACK_FLIP_Y_WEBGL,b.flipY),r.pixelStorei(r.UNPACK_PREMULTIPLY_ALPHA_WEBGL,b.premultiplyAlpha),r.pixelStorei(r.UNPACK_ALIGNMENT,b.unpackAlignment),r.pixelStorei(r.UNPACK_COLORSPACE_CONVERSION_WEBGL,Oe);const ze=b.isCompressedTexture||b.image[0].isCompressedTexture,Ee=b.image[0]&&b.image[0].isDataTexture,Ce=[];for(let k=0;k<6;k++)!ze&&!Ee?Ce[k]=C(b.image[k],!0,a.maxCubemapSize):Ce[k]=Ee?b.image[k].image:b.image[k],Ce[k]=Pt(b,Ce[k]);const $e=Ce[0],ke=o.convert(b.format,b.colorSpace),be=o.convert(b.type),et=U(b.internalFormat,ke,be,b.colorSpace),V=b.isVideoTexture!==!0,Se=ae.__version===void 0||ie===!0,Te=fe.dataReady;let Le=B(b,$e);Ze(r.TEXTURE_CUBE_MAP,b);let G;if(ze){V&&Se&&t.texStorage2D(r.TEXTURE_CUBE_MAP,Le,et,$e.width,$e.height);for(let k=0;k<6;k++){G=Ce[k].mipmaps;for(let De=0;De<G.length;De++){const Ke=G[De];b.format!==Tn?ke!==null?V?Te&&t.compressedTexSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De,0,0,Ke.width,Ke.height,ke,Ke.data):t.compressedTexImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De,et,Ke.width,Ke.height,0,Ke.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):V?Te&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De,0,0,Ke.width,Ke.height,ke,be,Ke.data):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De,et,Ke.width,Ke.height,0,ke,be,Ke.data)}}}else{if(G=b.mipmaps,V&&Se){G.length>0&&Le++;const k=St(Ce[0]);t.texStorage2D(r.TEXTURE_CUBE_MAP,Le,et,k.width,k.height)}for(let k=0;k<6;k++)if(Ee){V?Te&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,0,0,0,Ce[k].width,Ce[k].height,ke,be,Ce[k].data):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,0,et,Ce[k].width,Ce[k].height,0,ke,be,Ce[k].data);for(let De=0;De<G.length;De++){const pt=G[De].image[k].image;V?Te&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De+1,0,0,pt.width,pt.height,ke,be,pt.data):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De+1,et,pt.width,pt.height,0,ke,be,pt.data)}}else{V?Te&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,0,0,0,ke,be,Ce[k]):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,0,et,ke,be,Ce[k]);for(let De=0;De<G.length;De++){const Ke=G[De];V?Te&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De+1,0,0,ke,be,Ke.image[k]):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+k,De+1,et,ke,be,Ke.image[k])}}}E(b)&&m(r.TEXTURE_CUBE_MAP),ae.__version=fe.version,b.onUpdate&&b.onUpdate(b)}I.__version=b.version}function oe(I,b,$,ie,fe,ae){const Ve=o.convert($.format,$.colorSpace),Me=o.convert($.type),Oe=U($.internalFormat,Ve,Me,$.colorSpace),ze=n.get(b),Ee=n.get($);if(Ee.__renderTarget=b,!ze.__hasExternalTextures){const Ce=Math.max(1,b.width>>ae),$e=Math.max(1,b.height>>ae);fe===r.TEXTURE_3D||fe===r.TEXTURE_2D_ARRAY?t.texImage3D(fe,ae,Oe,Ce,$e,b.depth,0,Ve,Me,null):t.texImage2D(fe,ae,Oe,Ce,$e,0,Ve,Me,null)}t.bindFramebuffer(r.FRAMEBUFFER,I),Fe(b)?h.framebufferTexture2DMultisampleEXT(r.FRAMEBUFFER,ie,fe,Ee.__webglTexture,0,Rt(b)):(fe===r.TEXTURE_2D||fe>=r.TEXTURE_CUBE_MAP_POSITIVE_X&&fe<=r.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&r.framebufferTexture2D(r.FRAMEBUFFER,ie,fe,Ee.__webglTexture,ae),t.bindFramebuffer(r.FRAMEBUFFER,null)}function ye(I,b,$){if(r.bindRenderbuffer(r.RENDERBUFFER,I),b.depthBuffer){const ie=b.depthTexture,fe=ie&&ie.isDepthTexture?ie.type:null,ae=L(b.stencilBuffer,fe),Ve=b.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,Me=Rt(b);Fe(b)?h.renderbufferStorageMultisampleEXT(r.RENDERBUFFER,Me,ae,b.width,b.height):$?r.renderbufferStorageMultisample(r.RENDERBUFFER,Me,ae,b.width,b.height):r.renderbufferStorage(r.RENDERBUFFER,ae,b.width,b.height),r.framebufferRenderbuffer(r.FRAMEBUFFER,Ve,r.RENDERBUFFER,I)}else{const ie=b.textures;for(let fe=0;fe<ie.length;fe++){const ae=ie[fe],Ve=o.convert(ae.format,ae.colorSpace),Me=o.convert(ae.type),Oe=U(ae.internalFormat,Ve,Me,ae.colorSpace),ze=Rt(b);$&&Fe(b)===!1?r.renderbufferStorageMultisample(r.RENDERBUFFER,ze,Oe,b.width,b.height):Fe(b)?h.renderbufferStorageMultisampleEXT(r.RENDERBUFFER,ze,Oe,b.width,b.height):r.renderbufferStorage(r.RENDERBUFFER,Oe,b.width,b.height)}}r.bindRenderbuffer(r.RENDERBUFFER,null)}function He(I,b){if(b&&b.isWebGLCubeRenderTarget)throw new Error("Depth Texture with cube render targets is not supported");if(t.bindFramebuffer(r.FRAMEBUFFER,I),!(b.depthTexture&&b.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");const ie=n.get(b.depthTexture);ie.__renderTarget=b,(!ie.__webglTexture||b.depthTexture.image.width!==b.width||b.depthTexture.image.height!==b.height)&&(b.depthTexture.image.width=b.width,b.depthTexture.image.height=b.height,b.depthTexture.needsUpdate=!0),ue(b.depthTexture,0);const fe=ie.__webglTexture,ae=Rt(b);if(b.depthTexture.format===yr)Fe(b)?h.framebufferTexture2DMultisampleEXT(r.FRAMEBUFFER,r.DEPTH_ATTACHMENT,r.TEXTURE_2D,fe,0,ae):r.framebufferTexture2D(r.FRAMEBUFFER,r.DEPTH_ATTACHMENT,r.TEXTURE_2D,fe,0);else if(b.depthTexture.format===Mr)Fe(b)?h.framebufferTexture2DMultisampleEXT(r.FRAMEBUFFER,r.DEPTH_STENCIL_ATTACHMENT,r.TEXTURE_2D,fe,0,ae):r.framebufferTexture2D(r.FRAMEBUFFER,r.DEPTH_STENCIL_ATTACHMENT,r.TEXTURE_2D,fe,0);else throw new Error("Unknown depthTexture format")}function ot(I){const b=n.get(I),$=I.isWebGLCubeRenderTarget===!0;if(b.__boundDepthTexture!==I.depthTexture){const ie=I.depthTexture;if(b.__depthDisposeCallback&&b.__depthDisposeCallback(),ie){const fe=()=>{delete b.__boundDepthTexture,delete b.__depthDisposeCallback,ie.removeEventListener("dispose",fe)};ie.addEventListener("dispose",fe),b.__depthDisposeCallback=fe}b.__boundDepthTexture=ie}if(I.depthTexture&&!b.__autoAllocateDepthBuffer){if($)throw new Error("target.depthTexture not supported in Cube render targets");const ie=I.texture.mipmaps;ie&&ie.length>0?He(b.__webglFramebuffer[0],I):He(b.__webglFramebuffer,I)}else if($){b.__webglDepthbuffer=[];for(let ie=0;ie<6;ie++)if(t.bindFramebuffer(r.FRAMEBUFFER,b.__webglFramebuffer[ie]),b.__webglDepthbuffer[ie]===void 0)b.__webglDepthbuffer[ie]=r.createRenderbuffer(),ye(b.__webglDepthbuffer[ie],I,!1);else{const fe=I.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,ae=b.__webglDepthbuffer[ie];r.bindRenderbuffer(r.RENDERBUFFER,ae),r.framebufferRenderbuffer(r.FRAMEBUFFER,fe,r.RENDERBUFFER,ae)}}else{const ie=I.texture.mipmaps;if(ie&&ie.length>0?t.bindFramebuffer(r.FRAMEBUFFER,b.__webglFramebuffer[0]):t.bindFramebuffer(r.FRAMEBUFFER,b.__webglFramebuffer),b.__webglDepthbuffer===void 0)b.__webglDepthbuffer=r.createRenderbuffer(),ye(b.__webglDepthbuffer,I,!1);else{const fe=I.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,ae=b.__webglDepthbuffer;r.bindRenderbuffer(r.RENDERBUFFER,ae),r.framebufferRenderbuffer(r.FRAMEBUFFER,fe,r.RENDERBUFFER,ae)}}t.bindFramebuffer(r.FRAMEBUFFER,null)}function bt(I,b,$){const ie=n.get(I);b!==void 0&&oe(ie.__webglFramebuffer,I,I.texture,r.COLOR_ATTACHMENT0,r.TEXTURE_2D,0),$!==void 0&&ot(I)}function N(I){const b=I.texture,$=n.get(I),ie=n.get(b);I.addEventListener("dispose",H);const fe=I.textures,ae=I.isWebGLCubeRenderTarget===!0,Ve=fe.length>1;if(Ve||(ie.__webglTexture===void 0&&(ie.__webglTexture=r.createTexture()),ie.__version=b.version,u.memory.textures++),ae){$.__webglFramebuffer=[];for(let Me=0;Me<6;Me++)if(b.mipmaps&&b.mipmaps.length>0){$.__webglFramebuffer[Me]=[];for(let Oe=0;Oe<b.mipmaps.length;Oe++)$.__webglFramebuffer[Me][Oe]=r.createFramebuffer()}else $.__webglFramebuffer[Me]=r.createFramebuffer()}else{if(b.mipmaps&&b.mipmaps.length>0){$.__webglFramebuffer=[];for(let Me=0;Me<b.mipmaps.length;Me++)$.__webglFramebuffer[Me]=r.createFramebuffer()}else $.__webglFramebuffer=r.createFramebuffer();if(Ve)for(let Me=0,Oe=fe.length;Me<Oe;Me++){const ze=n.get(fe[Me]);ze.__webglTexture===void 0&&(ze.__webglTexture=r.createTexture(),u.memory.textures++)}if(I.samples>0&&Fe(I)===!1){$.__webglMultisampledFramebuffer=r.createFramebuffer(),$.__webglColorRenderbuffer=[],t.bindFramebuffer(r.FRAMEBUFFER,$.__webglMultisampledFramebuffer);for(let Me=0;Me<fe.length;Me++){const Oe=fe[Me];$.__webglColorRenderbuffer[Me]=r.createRenderbuffer(),r.bindRenderbuffer(r.RENDERBUFFER,$.__webglColorRenderbuffer[Me]);const ze=o.convert(Oe.format,Oe.colorSpace),Ee=o.convert(Oe.type),Ce=U(Oe.internalFormat,ze,Ee,Oe.colorSpace,I.isXRRenderTarget===!0),$e=Rt(I);r.renderbufferStorageMultisample(r.RENDERBUFFER,$e,Ce,I.width,I.height),r.framebufferRenderbuffer(r.FRAMEBUFFER,r.COLOR_ATTACHMENT0+Me,r.RENDERBUFFER,$.__webglColorRenderbuffer[Me])}r.bindRenderbuffer(r.RENDERBUFFER,null),I.depthBuffer&&($.__webglDepthRenderbuffer=r.createRenderbuffer(),ye($.__webglDepthRenderbuffer,I,!0)),t.bindFramebuffer(r.FRAMEBUFFER,null)}}if(ae){t.bindTexture(r.TEXTURE_CUBE_MAP,ie.__webglTexture),Ze(r.TEXTURE_CUBE_MAP,b);for(let Me=0;Me<6;Me++)if(b.mipmaps&&b.mipmaps.length>0)for(let Oe=0;Oe<b.mipmaps.length;Oe++)oe($.__webglFramebuffer[Me][Oe],I,b,r.COLOR_ATTACHMENT0,r.TEXTURE_CUBE_MAP_POSITIVE_X+Me,Oe);else oe($.__webglFramebuffer[Me],I,b,r.COLOR_ATTACHMENT0,r.TEXTURE_CUBE_MAP_POSITIVE_X+Me,0);E(b)&&m(r.TEXTURE_CUBE_MAP),t.unbindTexture()}else if(Ve){for(let Me=0,Oe=fe.length;Me<Oe;Me++){const ze=fe[Me],Ee=n.get(ze);let Ce=r.TEXTURE_2D;(I.isWebGL3DRenderTarget||I.isWebGLArrayRenderTarget)&&(Ce=I.isWebGL3DRenderTarget?r.TEXTURE_3D:r.TEXTURE_2D_ARRAY),t.bindTexture(Ce,Ee.__webglTexture),Ze(Ce,ze),oe($.__webglFramebuffer,I,ze,r.COLOR_ATTACHMENT0+Me,Ce,0),E(ze)&&m(Ce)}t.unbindTexture()}else{let Me=r.TEXTURE_2D;if((I.isWebGL3DRenderTarget||I.isWebGLArrayRenderTarget)&&(Me=I.isWebGL3DRenderTarget?r.TEXTURE_3D:r.TEXTURE_2D_ARRAY),t.bindTexture(Me,ie.__webglTexture),Ze(Me,b),b.mipmaps&&b.mipmaps.length>0)for(let Oe=0;Oe<b.mipmaps.length;Oe++)oe($.__webglFramebuffer[Oe],I,b,r.COLOR_ATTACHMENT0,Me,Oe);else oe($.__webglFramebuffer,I,b,r.COLOR_ATTACHMENT0,Me,0);E(b)&&m(Me),t.unbindTexture()}I.depthBuffer&&ot(I)}function xt(I){const b=I.textures;for(let $=0,ie=b.length;$<ie;$++){const fe=b[$];if(E(fe)){const ae=O(I),Ve=n.get(fe).__webglTexture;t.bindTexture(ae,Ve),m(ae),t.unbindTexture()}}}const Je=[],qe=[];function Ne(I){if(I.samples>0){if(Fe(I)===!1){const b=I.textures,$=I.width,ie=I.height;let fe=r.COLOR_BUFFER_BIT;const ae=I.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,Ve=n.get(I),Me=b.length>1;if(Me)for(let ze=0;ze<b.length;ze++)t.bindFramebuffer(r.FRAMEBUFFER,Ve.__webglMultisampledFramebuffer),r.framebufferRenderbuffer(r.FRAMEBUFFER,r.COLOR_ATTACHMENT0+ze,r.RENDERBUFFER,null),t.bindFramebuffer(r.FRAMEBUFFER,Ve.__webglFramebuffer),r.framebufferTexture2D(r.DRAW_FRAMEBUFFER,r.COLOR_ATTACHMENT0+ze,r.TEXTURE_2D,null,0);t.bindFramebuffer(r.READ_FRAMEBUFFER,Ve.__webglMultisampledFramebuffer);const Oe=I.texture.mipmaps;Oe&&Oe.length>0?t.bindFramebuffer(r.DRAW_FRAMEBUFFER,Ve.__webglFramebuffer[0]):t.bindFramebuffer(r.DRAW_FRAMEBUFFER,Ve.__webglFramebuffer);for(let ze=0;ze<b.length;ze++){if(I.resolveDepthBuffer&&(I.depthBuffer&&(fe|=r.DEPTH_BUFFER_BIT),I.stencilBuffer&&I.resolveStencilBuffer&&(fe|=r.STENCIL_BUFFER_BIT)),Me){r.framebufferRenderbuffer(r.READ_FRAMEBUFFER,r.COLOR_ATTACHMENT0,r.RENDERBUFFER,Ve.__webglColorRenderbuffer[ze]);const Ee=n.get(b[ze]).__webglTexture;r.framebufferTexture2D(r.DRAW_FRAMEBUFFER,r.COLOR_ATTACHMENT0,r.TEXTURE_2D,Ee,0)}r.blitFramebuffer(0,0,$,ie,0,0,$,ie,fe,r.NEAREST),p===!0&&(Je.length=0,qe.length=0,Je.push(r.COLOR_ATTACHMENT0+ze),I.depthBuffer&&I.resolveDepthBuffer===!1&&(Je.push(ae),qe.push(ae),r.invalidateFramebuffer(r.DRAW_FRAMEBUFFER,qe)),r.invalidateFramebuffer(r.READ_FRAMEBUFFER,Je))}if(t.bindFramebuffer(r.READ_FRAMEBUFFER,null),t.bindFramebuffer(r.DRAW_FRAMEBUFFER,null),Me)for(let ze=0;ze<b.length;ze++){t.bindFramebuffer(r.FRAMEBUFFER,Ve.__webglMultisampledFramebuffer),r.framebufferRenderbuffer(r.FRAMEBUFFER,r.COLOR_ATTACHMENT0+ze,r.RENDERBUFFER,Ve.__webglColorRenderbuffer[ze]);const Ee=n.get(b[ze]).__webglTexture;t.bindFramebuffer(r.FRAMEBUFFER,Ve.__webglFramebuffer),r.framebufferTexture2D(r.DRAW_FRAMEBUFFER,r.COLOR_ATTACHMENT0+ze,r.TEXTURE_2D,Ee,0)}t.bindFramebuffer(r.DRAW_FRAMEBUFFER,Ve.__webglMultisampledFramebuffer)}else if(I.depthBuffer&&I.resolveDepthBuffer===!1&&p){const b=I.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT;r.invalidateFramebuffer(r.DRAW_FRAMEBUFFER,[b])}}}function Rt(I){return Math.min(a.maxSamples,I.samples)}function Fe(I){const b=n.get(I);return I.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&b.__useRenderToTexture!==!1}function Ye(I){const b=u.render.frame;g.get(I)!==b&&(g.set(I,b),I.update())}function Pt(I,b){const $=I.colorSpace,ie=I.format,fe=I.type;return I.isCompressedTexture===!0||I.isVideoTexture===!0||$!==rr&&$!==si&&(gt.getTransfer($)===Tt?(ie!==Tn||fe!==Un)&&console.warn("THREE.WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):console.error("THREE.WebGLTextures: Unsupported texture color space:",$)),b}function St(I){return typeof HTMLImageElement<"u"&&I instanceof HTMLImageElement?(f.width=I.naturalWidth||I.width,f.height=I.naturalHeight||I.height):typeof VideoFrame<"u"&&I instanceof VideoFrame?(f.width=I.displayWidth,f.height=I.displayHeight):(f.width=I.width,f.height=I.height),f}this.allocateTextureUnit=te,this.resetTextureUnits=K,this.setTexture2D=ue,this.setTexture2DArray=se,this.setTexture3D=ve,this.setTextureCube=ne,this.rebindTextures=bt,this.setupRenderTarget=N,this.updateRenderTargetMipmap=xt,this.updateMultisampleRenderTarget=Ne,this.setupDepthRenderbuffer=ot,this.setupFrameBufferTexture=oe,this.useMultisampledRTT=Fe}function tS(r,e){function t(n,a=si){let o;const u=gt.getTransfer(a);if(n===Un)return r.UNSIGNED_BYTE;if(n===Lo)return r.UNSIGNED_SHORT_4_4_4_4;if(n===Fo)return r.UNSIGNED_SHORT_5_5_5_1;if(n===Zc)return r.UNSIGNED_INT_5_9_9_9_REV;if(n===Jc)return r.UNSIGNED_INT_10F_11F_11F_REV;if(n===Yc)return r.BYTE;if(n===Kc)return r.SHORT;if(n===Er)return r.UNSIGNED_SHORT;if(n===Do)return r.INT;if(n===Pi)return r.UNSIGNED_INT;if(n===qn)return r.FLOAT;if(n===Cr)return r.HALF_FLOAT;if(n===Qc)return r.ALPHA;if(n===eu)return r.RGB;if(n===Tn)return r.RGBA;if(n===yr)return r.DEPTH_COMPONENT;if(n===Mr)return r.DEPTH_STENCIL;if(n===tu)return r.RED;if(n===Io)return r.RED_INTEGER;if(n===nu)return r.RG;if(n===Uo)return r.RG_INTEGER;if(n===No)return r.RGBA_INTEGER;if(n===ws||n===bs||n===As||n===Rs)if(u===Tt)if(o=e.get("WEBGL_compressed_texture_s3tc_srgb"),o!==null){if(n===ws)return o.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(n===bs)return o.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(n===As)return o.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(n===Rs)return o.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(o=e.get("WEBGL_compressed_texture_s3tc"),o!==null){if(n===ws)return o.COMPRESSED_RGB_S3TC_DXT1_EXT;if(n===bs)return o.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(n===As)return o.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(n===Rs)return o.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(n===Za||n===Ja||n===Qa||n===eo)if(o=e.get("WEBGL_compressed_texture_pvrtc"),o!==null){if(n===Za)return o.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(n===Ja)return o.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(n===Qa)return o.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(n===eo)return o.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(n===to||n===no||n===io)if(o=e.get("WEBGL_compressed_texture_etc"),o!==null){if(n===to||n===no)return u===Tt?o.COMPRESSED_SRGB8_ETC2:o.COMPRESSED_RGB8_ETC2;if(n===io)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:o.COMPRESSED_RGBA8_ETC2_EAC}else return null;if(n===ro||n===so||n===ao||n===oo||n===lo||n===co||n===uo||n===ho||n===fo||n===po||n===mo||n===_o||n===go||n===vo)if(o=e.get("WEBGL_compressed_texture_astc"),o!==null){if(n===ro)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:o.COMPRESSED_RGBA_ASTC_4x4_KHR;if(n===so)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:o.COMPRESSED_RGBA_ASTC_5x4_KHR;if(n===ao)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:o.COMPRESSED_RGBA_ASTC_5x5_KHR;if(n===oo)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:o.COMPRESSED_RGBA_ASTC_6x5_KHR;if(n===lo)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:o.COMPRESSED_RGBA_ASTC_6x6_KHR;if(n===co)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:o.COMPRESSED_RGBA_ASTC_8x5_KHR;if(n===uo)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:o.COMPRESSED_RGBA_ASTC_8x6_KHR;if(n===ho)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:o.COMPRESSED_RGBA_ASTC_8x8_KHR;if(n===fo)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:o.COMPRESSED_RGBA_ASTC_10x5_KHR;if(n===po)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:o.COMPRESSED_RGBA_ASTC_10x6_KHR;if(n===mo)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:o.COMPRESSED_RGBA_ASTC_10x8_KHR;if(n===_o)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:o.COMPRESSED_RGBA_ASTC_10x10_KHR;if(n===go)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:o.COMPRESSED_RGBA_ASTC_12x10_KHR;if(n===vo)return u===Tt?o.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:o.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(n===xo||n===Eo||n===So)if(o=e.get("EXT_texture_compression_bptc"),o!==null){if(n===xo)return u===Tt?o.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:o.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(n===Eo)return o.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(n===So)return o.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(n===yo||n===Mo||n===To||n===wo)if(o=e.get("EXT_texture_compression_rgtc"),o!==null){if(n===yo)return o.COMPRESSED_RED_RGTC1_EXT;if(n===Mo)return o.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(n===To)return o.COMPRESSED_RED_GREEN_RGTC2_EXT;if(n===wo)return o.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return n===Sr?r.UNSIGNED_INT_24_8:r[n]!==void 0?r[n]:null}return{convert:t}}const nS=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,iS=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class rS{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,t){if(this.texture===null){const n=new _u(e.texture);(e.depthNear!==t.depthNear||e.depthFar!==t.depthFar)&&(this.depthNear=e.depthNear,this.depthFar=e.depthFar),this.texture=n}}getMesh(e){if(this.texture!==null&&this.mesh===null){const t=e.cameras[0].viewport,n=new ui({vertexShader:nS,fragmentShader:iS,uniforms:{depthColor:{value:this.texture},depthWidth:{value:t.z},depthHeight:{value:t.w}}});this.mesh=new _n(new ar(20,20),n)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class sS extends Fi{constructor(e,t){super();const n=this;let a=null,o=1,u=null,h="local-floor",p=1,f=null,g=null,v=null,x=null,y=null,R=null;const C=typeof XRWebGLBinding<"u",E=new rS,m={},O=t.getContextAttributes();let U=null,L=null;const B=[],D=[],H=new nt;let q=null;const P=new mn;P.viewport=new It;const T=new mn;T.viewport=new It;const z=[P,T],K=new wg;let te=null,Q=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(ce){let he=B[ce];return he===void 0&&(he=new Ca,B[ce]=he),he.getTargetRaySpace()},this.getControllerGrip=function(ce){let he=B[ce];return he===void 0&&(he=new Ca,B[ce]=he),he.getGripSpace()},this.getHand=function(ce){let he=B[ce];return he===void 0&&(he=new Ca,B[ce]=he),he.getHandSpace()};function ue(ce){const he=D.indexOf(ce.inputSource);if(he===-1)return;const oe=B[he];oe!==void 0&&(oe.update(ce.inputSource,ce.frame,f||u),oe.dispatchEvent({type:ce.type,data:ce.inputSource}))}function se(){a.removeEventListener("select",ue),a.removeEventListener("selectstart",ue),a.removeEventListener("selectend",ue),a.removeEventListener("squeeze",ue),a.removeEventListener("squeezestart",ue),a.removeEventListener("squeezeend",ue),a.removeEventListener("end",se),a.removeEventListener("inputsourceschange",ve);for(let ce=0;ce<B.length;ce++){const he=D[ce];he!==null&&(D[ce]=null,B[ce].disconnect(he))}te=null,Q=null,E.reset();for(const ce in m)delete m[ce];e.setRenderTarget(U),y=null,x=null,v=null,a=null,L=null,Qe.stop(),n.isPresenting=!1,e.setPixelRatio(q),e.setSize(H.width,H.height,!1),n.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(ce){o=ce,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(ce){h=ce,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return f||u},this.setReferenceSpace=function(ce){f=ce},this.getBaseLayer=function(){return x!==null?x:y},this.getBinding=function(){return v===null&&C&&(v=new XRWebGLBinding(a,t)),v},this.getFrame=function(){return R},this.getSession=function(){return a},this.setSession=async function(ce){if(a=ce,a!==null){if(U=e.getRenderTarget(),a.addEventListener("select",ue),a.addEventListener("selectstart",ue),a.addEventListener("selectend",ue),a.addEventListener("squeeze",ue),a.addEventListener("squeezestart",ue),a.addEventListener("squeezeend",ue),a.addEventListener("end",se),a.addEventListener("inputsourceschange",ve),O.xrCompatible!==!0&&await t.makeXRCompatible(),q=e.getPixelRatio(),e.getSize(H),C&&"createProjectionLayer"in XRWebGLBinding.prototype){let oe=null,ye=null,He=null;O.depth&&(He=O.stencil?t.DEPTH24_STENCIL8:t.DEPTH_COMPONENT24,oe=O.stencil?Mr:yr,ye=O.stencil?Sr:Pi);const ot={colorFormat:t.RGBA8,depthFormat:He,scaleFactor:o};v=this.getBinding(),x=v.createProjectionLayer(ot),a.updateRenderState({layers:[x]}),e.setPixelRatio(1),e.setSize(x.textureWidth,x.textureHeight,!1),L=new Li(x.textureWidth,x.textureHeight,{format:Tn,type:Un,depthTexture:new mu(x.textureWidth,x.textureHeight,ye,void 0,void 0,void 0,void 0,void 0,void 0,oe),stencilBuffer:O.stencil,colorSpace:e.outputColorSpace,samples:O.antialias?4:0,resolveDepthBuffer:x.ignoreDepthValues===!1,resolveStencilBuffer:x.ignoreDepthValues===!1})}else{const oe={antialias:O.antialias,alpha:!0,depth:O.depth,stencil:O.stencil,framebufferScaleFactor:o};y=new XRWebGLLayer(a,t,oe),a.updateRenderState({baseLayer:y}),e.setPixelRatio(1),e.setSize(y.framebufferWidth,y.framebufferHeight,!1),L=new Li(y.framebufferWidth,y.framebufferHeight,{format:Tn,type:Un,colorSpace:e.outputColorSpace,stencilBuffer:O.stencil,resolveDepthBuffer:y.ignoreDepthValues===!1,resolveStencilBuffer:y.ignoreDepthValues===!1})}L.isXRRenderTarget=!0,this.setFoveation(p),f=null,u=await a.requestReferenceSpace(h),Qe.setContext(a),Qe.start(),n.isPresenting=!0,n.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(a!==null)return a.environmentBlendMode},this.getDepthTexture=function(){return E.getDepthTexture()};function ve(ce){for(let he=0;he<ce.removed.length;he++){const oe=ce.removed[he],ye=D.indexOf(oe);ye>=0&&(D[ye]=null,B[ye].disconnect(oe))}for(let he=0;he<ce.added.length;he++){const oe=ce.added[he];let ye=D.indexOf(oe);if(ye===-1){for(let ot=0;ot<B.length;ot++)if(ot>=D.length){D.push(oe),ye=ot;break}else if(D[ot]===null){D[ot]=oe,ye=ot;break}if(ye===-1)break}const He=B[ye];He&&He.connect(oe)}}const ne=new Y,we=new Y;function Pe(ce,he,oe){ne.setFromMatrixPosition(he.matrixWorld),we.setFromMatrixPosition(oe.matrixWorld);const ye=ne.distanceTo(we),He=he.projectionMatrix.elements,ot=oe.projectionMatrix.elements,bt=He[14]/(He[10]-1),N=He[14]/(He[10]+1),xt=(He[9]+1)/He[5],Je=(He[9]-1)/He[5],qe=(He[8]-1)/He[0],Ne=(ot[8]+1)/ot[0],Rt=bt*qe,Fe=bt*Ne,Ye=ye/(-qe+Ne),Pt=Ye*-qe;if(he.matrixWorld.decompose(ce.position,ce.quaternion,ce.scale),ce.translateX(Pt),ce.translateZ(Ye),ce.matrixWorld.compose(ce.position,ce.quaternion,ce.scale),ce.matrixWorldInverse.copy(ce.matrixWorld).invert(),He[10]===-1)ce.projectionMatrix.copy(he.projectionMatrix),ce.projectionMatrixInverse.copy(he.projectionMatrixInverse);else{const St=bt+Ye,I=N+Ye,b=Rt-Pt,$=Fe+(ye-Pt),ie=xt*N/I*St,fe=Je*N/I*St;ce.projectionMatrix.makePerspective(b,$,ie,fe,St,I),ce.projectionMatrixInverse.copy(ce.projectionMatrix).invert()}}function Be(ce,he){he===null?ce.matrixWorld.copy(ce.matrix):ce.matrixWorld.multiplyMatrices(he.matrixWorld,ce.matrix),ce.matrixWorldInverse.copy(ce.matrixWorld).invert()}this.updateCamera=function(ce){if(a===null)return;let he=ce.near,oe=ce.far;E.texture!==null&&(E.depthNear>0&&(he=E.depthNear),E.depthFar>0&&(oe=E.depthFar)),K.near=T.near=P.near=he,K.far=T.far=P.far=oe,(te!==K.near||Q!==K.far)&&(a.updateRenderState({depthNear:K.near,depthFar:K.far}),te=K.near,Q=K.far),K.layers.mask=ce.layers.mask|6,P.layers.mask=K.layers.mask&3,T.layers.mask=K.layers.mask&5;const ye=ce.parent,He=K.cameras;Be(K,ye);for(let ot=0;ot<He.length;ot++)Be(He[ot],ye);He.length===2?Pe(K,P,T):K.projectionMatrix.copy(P.projectionMatrix),Ze(ce,K,ye)};function Ze(ce,he,oe){oe===null?ce.matrix.copy(he.matrixWorld):(ce.matrix.copy(oe.matrixWorld),ce.matrix.invert(),ce.matrix.multiply(he.matrixWorld)),ce.matrix.decompose(ce.position,ce.quaternion,ce.scale),ce.updateMatrixWorld(!0),ce.projectionMatrix.copy(he.projectionMatrix),ce.projectionMatrixInverse.copy(he.projectionMatrixInverse),ce.isPerspectiveCamera&&(ce.fov=bo*2*Math.atan(1/ce.projectionMatrix.elements[5]),ce.zoom=1)}this.getCamera=function(){return K},this.getFoveation=function(){if(!(x===null&&y===null))return p},this.setFoveation=function(ce){p=ce,x!==null&&(x.fixedFoveation=ce),y!==null&&y.fixedFoveation!==void 0&&(y.fixedFoveation=ce)},this.hasDepthSensing=function(){return E.texture!==null},this.getDepthSensingMesh=function(){return E.getMesh(K)},this.getCameraTexture=function(ce){return m[ce]};let _t=null;function tt(ce,he){if(g=he.getViewerPose(f||u),R=he,g!==null){const oe=g.views;y!==null&&(e.setRenderTargetFramebuffer(L,y.framebuffer),e.setRenderTarget(L));let ye=!1;oe.length!==K.cameras.length&&(K.cameras.length=0,ye=!0);for(let N=0;N<oe.length;N++){const xt=oe[N];let Je=null;if(y!==null)Je=y.getViewport(xt);else{const Ne=v.getViewSubImage(x,xt);Je=Ne.viewport,N===0&&(e.setRenderTargetTextures(L,Ne.colorTexture,Ne.depthStencilTexture),e.setRenderTarget(L))}let qe=z[N];qe===void 0&&(qe=new mn,qe.layers.enable(N),qe.viewport=new It,z[N]=qe),qe.matrix.fromArray(xt.transform.matrix),qe.matrix.decompose(qe.position,qe.quaternion,qe.scale),qe.projectionMatrix.fromArray(xt.projectionMatrix),qe.projectionMatrixInverse.copy(qe.projectionMatrix).invert(),qe.viewport.set(Je.x,Je.y,Je.width,Je.height),N===0&&(K.matrix.copy(qe.matrix),K.matrix.decompose(K.position,K.quaternion,K.scale)),ye===!0&&K.cameras.push(qe)}const He=a.enabledFeatures;if(He&&He.includes("depth-sensing")&&a.depthUsage=="gpu-optimized"&&C){v=n.getBinding();const N=v.getDepthInformation(oe[0]);N&&N.isValid&&N.texture&&E.init(N,a.renderState)}if(He&&He.includes("camera-access")&&C){e.state.unbindTexture(),v=n.getBinding();for(let N=0;N<oe.length;N++){const xt=oe[N].camera;if(xt){let Je=m[xt];Je||(Je=new _u,m[xt]=Je);const qe=v.getCameraImage(xt);Je.sourceTexture=qe}}}}for(let oe=0;oe<B.length;oe++){const ye=D[oe],He=B[oe];ye!==null&&He!==void 0&&He.update(ye,he,f||u)}_t&&_t(ce,he),he.detectedPlanes&&n.dispatchEvent({type:"planesdetected",data:he}),R=null}const Qe=new xu;Qe.setAnimationLoop(tt),this.setAnimationLoop=function(ce){_t=ce},this.dispose=function(){}}}const Ti=new Nn,aS=new Ut;function oS(r,e){function t(E,m){E.matrixAutoUpdate===!0&&E.updateMatrix(),m.value.copy(E.matrix)}function n(E,m){m.color.getRGB(E.fogColor.value,du(r)),m.isFog?(E.fogNear.value=m.near,E.fogFar.value=m.far):m.isFogExp2&&(E.fogDensity.value=m.density)}function a(E,m,O,U,L){m.isMeshBasicMaterial||m.isMeshLambertMaterial?o(E,m):m.isMeshToonMaterial?(o(E,m),v(E,m)):m.isMeshPhongMaterial?(o(E,m),g(E,m)):m.isMeshStandardMaterial?(o(E,m),x(E,m),m.isMeshPhysicalMaterial&&y(E,m,L)):m.isMeshMatcapMaterial?(o(E,m),R(E,m)):m.isMeshDepthMaterial?o(E,m):m.isMeshDistanceMaterial?(o(E,m),C(E,m)):m.isMeshNormalMaterial?o(E,m):m.isLineBasicMaterial?(u(E,m),m.isLineDashedMaterial&&h(E,m)):m.isPointsMaterial?p(E,m,O,U):m.isSpriteMaterial?f(E,m):m.isShadowMaterial?(E.color.value.copy(m.color),E.opacity.value=m.opacity):m.isShaderMaterial&&(m.uniformsNeedUpdate=!1)}function o(E,m){E.opacity.value=m.opacity,m.color&&E.diffuse.value.copy(m.color),m.emissive&&E.emissive.value.copy(m.emissive).multiplyScalar(m.emissiveIntensity),m.map&&(E.map.value=m.map,t(m.map,E.mapTransform)),m.alphaMap&&(E.alphaMap.value=m.alphaMap,t(m.alphaMap,E.alphaMapTransform)),m.bumpMap&&(E.bumpMap.value=m.bumpMap,t(m.bumpMap,E.bumpMapTransform),E.bumpScale.value=m.bumpScale,m.side===cn&&(E.bumpScale.value*=-1)),m.normalMap&&(E.normalMap.value=m.normalMap,t(m.normalMap,E.normalMapTransform),E.normalScale.value.copy(m.normalScale),m.side===cn&&E.normalScale.value.negate()),m.displacementMap&&(E.displacementMap.value=m.displacementMap,t(m.displacementMap,E.displacementMapTransform),E.displacementScale.value=m.displacementScale,E.displacementBias.value=m.displacementBias),m.emissiveMap&&(E.emissiveMap.value=m.emissiveMap,t(m.emissiveMap,E.emissiveMapTransform)),m.specularMap&&(E.specularMap.value=m.specularMap,t(m.specularMap,E.specularMapTransform)),m.alphaTest>0&&(E.alphaTest.value=m.alphaTest);const O=e.get(m),U=O.envMap,L=O.envMapRotation;U&&(E.envMap.value=U,Ti.copy(L),Ti.x*=-1,Ti.y*=-1,Ti.z*=-1,U.isCubeTexture&&U.isRenderTargetTexture===!1&&(Ti.y*=-1,Ti.z*=-1),E.envMapRotation.value.setFromMatrix4(aS.makeRotationFromEuler(Ti)),E.flipEnvMap.value=U.isCubeTexture&&U.isRenderTargetTexture===!1?-1:1,E.reflectivity.value=m.reflectivity,E.ior.value=m.ior,E.refractionRatio.value=m.refractionRatio),m.lightMap&&(E.lightMap.value=m.lightMap,E.lightMapIntensity.value=m.lightMapIntensity,t(m.lightMap,E.lightMapTransform)),m.aoMap&&(E.aoMap.value=m.aoMap,E.aoMapIntensity.value=m.aoMapIntensity,t(m.aoMap,E.aoMapTransform))}function u(E,m){E.diffuse.value.copy(m.color),E.opacity.value=m.opacity,m.map&&(E.map.value=m.map,t(m.map,E.mapTransform))}function h(E,m){E.dashSize.value=m.dashSize,E.totalSize.value=m.dashSize+m.gapSize,E.scale.value=m.scale}function p(E,m,O,U){E.diffuse.value.copy(m.color),E.opacity.value=m.opacity,E.size.value=m.size*O,E.scale.value=U*.5,m.map&&(E.map.value=m.map,t(m.map,E.uvTransform)),m.alphaMap&&(E.alphaMap.value=m.alphaMap,t(m.alphaMap,E.alphaMapTransform)),m.alphaTest>0&&(E.alphaTest.value=m.alphaTest)}function f(E,m){E.diffuse.value.copy(m.color),E.opacity.value=m.opacity,E.rotation.value=m.rotation,m.map&&(E.map.value=m.map,t(m.map,E.mapTransform)),m.alphaMap&&(E.alphaMap.value=m.alphaMap,t(m.alphaMap,E.alphaMapTransform)),m.alphaTest>0&&(E.alphaTest.value=m.alphaTest)}function g(E,m){E.specular.value.copy(m.specular),E.shininess.value=Math.max(m.shininess,1e-4)}function v(E,m){m.gradientMap&&(E.gradientMap.value=m.gradientMap)}function x(E,m){E.metalness.value=m.metalness,m.metalnessMap&&(E.metalnessMap.value=m.metalnessMap,t(m.metalnessMap,E.metalnessMapTransform)),E.roughness.value=m.roughness,m.roughnessMap&&(E.roughnessMap.value=m.roughnessMap,t(m.roughnessMap,E.roughnessMapTransform)),m.envMap&&(E.envMapIntensity.value=m.envMapIntensity)}function y(E,m,O){E.ior.value=m.ior,m.sheen>0&&(E.sheenColor.value.copy(m.sheenColor).multiplyScalar(m.sheen),E.sheenRoughness.value=m.sheenRoughness,m.sheenColorMap&&(E.sheenColorMap.value=m.sheenColorMap,t(m.sheenColorMap,E.sheenColorMapTransform)),m.sheenRoughnessMap&&(E.sheenRoughnessMap.value=m.sheenRoughnessMap,t(m.sheenRoughnessMap,E.sheenRoughnessMapTransform))),m.clearcoat>0&&(E.clearcoat.value=m.clearcoat,E.clearcoatRoughness.value=m.clearcoatRoughness,m.clearcoatMap&&(E.clearcoatMap.value=m.clearcoatMap,t(m.clearcoatMap,E.clearcoatMapTransform)),m.clearcoatRoughnessMap&&(E.clearcoatRoughnessMap.value=m.clearcoatRoughnessMap,t(m.clearcoatRoughnessMap,E.clearcoatRoughnessMapTransform)),m.clearcoatNormalMap&&(E.clearcoatNormalMap.value=m.clearcoatNormalMap,t(m.clearcoatNormalMap,E.clearcoatNormalMapTransform),E.clearcoatNormalScale.value.copy(m.clearcoatNormalScale),m.side===cn&&E.clearcoatNormalScale.value.negate())),m.dispersion>0&&(E.dispersion.value=m.dispersion),m.iridescence>0&&(E.iridescence.value=m.iridescence,E.iridescenceIOR.value=m.iridescenceIOR,E.iridescenceThicknessMinimum.value=m.iridescenceThicknessRange[0],E.iridescenceThicknessMaximum.value=m.iridescenceThicknessRange[1],m.iridescenceMap&&(E.iridescenceMap.value=m.iridescenceMap,t(m.iridescenceMap,E.iridescenceMapTransform)),m.iridescenceThicknessMap&&(E.iridescenceThicknessMap.value=m.iridescenceThicknessMap,t(m.iridescenceThicknessMap,E.iridescenceThicknessMapTransform))),m.transmission>0&&(E.transmission.value=m.transmission,E.transmissionSamplerMap.value=O.texture,E.transmissionSamplerSize.value.set(O.width,O.height),m.transmissionMap&&(E.transmissionMap.value=m.transmissionMap,t(m.transmissionMap,E.transmissionMapTransform)),E.thickness.value=m.thickness,m.thicknessMap&&(E.thicknessMap.value=m.thicknessMap,t(m.thicknessMap,E.thicknessMapTransform)),E.attenuationDistance.value=m.attenuationDistance,E.attenuationColor.value.copy(m.attenuationColor)),m.anisotropy>0&&(E.anisotropyVector.value.set(m.anisotropy*Math.cos(m.anisotropyRotation),m.anisotropy*Math.sin(m.anisotropyRotation)),m.anisotropyMap&&(E.anisotropyMap.value=m.anisotropyMap,t(m.anisotropyMap,E.anisotropyMapTransform))),E.specularIntensity.value=m.specularIntensity,E.specularColor.value.copy(m.specularColor),m.specularColorMap&&(E.specularColorMap.value=m.specularColorMap,t(m.specularColorMap,E.specularColorMapTransform)),m.specularIntensityMap&&(E.specularIntensityMap.value=m.specularIntensityMap,t(m.specularIntensityMap,E.specularIntensityMapTransform))}function R(E,m){m.matcap&&(E.matcap.value=m.matcap)}function C(E,m){const O=e.get(m).light;E.referencePosition.value.setFromMatrixPosition(O.matrixWorld),E.nearDistance.value=O.shadow.camera.near,E.farDistance.value=O.shadow.camera.far}return{refreshFogUniforms:n,refreshMaterialUniforms:a}}function lS(r,e,t,n){let a={},o={},u=[];const h=r.getParameter(r.MAX_UNIFORM_BUFFER_BINDINGS);function p(O,U){const L=U.program;n.uniformBlockBinding(O,L)}function f(O,U){let L=a[O.id];L===void 0&&(R(O),L=g(O),a[O.id]=L,O.addEventListener("dispose",E));const B=U.program;n.updateUBOMapping(O,B);const D=e.render.frame;o[O.id]!==D&&(x(O),o[O.id]=D)}function g(O){const U=v();O.__bindingPointIndex=U;const L=r.createBuffer(),B=O.__size,D=O.usage;return r.bindBuffer(r.UNIFORM_BUFFER,L),r.bufferData(r.UNIFORM_BUFFER,B,D),r.bindBuffer(r.UNIFORM_BUFFER,null),r.bindBufferBase(r.UNIFORM_BUFFER,U,L),L}function v(){for(let O=0;O<h;O++)if(u.indexOf(O)===-1)return u.push(O),O;return console.error("THREE.WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function x(O){const U=a[O.id],L=O.uniforms,B=O.__cache;r.bindBuffer(r.UNIFORM_BUFFER,U);for(let D=0,H=L.length;D<H;D++){const q=Array.isArray(L[D])?L[D]:[L[D]];for(let P=0,T=q.length;P<T;P++){const z=q[P];if(y(z,D,P,B)===!0){const K=z.__offset,te=Array.isArray(z.value)?z.value:[z.value];let Q=0;for(let ue=0;ue<te.length;ue++){const se=te[ue],ve=C(se);typeof se=="number"||typeof se=="boolean"?(z.__data[0]=se,r.bufferSubData(r.UNIFORM_BUFFER,K+Q,z.__data)):se.isMatrix3?(z.__data[0]=se.elements[0],z.__data[1]=se.elements[1],z.__data[2]=se.elements[2],z.__data[3]=0,z.__data[4]=se.elements[3],z.__data[5]=se.elements[4],z.__data[6]=se.elements[5],z.__data[7]=0,z.__data[8]=se.elements[6],z.__data[9]=se.elements[7],z.__data[10]=se.elements[8],z.__data[11]=0):(se.toArray(z.__data,Q),Q+=ve.storage/Float32Array.BYTES_PER_ELEMENT)}r.bufferSubData(r.UNIFORM_BUFFER,K,z.__data)}}}r.bindBuffer(r.UNIFORM_BUFFER,null)}function y(O,U,L,B){const D=O.value,H=U+"_"+L;if(B[H]===void 0)return typeof D=="number"||typeof D=="boolean"?B[H]=D:B[H]=D.clone(),!0;{const q=B[H];if(typeof D=="number"||typeof D=="boolean"){if(q!==D)return B[H]=D,!0}else if(q.equals(D)===!1)return q.copy(D),!0}return!1}function R(O){const U=O.uniforms;let L=0;const B=16;for(let H=0,q=U.length;H<q;H++){const P=Array.isArray(U[H])?U[H]:[U[H]];for(let T=0,z=P.length;T<z;T++){const K=P[T],te=Array.isArray(K.value)?K.value:[K.value];for(let Q=0,ue=te.length;Q<ue;Q++){const se=te[Q],ve=C(se),ne=L%B,we=ne%ve.boundary,Pe=ne+we;L+=we,Pe!==0&&B-Pe<ve.storage&&(L+=B-Pe),K.__data=new Float32Array(ve.storage/Float32Array.BYTES_PER_ELEMENT),K.__offset=L,L+=ve.storage}}}const D=L%B;return D>0&&(L+=B-D),O.__size=L,O.__cache={},this}function C(O){const U={boundary:0,storage:0};return typeof O=="number"||typeof O=="boolean"?(U.boundary=4,U.storage=4):O.isVector2?(U.boundary=8,U.storage=8):O.isVector3||O.isColor?(U.boundary=16,U.storage=12):O.isVector4?(U.boundary=16,U.storage=16):O.isMatrix3?(U.boundary=48,U.storage=48):O.isMatrix4?(U.boundary=64,U.storage=64):O.isTexture?console.warn("THREE.WebGLRenderer: Texture samplers can not be part of an uniforms group."):console.warn("THREE.WebGLRenderer: Unsupported uniform value type.",O),U}function E(O){const U=O.target;U.removeEventListener("dispose",E);const L=u.indexOf(U.__bindingPointIndex);u.splice(L,1),r.deleteBuffer(a[U.id]),delete a[U.id],delete o[U.id]}function m(){for(const O in a)r.deleteBuffer(a[O]);u=[],a={},o={}}return{bind:p,update:f,dispose:m}}class cS{constructor(e={}){const{canvas:t=V_(),context:n=null,depth:a=!0,stencil:o=!1,alpha:u=!1,antialias:h=!1,premultipliedAlpha:p=!0,preserveDrawingBuffer:f=!1,powerPreference:g="default",failIfMajorPerformanceCaveat:v=!1,reversedDepthBuffer:x=!1}=e;this.isWebGLRenderer=!0;let y;if(n!==null){if(typeof WebGLRenderingContext<"u"&&n instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");y=n.getContextAttributes().alpha}else y=u;const R=new Uint32Array(4),C=new Int32Array(4);let E=null,m=null;const O=[],U=[];this.domElement=t,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=oi,this.toneMappingExposure=1,this.transmissionResolutionScale=1;const L=this;let B=!1;this._outputColorSpace=dn;let D=0,H=0,q=null,P=-1,T=null;const z=new It,K=new It;let te=null;const Q=new ft(0);let ue=0,se=t.width,ve=t.height,ne=1,we=null,Pe=null;const Be=new It(0,0,se,ve),Ze=new It(0,0,se,ve);let _t=!1;const tt=new zo;let Qe=!1,ce=!1;const he=new Ut,oe=new Y,ye=new It,He={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let ot=!1;function bt(){return q===null?ne:1}let N=n;function xt(A,X){return t.getContext(A,X)}try{const A={alpha:!0,depth:a,stencil:o,antialias:h,premultipliedAlpha:p,preserveDrawingBuffer:f,powerPreference:g,failIfMajorPerformanceCaveat:v};if("setAttribute"in t&&t.setAttribute("data-engine",`three.js r${Po}`),t.addEventListener("webglcontextlost",Te,!1),t.addEventListener("webglcontextrestored",Le,!1),t.addEventListener("webglcontextcreationerror",G,!1),N===null){const X="webgl2";if(N=xt(X,A),N===null)throw xt(X)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(A){throw console.error("THREE.WebGLRenderer: "+A.message),A}let Je,qe,Ne,Rt,Fe,Ye,Pt,St,I,b,$,ie,fe,ae,Ve,Me,Oe,ze,Ee,Ce,$e,ke,be,et;function V(){Je=new xx(N),Je.init(),ke=new tS(N,Je),qe=new dx(N,Je,e,ke),Ne=new QE(N,Je),qe.reversedDepthBuffer&&x&&Ne.buffers.depth.setReversed(!0),Rt=new yx(N),Fe=new zE,Ye=new eS(N,Je,Ne,Fe,qe,ke,Rt),Pt=new px(L),St=new vx(L),I=new Rg(N),be=new ux(N,I),b=new Ex(N,I,Rt,be),$=new Tx(N,b,I,Rt),Ee=new Mx(N,qe,Ye),Me=new fx(Fe),ie=new BE(L,Pt,St,Je,qe,be,Me),fe=new oS(L,Fe),ae=new VE,Ve=new qE(Je),ze=new cx(L,Pt,St,Ne,$,y,p),Oe=new ZE(L,$,qe),et=new lS(N,Rt,qe,Ne),Ce=new hx(N,Je,Rt),$e=new Sx(N,Je,Rt),Rt.programs=ie.programs,L.capabilities=qe,L.extensions=Je,L.properties=Fe,L.renderLists=ae,L.shadowMap=Oe,L.state=Ne,L.info=Rt}V();const Se=new sS(L,N);this.xr=Se,this.getContext=function(){return N},this.getContextAttributes=function(){return N.getContextAttributes()},this.forceContextLoss=function(){const A=Je.get("WEBGL_lose_context");A&&A.loseContext()},this.forceContextRestore=function(){const A=Je.get("WEBGL_lose_context");A&&A.restoreContext()},this.getPixelRatio=function(){return ne},this.setPixelRatio=function(A){A!==void 0&&(ne=A,this.setSize(se,ve,!1))},this.getSize=function(A){return A.set(se,ve)},this.setSize=function(A,X,ee=!0){if(Se.isPresenting){console.warn("THREE.WebGLRenderer: Can't change size while VR device is presenting.");return}se=A,ve=X,t.width=Math.floor(A*ne),t.height=Math.floor(X*ne),ee===!0&&(t.style.width=A+"px",t.style.height=X+"px"),this.setViewport(0,0,A,X)},this.getDrawingBufferSize=function(A){return A.set(se*ne,ve*ne).floor()},this.setDrawingBufferSize=function(A,X,ee){se=A,ve=X,ne=ee,t.width=Math.floor(A*ee),t.height=Math.floor(X*ee),this.setViewport(0,0,A,X)},this.getCurrentViewport=function(A){return A.copy(z)},this.getViewport=function(A){return A.copy(Be)},this.setViewport=function(A,X,ee,J){A.isVector4?Be.set(A.x,A.y,A.z,A.w):Be.set(A,X,ee,J),Ne.viewport(z.copy(Be).multiplyScalar(ne).round())},this.getScissor=function(A){return A.copy(Ze)},this.setScissor=function(A,X,ee,J){A.isVector4?Ze.set(A.x,A.y,A.z,A.w):Ze.set(A,X,ee,J),Ne.scissor(K.copy(Ze).multiplyScalar(ne).round())},this.getScissorTest=function(){return _t},this.setScissorTest=function(A){Ne.setScissorTest(_t=A)},this.setOpaqueSort=function(A){we=A},this.setTransparentSort=function(A){Pe=A},this.getClearColor=function(A){return A.copy(ze.getClearColor())},this.setClearColor=function(){ze.setClearColor(...arguments)},this.getClearAlpha=function(){return ze.getClearAlpha()},this.setClearAlpha=function(){ze.setClearAlpha(...arguments)},this.clear=function(A=!0,X=!0,ee=!0){let J=0;if(A){let j=!1;if(q!==null){const me=q.texture.format;j=me===No||me===Uo||me===Io}if(j){const me=q.texture.type,Ae=me===Un||me===Pi||me===Er||me===Sr||me===Lo||me===Fo,Ue=ze.getClearColor(),Ie=ze.getClearAlpha(),Ge=Ue.r,je=Ue.g,_e=Ue.b;Ae?(R[0]=Ge,R[1]=je,R[2]=_e,R[3]=Ie,N.clearBufferuiv(N.COLOR,0,R)):(C[0]=Ge,C[1]=je,C[2]=_e,C[3]=Ie,N.clearBufferiv(N.COLOR,0,C))}else J|=N.COLOR_BUFFER_BIT}X&&(J|=N.DEPTH_BUFFER_BIT),ee&&(J|=N.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),N.clear(J)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){t.removeEventListener("webglcontextlost",Te,!1),t.removeEventListener("webglcontextrestored",Le,!1),t.removeEventListener("webglcontextcreationerror",G,!1),ze.dispose(),ae.dispose(),Ve.dispose(),Fe.dispose(),Pt.dispose(),St.dispose(),$.dispose(),be.dispose(),et.dispose(),ie.dispose(),Se.dispose(),Se.removeEventListener("sessionstart",Nt),Se.removeEventListener("sessionend",di),On.stop()};function Te(A){A.preventDefault(),console.log("THREE.WebGLRenderer: Context Lost."),B=!0}function Le(){console.log("THREE.WebGLRenderer: Context Restored."),B=!1;const A=Rt.autoReset,X=Oe.enabled,ee=Oe.autoUpdate,J=Oe.needsUpdate,j=Oe.type;V(),Rt.autoReset=A,Oe.enabled=X,Oe.autoUpdate=ee,Oe.needsUpdate=J,Oe.type=j}function G(A){console.error("THREE.WebGLRenderer: A WebGL context could not be created. Reason: ",A.statusMessage)}function k(A){const X=A.target;X.removeEventListener("dispose",k),De(X)}function De(A){Ke(A),Fe.remove(A)}function Ke(A){const X=Fe.get(A).programs;X!==void 0&&(X.forEach(function(ee){ie.releaseProgram(ee)}),A.isShaderMaterial&&ie.releaseShaderCache(A))}this.renderBufferDirect=function(A,X,ee,J,j,me){X===null&&(X=He);const Ae=j.isMesh&&j.matrixWorld.determinant()<0,Ue=Vs(A,X,ee,J,j);Ne.setMaterial(J,Ae);let Ie=ee.index,Ge=1;if(J.wireframe===!0){if(Ie=b.getWireframeAttribute(ee),Ie===void 0)return;Ge=2}const je=ee.drawRange,_e=ee.attributes.position;let lt=je.start*Ge,vt=(je.start+je.count)*Ge;me!==null&&(lt=Math.max(lt,me.start*Ge),vt=Math.min(vt,(me.start+me.count)*Ge)),Ie!==null?(lt=Math.max(lt,0),vt=Math.min(vt,Ie.count)):_e!=null&&(lt=Math.max(lt,0),vt=Math.min(vt,_e.count));const Ft=vt-lt;if(Ft<0||Ft===1/0)return;be.setup(j,J,Ue,ee,Ie);let Mt,yt=Ce;if(Ie!==null&&(Mt=I.get(Ie),yt=$e,yt.setIndex(Mt)),j.isMesh)J.wireframe===!0?(Ne.setLineWidth(J.wireframeLinewidth*bt()),yt.setMode(N.LINES)):yt.setMode(N.TRIANGLES);else if(j.isLine){let Xe=J.linewidth;Xe===void 0&&(Xe=1),Ne.setLineWidth(Xe*bt()),j.isLineSegments?yt.setMode(N.LINES):j.isLineLoop?yt.setMode(N.LINE_LOOP):yt.setMode(N.LINE_STRIP)}else j.isPoints?yt.setMode(N.POINTS):j.isSprite&&yt.setMode(N.TRIANGLES);if(j.isBatchedMesh)if(j._multiDrawInstances!==null)Tr("THREE.WebGLRenderer: renderMultiDrawInstances has been deprecated and will be removed in r184. Append to renderMultiDraw arguments and use indirection."),yt.renderMultiDrawInstances(j._multiDrawStarts,j._multiDrawCounts,j._multiDrawCount,j._multiDrawInstances);else if(Je.get("WEBGL_multi_draw"))yt.renderMultiDraw(j._multiDrawStarts,j._multiDrawCounts,j._multiDrawCount);else{const Xe=j._multiDrawStarts,Dt=j._multiDrawCounts,ht=j._multiDrawCount,tn=Ie?I.get(Ie).bytesPerElement:1,Bn=Fe.get(J).currentProgram.getUniforms();for(let S=0;S<ht;S++)Bn.setValue(N,"_gl_DrawID",S),yt.render(Xe[S]/tn,Dt[S])}else if(j.isInstancedMesh)yt.renderInstances(lt,Ft,j.count);else if(ee.isInstancedBufferGeometry){const Xe=ee._maxInstanceCount!==void 0?ee._maxInstanceCount:1/0,Dt=Math.min(ee.instanceCount,Xe);yt.renderInstances(lt,Ft,Dt)}else yt.render(lt,Ft)};function pt(A,X,ee){A.transparent===!0&&A.side===jn&&A.forceSinglePass===!1?(A.side=cn,A.needsUpdate=!0,Kn(A,X,ee),A.side=ci,A.needsUpdate=!0,Kn(A,X,ee),A.side=jn):Kn(A,X,ee)}this.compile=function(A,X,ee=null){ee===null&&(ee=A),m=Ve.get(ee),m.init(X),U.push(m),ee.traverseVisible(function(j){j.isLight&&j.layers.test(X.layers)&&(m.pushLight(j),j.castShadow&&m.pushShadow(j))}),A!==ee&&A.traverseVisible(function(j){j.isLight&&j.layers.test(X.layers)&&(m.pushLight(j),j.castShadow&&m.pushShadow(j))}),m.setupLights();const J=new Set;return A.traverse(function(j){if(!(j.isMesh||j.isPoints||j.isLine||j.isSprite))return;const me=j.material;if(me)if(Array.isArray(me))for(let Ae=0;Ae<me.length;Ae++){const Ue=me[Ae];pt(Ue,ee,j),J.add(Ue)}else pt(me,ee,j),J.add(me)}),m=U.pop(),J},this.compileAsync=function(A,X,ee=null){const J=this.compile(A,X,ee);return new Promise(j=>{function me(){if(J.forEach(function(Ae){Fe.get(Ae).currentProgram.isReady()&&J.delete(Ae)}),J.size===0){j(A);return}setTimeout(me,10)}Je.get("KHR_parallel_shader_compile")!==null?me():setTimeout(me,10)})};let rt=null;function gn(A){rt&&rt(A)}function Nt(){On.stop()}function di(){On.start()}const On=new xu;On.setAnimationLoop(gn),typeof self<"u"&&On.setContext(self),this.setAnimationLoop=function(A){rt=A,Se.setAnimationLoop(A),A===null?On.stop():On.start()},Se.addEventListener("sessionstart",Nt),Se.addEventListener("sessionend",di),this.render=function(A,X){if(X!==void 0&&X.isCamera!==!0){console.error("THREE.WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(B===!0)return;if(A.matrixWorldAutoUpdate===!0&&A.updateMatrixWorld(),X.parent===null&&X.matrixWorldAutoUpdate===!0&&X.updateMatrixWorld(),Se.enabled===!0&&Se.isPresenting===!0&&(Se.cameraAutoUpdate===!0&&Se.updateCamera(X),X=Se.getCamera()),A.isScene===!0&&A.onBeforeRender(L,A,X,q),m=Ve.get(A,U.length),m.init(X),U.push(m),he.multiplyMatrices(X.projectionMatrix,X.matrixWorldInverse),tt.setFromProjectionMatrix(he,Fn,X.reversedDepth),ce=this.localClippingEnabled,Qe=Me.init(this.clippingPlanes,ce),E=ae.get(A,O.length),E.init(),O.push(E),Se.enabled===!0&&Se.isPresenting===!0){const me=L.xr.getDepthSensingMesh();me!==null&&lr(me,X,-1/0,L.sortObjects)}lr(A,X,0,L.sortObjects),E.finish(),L.sortObjects===!0&&E.sort(we,Pe),ot=Se.enabled===!1||Se.isPresenting===!1||Se.hasDepthSensing()===!1,ot&&ze.addToRenderList(E,A),this.info.render.frame++,Qe===!0&&Me.beginShadows();const ee=m.state.shadowsArray;Oe.render(ee,A,X),Qe===!0&&Me.endShadows(),this.info.autoReset===!0&&this.info.reset();const J=E.opaque,j=E.transmissive;if(m.setupLights(),X.isArrayCamera){const me=X.cameras;if(j.length>0)for(let Ae=0,Ue=me.length;Ae<Ue;Ae++){const Ie=me[Ae];Ir(J,j,A,Ie)}ot&&ze.render(A);for(let Ae=0,Ue=me.length;Ae<Ue;Ae++){const Ie=me[Ae];an(E,A,Ie,Ie.viewport)}}else j.length>0&&Ir(J,j,A,X),ot&&ze.render(A),an(E,A,X);q!==null&&H===0&&(Ye.updateMultisampleRenderTarget(q),Ye.updateRenderTargetMipmap(q)),A.isScene===!0&&A.onAfterRender(L,A,X),be.resetDefaultState(),P=-1,T=null,U.pop(),U.length>0?(m=U[U.length-1],Qe===!0&&Me.setGlobalState(L.clippingPlanes,m.state.camera)):m=null,O.pop(),O.length>0?E=O[O.length-1]:E=null};function lr(A,X,ee,J){if(A.visible===!1)return;if(A.layers.test(X.layers)){if(A.isGroup)ee=A.renderOrder;else if(A.isLOD)A.autoUpdate===!0&&A.update(X);else if(A.isLight)m.pushLight(A),A.castShadow&&m.pushShadow(A);else if(A.isSprite){if(!A.frustumCulled||tt.intersectsSprite(A)){J&&ye.setFromMatrixPosition(A.matrixWorld).applyMatrix4(he);const Ae=$.update(A),Ue=A.material;Ue.visible&&E.push(A,Ae,Ue,ee,ye.z,null)}}else if((A.isMesh||A.isLine||A.isPoints)&&(!A.frustumCulled||tt.intersectsObject(A))){const Ae=$.update(A),Ue=A.material;if(J&&(A.boundingSphere!==void 0?(A.boundingSphere===null&&A.computeBoundingSphere(),ye.copy(A.boundingSphere.center)):(Ae.boundingSphere===null&&Ae.computeBoundingSphere(),ye.copy(Ae.boundingSphere.center)),ye.applyMatrix4(A.matrixWorld).applyMatrix4(he)),Array.isArray(Ue)){const Ie=Ae.groups;for(let Ge=0,je=Ie.length;Ge<je;Ge++){const _e=Ie[Ge],lt=Ue[_e.materialIndex];lt&&lt.visible&&E.push(A,Ae,lt,ee,ye.z,_e)}}else Ue.visible&&E.push(A,Ae,Ue,ee,ye.z,null)}}const me=A.children;for(let Ae=0,Ue=me.length;Ae<Ue;Ae++)lr(me[Ae],X,ee,J)}function an(A,X,ee,J){const j=A.opaque,me=A.transmissive,Ae=A.transparent;m.setupLightsView(ee),Qe===!0&&Me.setGlobalState(L.clippingPlanes,ee),J&&Ne.viewport(z.copy(J)),j.length>0&&kn(j,X,ee),me.length>0&&kn(me,X,ee),Ae.length>0&&kn(Ae,X,ee),Ne.buffers.depth.setTest(!0),Ne.buffers.depth.setMask(!0),Ne.buffers.color.setMask(!0),Ne.setPolygonOffset(!1)}function Ir(A,X,ee,J){if((ee.isScene===!0?ee.overrideMaterial:null)!==null)return;m.state.transmissionRenderTarget[J.id]===void 0&&(m.state.transmissionRenderTarget[J.id]=new Li(1,1,{generateMipmaps:!0,type:Je.has("EXT_color_buffer_half_float")||Je.has("EXT_color_buffer_float")?Cr:Un,minFilter:Ci,samples:4,stencilBuffer:o,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:gt.workingColorSpace}));const me=m.state.transmissionRenderTarget[J.id],Ae=J.viewport||z;me.setSize(Ae.z*L.transmissionResolutionScale,Ae.w*L.transmissionResolutionScale);const Ue=L.getRenderTarget(),Ie=L.getActiveCubeFace(),Ge=L.getActiveMipmapLevel();L.setRenderTarget(me),L.getClearColor(Q),ue=L.getClearAlpha(),ue<1&&L.setClearColor(16777215,.5),L.clear(),ot&&ze.render(ee);const je=L.toneMapping;L.toneMapping=oi;const _e=J.viewport;if(J.viewport!==void 0&&(J.viewport=void 0),m.setupLightsView(J),Qe===!0&&Me.setGlobalState(L.clippingPlanes,J),kn(A,ee,J),Ye.updateMultisampleRenderTarget(me),Ye.updateRenderTargetMipmap(me),Je.has("WEBGL_multisampled_render_to_texture")===!1){let lt=!1;for(let vt=0,Ft=X.length;vt<Ft;vt++){const Mt=X[vt],yt=Mt.object,Xe=Mt.geometry,Dt=Mt.material,ht=Mt.group;if(Dt.side===jn&&yt.layers.test(J.layers)){const tn=Dt.side;Dt.side=cn,Dt.needsUpdate=!0,fi(yt,ee,J,Xe,Dt,ht),Dt.side=tn,Dt.needsUpdate=!0,lt=!0}}lt===!0&&(Ye.updateMultisampleRenderTarget(me),Ye.updateRenderTargetMipmap(me))}L.setRenderTarget(Ue,Ie,Ge),L.setClearColor(Q,ue),_e!==void 0&&(J.viewport=_e),L.toneMapping=je}function kn(A,X,ee){const J=X.isScene===!0?X.overrideMaterial:null;for(let j=0,me=A.length;j<me;j++){const Ae=A[j],Ue=Ae.object,Ie=Ae.geometry,Ge=Ae.group;let je=Ae.material;je.allowOverride===!0&&J!==null&&(je=J),Ue.layers.test(ee.layers)&&fi(Ue,X,ee,Ie,je,Ge)}}function fi(A,X,ee,J,j,me){A.onBeforeRender(L,X,ee,J,j,me),A.modelViewMatrix.multiplyMatrices(ee.matrixWorldInverse,A.matrixWorld),A.normalMatrix.getNormalMatrix(A.modelViewMatrix),j.onBeforeRender(L,X,ee,J,A,me),j.transparent===!0&&j.side===jn&&j.forceSinglePass===!1?(j.side=cn,j.needsUpdate=!0,L.renderBufferDirect(ee,X,J,j,A,me),j.side=ci,j.needsUpdate=!0,L.renderBufferDirect(ee,X,J,j,A,me),j.side=jn):L.renderBufferDirect(ee,X,J,j,A,me),A.onAfterRender(L,X,ee,J,j,me)}function Kn(A,X,ee){X.isScene!==!0&&(X=He);const J=Fe.get(A),j=m.state.lights,me=m.state.shadowsArray,Ae=j.state.version,Ue=ie.getParameters(A,j.state,me,X,ee),Ie=ie.getProgramCacheKey(Ue);let Ge=J.programs;J.environment=A.isMeshStandardMaterial?X.environment:null,J.fog=X.fog,J.envMap=(A.isMeshStandardMaterial?St:Pt).get(A.envMap||J.environment),J.envMapRotation=J.environment!==null&&A.envMap===null?X.environmentRotation:A.envMapRotation,Ge===void 0&&(A.addEventListener("dispose",k),Ge=new Map,J.programs=Ge);let je=Ge.get(Ie);if(je!==void 0){if(J.currentProgram===je&&J.lightsStateVersion===Ae)return Nr(A,Ue),je}else Ue.uniforms=ie.getUniforms(A),A.onBeforeCompile(Ue,L),je=ie.acquireProgram(Ue,Ie),Ge.set(Ie,je),J.uniforms=Ue.uniforms;const _e=J.uniforms;return(!A.isShaderMaterial&&!A.isRawShaderMaterial||A.clipping===!0)&&(_e.clippingPlanes=Me.uniform),Nr(A,Ue),J.needsLights=Gs(A),J.lightsStateVersion=Ae,J.needsLights&&(_e.ambientLightColor.value=j.state.ambient,_e.lightProbe.value=j.state.probe,_e.directionalLights.value=j.state.directional,_e.directionalLightShadows.value=j.state.directionalShadow,_e.spotLights.value=j.state.spot,_e.spotLightShadows.value=j.state.spotShadow,_e.rectAreaLights.value=j.state.rectArea,_e.ltc_1.value=j.state.rectAreaLTC1,_e.ltc_2.value=j.state.rectAreaLTC2,_e.pointLights.value=j.state.point,_e.pointLightShadows.value=j.state.pointShadow,_e.hemisphereLights.value=j.state.hemi,_e.directionalShadowMap.value=j.state.directionalShadowMap,_e.directionalShadowMatrix.value=j.state.directionalShadowMatrix,_e.spotShadowMap.value=j.state.spotShadowMap,_e.spotLightMatrix.value=j.state.spotLightMatrix,_e.spotLightMap.value=j.state.spotLightMap,_e.pointShadowMap.value=j.state.pointShadowMap,_e.pointShadowMatrix.value=j.state.pointShadowMatrix),J.currentProgram=je,J.uniformsList=null,je}function Ur(A){if(A.uniformsList===null){const X=A.currentProgram.getUniforms();A.uniformsList=Ps.seqWithValue(X.seq,A.uniforms)}return A.uniformsList}function Nr(A,X){const ee=Fe.get(A);ee.outputColorSpace=X.outputColorSpace,ee.batching=X.batching,ee.batchingColor=X.batchingColor,ee.instancing=X.instancing,ee.instancingColor=X.instancingColor,ee.instancingMorph=X.instancingMorph,ee.skinning=X.skinning,ee.morphTargets=X.morphTargets,ee.morphNormals=X.morphNormals,ee.morphColors=X.morphColors,ee.morphTargetsCount=X.morphTargetsCount,ee.numClippingPlanes=X.numClippingPlanes,ee.numIntersection=X.numClipIntersection,ee.vertexAlphas=X.vertexAlphas,ee.vertexTangents=X.vertexTangents,ee.toneMapping=X.toneMapping}function Vs(A,X,ee,J,j){X.isScene!==!0&&(X=He),Ye.resetTextureUnits();const me=X.fog,Ae=J.isMeshStandardMaterial?X.environment:null,Ue=q===null?L.outputColorSpace:q.isXRRenderTarget===!0?q.texture.colorSpace:rr,Ie=(J.isMeshStandardMaterial?St:Pt).get(J.envMap||Ae),Ge=J.vertexColors===!0&&!!ee.attributes.color&&ee.attributes.color.itemSize===4,je=!!ee.attributes.tangent&&(!!J.normalMap||J.anisotropy>0),_e=!!ee.morphAttributes.position,lt=!!ee.morphAttributes.normal,vt=!!ee.morphAttributes.color;let Ft=oi;J.toneMapped&&(q===null||q.isXRRenderTarget===!0)&&(Ft=L.toneMapping);const Mt=ee.morphAttributes.position||ee.morphAttributes.normal||ee.morphAttributes.color,yt=Mt!==void 0?Mt.length:0,Xe=Fe.get(J),Dt=m.state.lights;if(Qe===!0&&(ce===!0||A!==T)){const qt=A===T&&J.id===P;Me.setState(J,A,qt)}let ht=!1;J.version===Xe.__version?(Xe.needsLights&&Xe.lightsStateVersion!==Dt.state.version||Xe.outputColorSpace!==Ue||j.isBatchedMesh&&Xe.batching===!1||!j.isBatchedMesh&&Xe.batching===!0||j.isBatchedMesh&&Xe.batchingColor===!0&&j.colorTexture===null||j.isBatchedMesh&&Xe.batchingColor===!1&&j.colorTexture!==null||j.isInstancedMesh&&Xe.instancing===!1||!j.isInstancedMesh&&Xe.instancing===!0||j.isSkinnedMesh&&Xe.skinning===!1||!j.isSkinnedMesh&&Xe.skinning===!0||j.isInstancedMesh&&Xe.instancingColor===!0&&j.instanceColor===null||j.isInstancedMesh&&Xe.instancingColor===!1&&j.instanceColor!==null||j.isInstancedMesh&&Xe.instancingMorph===!0&&j.morphTexture===null||j.isInstancedMesh&&Xe.instancingMorph===!1&&j.morphTexture!==null||Xe.envMap!==Ie||J.fog===!0&&Xe.fog!==me||Xe.numClippingPlanes!==void 0&&(Xe.numClippingPlanes!==Me.numPlanes||Xe.numIntersection!==Me.numIntersection)||Xe.vertexAlphas!==Ge||Xe.vertexTangents!==je||Xe.morphTargets!==_e||Xe.morphNormals!==lt||Xe.morphColors!==vt||Xe.toneMapping!==Ft||Xe.morphTargetsCount!==yt)&&(ht=!0):(ht=!0,Xe.__version=J.version);let tn=Xe.currentProgram;ht===!0&&(tn=Kn(J,X,j));let Bn=!1,S=!1,Et=!1;const Lt=tn.getUniforms(),jt=Xe.uniforms;if(Ne.useProgram(tn.program)&&(Bn=!0,S=!0,Et=!0),J.id!==P&&(P=J.id,S=!0),Bn||T!==A){Ne.buffers.depth.getReversed()&&A.reversedDepth!==!0&&(A._reversedDepth=!0,A.updateProjectionMatrix()),Lt.setValue(N,"projectionMatrix",A.projectionMatrix),Lt.setValue(N,"viewMatrix",A.matrixWorldInverse);const Kt=Lt.map.cameraPosition;Kt!==void 0&&Kt.setValue(N,oe.setFromMatrixPosition(A.matrixWorld)),qe.logarithmicDepthBuffer&&Lt.setValue(N,"logDepthBufFC",2/(Math.log(A.far+1)/Math.LN2)),(J.isMeshPhongMaterial||J.isMeshToonMaterial||J.isMeshLambertMaterial||J.isMeshBasicMaterial||J.isMeshStandardMaterial||J.isShaderMaterial)&&Lt.setValue(N,"isOrthographic",A.isOrthographicCamera===!0),T!==A&&(T=A,S=!0,Et=!0)}if(j.isSkinnedMesh){Lt.setOptional(N,j,"bindMatrix"),Lt.setOptional(N,j,"bindMatrixInverse");const qt=j.skeleton;qt&&(qt.boneTexture===null&&qt.computeBoneTexture(),Lt.setValue(N,"boneTexture",qt.boneTexture,Ye))}j.isBatchedMesh&&(Lt.setOptional(N,j,"batchingTexture"),Lt.setValue(N,"batchingTexture",j._matricesTexture,Ye),Lt.setOptional(N,j,"batchingIdTexture"),Lt.setValue(N,"batchingIdTexture",j._indirectTexture,Ye),Lt.setOptional(N,j,"batchingColorTexture"),j._colorsTexture!==null&&Lt.setValue(N,"batchingColorTexture",j._colorsTexture,Ye));const Bt=ee.morphAttributes;if((Bt.position!==void 0||Bt.normal!==void 0||Bt.color!==void 0)&&Ee.update(j,ee,tn),(S||Xe.receiveShadow!==j.receiveShadow)&&(Xe.receiveShadow=j.receiveShadow,Lt.setValue(N,"receiveShadow",j.receiveShadow)),J.isMeshGouraudMaterial&&J.envMap!==null&&(jt.envMap.value=Ie,jt.flipEnvMap.value=Ie.isCubeTexture&&Ie.isRenderTargetTexture===!1?-1:1),J.isMeshStandardMaterial&&J.envMap===null&&X.environment!==null&&(jt.envMapIntensity.value=X.environmentIntensity),S&&(Lt.setValue(N,"toneMappingExposure",L.toneMappingExposure),Xe.needsLights&&Or(jt,Et),me&&J.fog===!0&&fe.refreshFogUniforms(jt,me),fe.refreshMaterialUniforms(jt,J,ne,ve,m.state.transmissionRenderTarget[A.id]),Ps.upload(N,Ur(Xe),jt,Ye)),J.isShaderMaterial&&J.uniformsNeedUpdate===!0&&(Ps.upload(N,Ur(Xe),jt,Ye),J.uniformsNeedUpdate=!1),J.isSpriteMaterial&&Lt.setValue(N,"center",j.center),Lt.setValue(N,"modelViewMatrix",j.modelViewMatrix),Lt.setValue(N,"normalMatrix",j.normalMatrix),Lt.setValue(N,"modelMatrix",j.matrixWorld),J.isShaderMaterial||J.isRawShaderMaterial){const qt=J.uniformsGroups;for(let Kt=0,cr=qt.length;Kt<cr;Kt++){const zn=qt[Kt];et.update(zn,tn),et.bind(zn,tn)}}return tn}function Or(A,X){A.ambientLightColor.needsUpdate=X,A.lightProbe.needsUpdate=X,A.directionalLights.needsUpdate=X,A.directionalLightShadows.needsUpdate=X,A.pointLights.needsUpdate=X,A.pointLightShadows.needsUpdate=X,A.spotLights.needsUpdate=X,A.spotLightShadows.needsUpdate=X,A.rectAreaLights.needsUpdate=X,A.hemisphereLights.needsUpdate=X}function Gs(A){return A.isMeshLambertMaterial||A.isMeshToonMaterial||A.isMeshPhongMaterial||A.isMeshStandardMaterial||A.isShadowMaterial||A.isShaderMaterial&&A.lights===!0}this.getActiveCubeFace=function(){return D},this.getActiveMipmapLevel=function(){return H},this.getRenderTarget=function(){return q},this.setRenderTargetTextures=function(A,X,ee){const J=Fe.get(A);J.__autoAllocateDepthBuffer=A.resolveDepthBuffer===!1,J.__autoAllocateDepthBuffer===!1&&(J.__useRenderToTexture=!1),Fe.get(A.texture).__webglTexture=X,Fe.get(A.depthTexture).__webglTexture=J.__autoAllocateDepthBuffer?void 0:ee,J.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(A,X){const ee=Fe.get(A);ee.__webglFramebuffer=X,ee.__useDefaultFramebuffer=X===void 0};const Ws=N.createFramebuffer();this.setRenderTarget=function(A,X=0,ee=0){q=A,D=X,H=ee;let J=!0,j=null,me=!1,Ae=!1;if(A){const Ie=Fe.get(A);if(Ie.__useDefaultFramebuffer!==void 0)Ne.bindFramebuffer(N.FRAMEBUFFER,null),J=!1;else if(Ie.__webglFramebuffer===void 0)Ye.setupRenderTarget(A);else if(Ie.__hasExternalTextures)Ye.rebindTextures(A,Fe.get(A.texture).__webglTexture,Fe.get(A.depthTexture).__webglTexture);else if(A.depthBuffer){const _e=A.depthTexture;if(Ie.__boundDepthTexture!==_e){if(_e!==null&&Fe.has(_e)&&(A.width!==_e.image.width||A.height!==_e.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");Ye.setupDepthRenderbuffer(A)}}const Ge=A.texture;(Ge.isData3DTexture||Ge.isDataArrayTexture||Ge.isCompressedArrayTexture)&&(Ae=!0);const je=Fe.get(A).__webglFramebuffer;A.isWebGLCubeRenderTarget?(Array.isArray(je[X])?j=je[X][ee]:j=je[X],me=!0):A.samples>0&&Ye.useMultisampledRTT(A)===!1?j=Fe.get(A).__webglMultisampledFramebuffer:Array.isArray(je)?j=je[ee]:j=je,z.copy(A.viewport),K.copy(A.scissor),te=A.scissorTest}else z.copy(Be).multiplyScalar(ne).floor(),K.copy(Ze).multiplyScalar(ne).floor(),te=_t;if(ee!==0&&(j=Ws),Ne.bindFramebuffer(N.FRAMEBUFFER,j)&&J&&Ne.drawBuffers(A,j),Ne.viewport(z),Ne.scissor(K),Ne.setScissorTest(te),me){const Ie=Fe.get(A.texture);N.framebufferTexture2D(N.FRAMEBUFFER,N.COLOR_ATTACHMENT0,N.TEXTURE_CUBE_MAP_POSITIVE_X+X,Ie.__webglTexture,ee)}else if(Ae){const Ie=X;for(let Ge=0;Ge<A.textures.length;Ge++){const je=Fe.get(A.textures[Ge]);N.framebufferTextureLayer(N.FRAMEBUFFER,N.COLOR_ATTACHMENT0+Ge,je.__webglTexture,ee,Ie)}}else if(A!==null&&ee!==0){const Ie=Fe.get(A.texture);N.framebufferTexture2D(N.FRAMEBUFFER,N.COLOR_ATTACHMENT0,N.TEXTURE_2D,Ie.__webglTexture,ee)}P=-1},this.readRenderTargetPixels=function(A,X,ee,J,j,me,Ae,Ue=0){if(!(A&&A.isWebGLRenderTarget)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let Ie=Fe.get(A).__webglFramebuffer;if(A.isWebGLCubeRenderTarget&&Ae!==void 0&&(Ie=Ie[Ae]),Ie){Ne.bindFramebuffer(N.FRAMEBUFFER,Ie);try{const Ge=A.textures[Ue],je=Ge.format,_e=Ge.type;if(!qe.textureFormatReadable(je)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!qe.textureTypeReadable(_e)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}X>=0&&X<=A.width-J&&ee>=0&&ee<=A.height-j&&(A.textures.length>1&&N.readBuffer(N.COLOR_ATTACHMENT0+Ue),N.readPixels(X,ee,J,j,ke.convert(je),ke.convert(_e),me))}finally{const Ge=q!==null?Fe.get(q).__webglFramebuffer:null;Ne.bindFramebuffer(N.FRAMEBUFFER,Ge)}}},this.readRenderTargetPixelsAsync=async function(A,X,ee,J,j,me,Ae,Ue=0){if(!(A&&A.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let Ie=Fe.get(A).__webglFramebuffer;if(A.isWebGLCubeRenderTarget&&Ae!==void 0&&(Ie=Ie[Ae]),Ie)if(X>=0&&X<=A.width-J&&ee>=0&&ee<=A.height-j){Ne.bindFramebuffer(N.FRAMEBUFFER,Ie);const Ge=A.textures[Ue],je=Ge.format,_e=Ge.type;if(!qe.textureFormatReadable(je))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!qe.textureTypeReadable(_e))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");const lt=N.createBuffer();N.bindBuffer(N.PIXEL_PACK_BUFFER,lt),N.bufferData(N.PIXEL_PACK_BUFFER,me.byteLength,N.STREAM_READ),A.textures.length>1&&N.readBuffer(N.COLOR_ATTACHMENT0+Ue),N.readPixels(X,ee,J,j,ke.convert(je),ke.convert(_e),0);const vt=q!==null?Fe.get(q).__webglFramebuffer:null;Ne.bindFramebuffer(N.FRAMEBUFFER,vt);const Ft=N.fenceSync(N.SYNC_GPU_COMMANDS_COMPLETE,0);return N.flush(),await G_(N,Ft,4),N.bindBuffer(N.PIXEL_PACK_BUFFER,lt),N.getBufferSubData(N.PIXEL_PACK_BUFFER,0,me),N.deleteBuffer(lt),N.deleteSync(Ft),me}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(A,X=null,ee=0){const J=Math.pow(2,-ee),j=Math.floor(A.image.width*J),me=Math.floor(A.image.height*J),Ae=X!==null?X.x:0,Ue=X!==null?X.y:0;Ye.setTexture2D(A,0),N.copyTexSubImage2D(N.TEXTURE_2D,ee,0,0,Ae,Ue,j,me),Ne.unbindTexture()};const Xs=N.createFramebuffer(),$s=N.createFramebuffer();this.copyTextureToTexture=function(A,X,ee=null,J=null,j=0,me=null){me===null&&(j!==0?(Tr("WebGLRenderer: copyTextureToTexture function signature has changed to support src and dst mipmap levels."),me=j,j=0):me=0);let Ae,Ue,Ie,Ge,je,_e,lt,vt,Ft;const Mt=A.isCompressedTexture?A.mipmaps[me]:A.image;if(ee!==null)Ae=ee.max.x-ee.min.x,Ue=ee.max.y-ee.min.y,Ie=ee.isBox3?ee.max.z-ee.min.z:1,Ge=ee.min.x,je=ee.min.y,_e=ee.isBox3?ee.min.z:0;else{const Bt=Math.pow(2,-j);Ae=Math.floor(Mt.width*Bt),Ue=Math.floor(Mt.height*Bt),A.isDataArrayTexture?Ie=Mt.depth:A.isData3DTexture?Ie=Math.floor(Mt.depth*Bt):Ie=1,Ge=0,je=0,_e=0}J!==null?(lt=J.x,vt=J.y,Ft=J.z):(lt=0,vt=0,Ft=0);const yt=ke.convert(X.format),Xe=ke.convert(X.type);let Dt;X.isData3DTexture?(Ye.setTexture3D(X,0),Dt=N.TEXTURE_3D):X.isDataArrayTexture||X.isCompressedArrayTexture?(Ye.setTexture2DArray(X,0),Dt=N.TEXTURE_2D_ARRAY):(Ye.setTexture2D(X,0),Dt=N.TEXTURE_2D),N.pixelStorei(N.UNPACK_FLIP_Y_WEBGL,X.flipY),N.pixelStorei(N.UNPACK_PREMULTIPLY_ALPHA_WEBGL,X.premultiplyAlpha),N.pixelStorei(N.UNPACK_ALIGNMENT,X.unpackAlignment);const ht=N.getParameter(N.UNPACK_ROW_LENGTH),tn=N.getParameter(N.UNPACK_IMAGE_HEIGHT),Bn=N.getParameter(N.UNPACK_SKIP_PIXELS),S=N.getParameter(N.UNPACK_SKIP_ROWS),Et=N.getParameter(N.UNPACK_SKIP_IMAGES);N.pixelStorei(N.UNPACK_ROW_LENGTH,Mt.width),N.pixelStorei(N.UNPACK_IMAGE_HEIGHT,Mt.height),N.pixelStorei(N.UNPACK_SKIP_PIXELS,Ge),N.pixelStorei(N.UNPACK_SKIP_ROWS,je),N.pixelStorei(N.UNPACK_SKIP_IMAGES,_e);const Lt=A.isDataArrayTexture||A.isData3DTexture,jt=X.isDataArrayTexture||X.isData3DTexture;if(A.isDepthTexture){const Bt=Fe.get(A),qt=Fe.get(X),Kt=Fe.get(Bt.__renderTarget),cr=Fe.get(qt.__renderTarget);Ne.bindFramebuffer(N.READ_FRAMEBUFFER,Kt.__webglFramebuffer),Ne.bindFramebuffer(N.DRAW_FRAMEBUFFER,cr.__webglFramebuffer);for(let zn=0;zn<Ie;zn++)Lt&&(N.framebufferTextureLayer(N.READ_FRAMEBUFFER,N.COLOR_ATTACHMENT0,Fe.get(A).__webglTexture,j,_e+zn),N.framebufferTextureLayer(N.DRAW_FRAMEBUFFER,N.COLOR_ATTACHMENT0,Fe.get(X).__webglTexture,me,Ft+zn)),N.blitFramebuffer(Ge,je,Ae,Ue,lt,vt,Ae,Ue,N.DEPTH_BUFFER_BIT,N.NEAREST);Ne.bindFramebuffer(N.READ_FRAMEBUFFER,null),Ne.bindFramebuffer(N.DRAW_FRAMEBUFFER,null)}else if(j!==0||A.isRenderTargetTexture||Fe.has(A)){const Bt=Fe.get(A),qt=Fe.get(X);Ne.bindFramebuffer(N.READ_FRAMEBUFFER,Xs),Ne.bindFramebuffer(N.DRAW_FRAMEBUFFER,$s);for(let Kt=0;Kt<Ie;Kt++)Lt?N.framebufferTextureLayer(N.READ_FRAMEBUFFER,N.COLOR_ATTACHMENT0,Bt.__webglTexture,j,_e+Kt):N.framebufferTexture2D(N.READ_FRAMEBUFFER,N.COLOR_ATTACHMENT0,N.TEXTURE_2D,Bt.__webglTexture,j),jt?N.framebufferTextureLayer(N.DRAW_FRAMEBUFFER,N.COLOR_ATTACHMENT0,qt.__webglTexture,me,Ft+Kt):N.framebufferTexture2D(N.DRAW_FRAMEBUFFER,N.COLOR_ATTACHMENT0,N.TEXTURE_2D,qt.__webglTexture,me),j!==0?N.blitFramebuffer(Ge,je,Ae,Ue,lt,vt,Ae,Ue,N.COLOR_BUFFER_BIT,N.NEAREST):jt?N.copyTexSubImage3D(Dt,me,lt,vt,Ft+Kt,Ge,je,Ae,Ue):N.copyTexSubImage2D(Dt,me,lt,vt,Ge,je,Ae,Ue);Ne.bindFramebuffer(N.READ_FRAMEBUFFER,null),Ne.bindFramebuffer(N.DRAW_FRAMEBUFFER,null)}else jt?A.isDataTexture||A.isData3DTexture?N.texSubImage3D(Dt,me,lt,vt,Ft,Ae,Ue,Ie,yt,Xe,Mt.data):X.isCompressedArrayTexture?N.compressedTexSubImage3D(Dt,me,lt,vt,Ft,Ae,Ue,Ie,yt,Mt.data):N.texSubImage3D(Dt,me,lt,vt,Ft,Ae,Ue,Ie,yt,Xe,Mt):A.isDataTexture?N.texSubImage2D(N.TEXTURE_2D,me,lt,vt,Ae,Ue,yt,Xe,Mt.data):A.isCompressedTexture?N.compressedTexSubImage2D(N.TEXTURE_2D,me,lt,vt,Mt.width,Mt.height,yt,Mt.data):N.texSubImage2D(N.TEXTURE_2D,me,lt,vt,Ae,Ue,yt,Xe,Mt);N.pixelStorei(N.UNPACK_ROW_LENGTH,ht),N.pixelStorei(N.UNPACK_IMAGE_HEIGHT,tn),N.pixelStorei(N.UNPACK_SKIP_PIXELS,Bn),N.pixelStorei(N.UNPACK_SKIP_ROWS,S),N.pixelStorei(N.UNPACK_SKIP_IMAGES,Et),me===0&&X.generateMipmaps&&N.generateMipmap(Dt),Ne.unbindTexture()},this.initRenderTarget=function(A){Fe.get(A).__webglFramebuffer===void 0&&Ye.setupRenderTarget(A)},this.initTexture=function(A){A.isCubeTexture?Ye.setTextureCube(A,0):A.isData3DTexture?Ye.setTexture3D(A,0):A.isDataArrayTexture||A.isCompressedArrayTexture?Ye.setTexture2DArray(A,0):Ye.setTexture2D(A,0),Ne.unbindTexture()},this.resetState=function(){D=0,H=0,q=null,Ne.reset(),be.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return Fn}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const t=this.getContext();t.drawingBufferColorSpace=gt._getDrawingBufferColorSpace(e),t.unpackColorSpace=gt._getUnpackColorSpace()}}const Oc={type:"change"},Vo={type:"start"},Tu={type:"end"},Ts=new ou,kc=new ri,uS=Math.cos(70*H_.DEG2RAD),Gt=new Y,ln=2*Math.PI,wt={NONE:-1,ROTATE:0,DOLLY:1,PAN:2,TOUCH_ROTATE:3,TOUCH_PAN:4,TOUCH_DOLLY_PAN:5,TOUCH_DOLLY_ROTATE:6},ka=1e-6;class hS extends bg{constructor(e,t=null){super(e,t),this.state=wt.NONE,this.target=new Y,this.cursor=new Y,this.minDistance=0,this.maxDistance=1/0,this.minZoom=0,this.maxZoom=1/0,this.minTargetRadius=0,this.maxTargetRadius=1/0,this.minPolarAngle=0,this.maxPolarAngle=Math.PI,this.minAzimuthAngle=-1/0,this.maxAzimuthAngle=1/0,this.enableDamping=!1,this.dampingFactor=.05,this.enableZoom=!0,this.zoomSpeed=1,this.enableRotate=!0,this.rotateSpeed=1,this.keyRotateSpeed=1,this.enablePan=!0,this.panSpeed=1,this.screenSpacePanning=!0,this.keyPanSpeed=7,this.zoomToCursor=!1,this.autoRotate=!1,this.autoRotateSpeed=2,this.keys={LEFT:"ArrowLeft",UP:"ArrowUp",RIGHT:"ArrowRight",BOTTOM:"ArrowDown"},this.mouseButtons={LEFT:Ji.ROTATE,MIDDLE:Ji.DOLLY,RIGHT:Ji.PAN},this.touches={ONE:Ki.ROTATE,TWO:Ki.DOLLY_PAN},this.target0=this.target.clone(),this.position0=this.object.position.clone(),this.zoom0=this.object.zoom,this._domElementKeyEvents=null,this._lastPosition=new Y,this._lastQuaternion=new Di,this._lastTargetPosition=new Y,this._quat=new Di().setFromUnitVectors(e.up,new Y(0,1,0)),this._quatInverse=this._quat.clone().invert(),this._spherical=new hc,this._sphericalDelta=new hc,this._scale=1,this._panOffset=new Y,this._rotateStart=new nt,this._rotateEnd=new nt,this._rotateDelta=new nt,this._panStart=new nt,this._panEnd=new nt,this._panDelta=new nt,this._dollyStart=new nt,this._dollyEnd=new nt,this._dollyDelta=new nt,this._dollyDirection=new Y,this._mouse=new nt,this._performCursorZoom=!1,this._pointers=[],this._pointerPositions={},this._controlActive=!1,this._onPointerMove=fS.bind(this),this._onPointerDown=dS.bind(this),this._onPointerUp=pS.bind(this),this._onContextMenu=SS.bind(this),this._onMouseWheel=gS.bind(this),this._onKeyDown=vS.bind(this),this._onTouchStart=xS.bind(this),this._onTouchMove=ES.bind(this),this._onMouseDown=mS.bind(this),this._onMouseMove=_S.bind(this),this._interceptControlDown=yS.bind(this),this._interceptControlUp=MS.bind(this),this.domElement!==null&&this.connect(this.domElement),this.update()}connect(e){super.connect(e),this.domElement.addEventListener("pointerdown",this._onPointerDown),this.domElement.addEventListener("pointercancel",this._onPointerUp),this.domElement.addEventListener("contextmenu",this._onContextMenu),this.domElement.addEventListener("wheel",this._onMouseWheel,{passive:!1}),this.domElement.getRootNode().addEventListener("keydown",this._interceptControlDown,{passive:!0,capture:!0}),this.domElement.style.touchAction="none"}disconnect(){this.domElement.removeEventListener("pointerdown",this._onPointerDown),this.domElement.removeEventListener("pointermove",this._onPointerMove),this.domElement.removeEventListener("pointerup",this._onPointerUp),this.domElement.removeEventListener("pointercancel",this._onPointerUp),this.domElement.removeEventListener("wheel",this._onMouseWheel),this.domElement.removeEventListener("contextmenu",this._onContextMenu),this.stopListenToKeyEvents(),this.domElement.getRootNode().removeEventListener("keydown",this._interceptControlDown,{capture:!0}),this.domElement.style.touchAction="auto"}dispose(){this.disconnect()}getPolarAngle(){return this._spherical.phi}getAzimuthalAngle(){return this._spherical.theta}getDistance(){return this.object.position.distanceTo(this.target)}listenToKeyEvents(e){e.addEventListener("keydown",this._onKeyDown),this._domElementKeyEvents=e}stopListenToKeyEvents(){this._domElementKeyEvents!==null&&(this._domElementKeyEvents.removeEventListener("keydown",this._onKeyDown),this._domElementKeyEvents=null)}saveState(){this.target0.copy(this.target),this.position0.copy(this.object.position),this.zoom0=this.object.zoom}reset(){this.target.copy(this.target0),this.object.position.copy(this.position0),this.object.zoom=this.zoom0,this.object.updateProjectionMatrix(),this.dispatchEvent(Oc),this.update(),this.state=wt.NONE}update(e=null){const t=this.object.position;Gt.copy(t).sub(this.target),Gt.applyQuaternion(this._quat),this._spherical.setFromVector3(Gt),this.autoRotate&&this.state===wt.NONE&&this._rotateLeft(this._getAutoRotationAngle(e)),this.enableDamping?(this._spherical.theta+=this._sphericalDelta.theta*this.dampingFactor,this._spherical.phi+=this._sphericalDelta.phi*this.dampingFactor):(this._spherical.theta+=this._sphericalDelta.theta,this._spherical.phi+=this._sphericalDelta.phi);let n=this.minAzimuthAngle,a=this.maxAzimuthAngle;isFinite(n)&&isFinite(a)&&(n<-Math.PI?n+=ln:n>Math.PI&&(n-=ln),a<-Math.PI?a+=ln:a>Math.PI&&(a-=ln),n<=a?this._spherical.theta=Math.max(n,Math.min(a,this._spherical.theta)):this._spherical.theta=this._spherical.theta>(n+a)/2?Math.max(n,this._spherical.theta):Math.min(a,this._spherical.theta)),this._spherical.phi=Math.max(this.minPolarAngle,Math.min(this.maxPolarAngle,this._spherical.phi)),this._spherical.makeSafe(),this.enableDamping===!0?this.target.addScaledVector(this._panOffset,this.dampingFactor):this.target.add(this._panOffset),this.target.sub(this.cursor),this.target.clampLength(this.minTargetRadius,this.maxTargetRadius),this.target.add(this.cursor);let o=!1;if(this.zoomToCursor&&this._performCursorZoom||this.object.isOrthographicCamera)this._spherical.radius=this._clampDistance(this._spherical.radius);else{const u=this._spherical.radius;this._spherical.radius=this._clampDistance(this._spherical.radius*this._scale),o=u!=this._spherical.radius}if(Gt.setFromSpherical(this._spherical),Gt.applyQuaternion(this._quatInverse),t.copy(this.target).add(Gt),this.object.lookAt(this.target),this.enableDamping===!0?(this._sphericalDelta.theta*=1-this.dampingFactor,this._sphericalDelta.phi*=1-this.dampingFactor,this._panOffset.multiplyScalar(1-this.dampingFactor)):(this._sphericalDelta.set(0,0,0),this._panOffset.set(0,0,0)),this.zoomToCursor&&this._performCursorZoom){let u=null;if(this.object.isPerspectiveCamera){const h=Gt.length();u=this._clampDistance(h*this._scale);const p=h-u;this.object.position.addScaledVector(this._dollyDirection,p),this.object.updateMatrixWorld(),o=!!p}else if(this.object.isOrthographicCamera){const h=new Y(this._mouse.x,this._mouse.y,0);h.unproject(this.object);const p=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),this.object.updateProjectionMatrix(),o=p!==this.object.zoom;const f=new Y(this._mouse.x,this._mouse.y,0);f.unproject(this.object),this.object.position.sub(f).add(h),this.object.updateMatrixWorld(),u=Gt.length()}else console.warn("WARNING: OrbitControls.js encountered an unknown camera type - zoom to cursor disabled."),this.zoomToCursor=!1;u!==null&&(this.screenSpacePanning?this.target.set(0,0,-1).transformDirection(this.object.matrix).multiplyScalar(u).add(this.object.position):(Ts.origin.copy(this.object.position),Ts.direction.set(0,0,-1).transformDirection(this.object.matrix),Math.abs(this.object.up.dot(Ts.direction))<uS?this.object.lookAt(this.target):(kc.setFromNormalAndCoplanarPoint(this.object.up,this.target),Ts.intersectPlane(kc,this.target))))}else if(this.object.isOrthographicCamera){const u=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),u!==this.object.zoom&&(this.object.updateProjectionMatrix(),o=!0)}return this._scale=1,this._performCursorZoom=!1,o||this._lastPosition.distanceToSquared(this.object.position)>ka||8*(1-this._lastQuaternion.dot(this.object.quaternion))>ka||this._lastTargetPosition.distanceToSquared(this.target)>ka?(this.dispatchEvent(Oc),this._lastPosition.copy(this.object.position),this._lastQuaternion.copy(this.object.quaternion),this._lastTargetPosition.copy(this.target),!0):!1}_getAutoRotationAngle(e){return e!==null?ln/60*this.autoRotateSpeed*e:ln/60/60*this.autoRotateSpeed}_getZoomScale(e){const t=Math.abs(e*.01);return Math.pow(.95,this.zoomSpeed*t)}_rotateLeft(e){this._sphericalDelta.theta-=e}_rotateUp(e){this._sphericalDelta.phi-=e}_panLeft(e,t){Gt.setFromMatrixColumn(t,0),Gt.multiplyScalar(-e),this._panOffset.add(Gt)}_panUp(e,t){this.screenSpacePanning===!0?Gt.setFromMatrixColumn(t,1):(Gt.setFromMatrixColumn(t,0),Gt.crossVectors(this.object.up,Gt)),Gt.multiplyScalar(e),this._panOffset.add(Gt)}_pan(e,t){const n=this.domElement;if(this.object.isPerspectiveCamera){const a=this.object.position;Gt.copy(a).sub(this.target);let o=Gt.length();o*=Math.tan(this.object.fov/2*Math.PI/180),this._panLeft(2*e*o/n.clientHeight,this.object.matrix),this._panUp(2*t*o/n.clientHeight,this.object.matrix)}else this.object.isOrthographicCamera?(this._panLeft(e*(this.object.right-this.object.left)/this.object.zoom/n.clientWidth,this.object.matrix),this._panUp(t*(this.object.top-this.object.bottom)/this.object.zoom/n.clientHeight,this.object.matrix)):(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - pan disabled."),this.enablePan=!1)}_dollyOut(e){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale/=e:(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled."),this.enableZoom=!1)}_dollyIn(e){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale*=e:(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled."),this.enableZoom=!1)}_updateZoomParameters(e,t){if(!this.zoomToCursor)return;this._performCursorZoom=!0;const n=this.domElement.getBoundingClientRect(),a=e-n.left,o=t-n.top,u=n.width,h=n.height;this._mouse.x=a/u*2-1,this._mouse.y=-(o/h)*2+1,this._dollyDirection.set(this._mouse.x,this._mouse.y,1).unproject(this.object).sub(this.object.position).normalize()}_clampDistance(e){return Math.max(this.minDistance,Math.min(this.maxDistance,e))}_handleMouseDownRotate(e){this._rotateStart.set(e.clientX,e.clientY)}_handleMouseDownDolly(e){this._updateZoomParameters(e.clientX,e.clientX),this._dollyStart.set(e.clientX,e.clientY)}_handleMouseDownPan(e){this._panStart.set(e.clientX,e.clientY)}_handleMouseMoveRotate(e){this._rotateEnd.set(e.clientX,e.clientY),this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);const t=this.domElement;this._rotateLeft(ln*this._rotateDelta.x/t.clientHeight),this._rotateUp(ln*this._rotateDelta.y/t.clientHeight),this._rotateStart.copy(this._rotateEnd),this.update()}_handleMouseMoveDolly(e){this._dollyEnd.set(e.clientX,e.clientY),this._dollyDelta.subVectors(this._dollyEnd,this._dollyStart),this._dollyDelta.y>0?this._dollyOut(this._getZoomScale(this._dollyDelta.y)):this._dollyDelta.y<0&&this._dollyIn(this._getZoomScale(this._dollyDelta.y)),this._dollyStart.copy(this._dollyEnd),this.update()}_handleMouseMovePan(e){this._panEnd.set(e.clientX,e.clientY),this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd),this.update()}_handleMouseWheel(e){this._updateZoomParameters(e.clientX,e.clientY),e.deltaY<0?this._dollyIn(this._getZoomScale(e.deltaY)):e.deltaY>0&&this._dollyOut(this._getZoomScale(e.deltaY)),this.update()}_handleKeyDown(e){let t=!1;switch(e.code){case this.keys.UP:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateUp(ln*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,this.keyPanSpeed),t=!0;break;case this.keys.BOTTOM:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateUp(-ln*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,-this.keyPanSpeed),t=!0;break;case this.keys.LEFT:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateLeft(ln*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(this.keyPanSpeed,0),t=!0;break;case this.keys.RIGHT:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateLeft(-ln*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(-this.keyPanSpeed,0),t=!0;break}t&&(e.preventDefault(),this.update())}_handleTouchStartRotate(e){if(this._pointers.length===1)this._rotateStart.set(e.pageX,e.pageY);else{const t=this._getSecondPointerPosition(e),n=.5*(e.pageX+t.x),a=.5*(e.pageY+t.y);this._rotateStart.set(n,a)}}_handleTouchStartPan(e){if(this._pointers.length===1)this._panStart.set(e.pageX,e.pageY);else{const t=this._getSecondPointerPosition(e),n=.5*(e.pageX+t.x),a=.5*(e.pageY+t.y);this._panStart.set(n,a)}}_handleTouchStartDolly(e){const t=this._getSecondPointerPosition(e),n=e.pageX-t.x,a=e.pageY-t.y,o=Math.sqrt(n*n+a*a);this._dollyStart.set(0,o)}_handleTouchStartDollyPan(e){this.enableZoom&&this._handleTouchStartDolly(e),this.enablePan&&this._handleTouchStartPan(e)}_handleTouchStartDollyRotate(e){this.enableZoom&&this._handleTouchStartDolly(e),this.enableRotate&&this._handleTouchStartRotate(e)}_handleTouchMoveRotate(e){if(this._pointers.length==1)this._rotateEnd.set(e.pageX,e.pageY);else{const n=this._getSecondPointerPosition(e),a=.5*(e.pageX+n.x),o=.5*(e.pageY+n.y);this._rotateEnd.set(a,o)}this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);const t=this.domElement;this._rotateLeft(ln*this._rotateDelta.x/t.clientHeight),this._rotateUp(ln*this._rotateDelta.y/t.clientHeight),this._rotateStart.copy(this._rotateEnd)}_handleTouchMovePan(e){if(this._pointers.length===1)this._panEnd.set(e.pageX,e.pageY);else{const t=this._getSecondPointerPosition(e),n=.5*(e.pageX+t.x),a=.5*(e.pageY+t.y);this._panEnd.set(n,a)}this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd)}_handleTouchMoveDolly(e){const t=this._getSecondPointerPosition(e),n=e.pageX-t.x,a=e.pageY-t.y,o=Math.sqrt(n*n+a*a);this._dollyEnd.set(0,o),this._dollyDelta.set(0,Math.pow(this._dollyEnd.y/this._dollyStart.y,this.zoomSpeed)),this._dollyOut(this._dollyDelta.y),this._dollyStart.copy(this._dollyEnd);const u=(e.pageX+t.x)*.5,h=(e.pageY+t.y)*.5;this._updateZoomParameters(u,h)}_handleTouchMoveDollyPan(e){this.enableZoom&&this._handleTouchMoveDolly(e),this.enablePan&&this._handleTouchMovePan(e)}_handleTouchMoveDollyRotate(e){this.enableZoom&&this._handleTouchMoveDolly(e),this.enableRotate&&this._handleTouchMoveRotate(e)}_addPointer(e){this._pointers.push(e.pointerId)}_removePointer(e){delete this._pointerPositions[e.pointerId];for(let t=0;t<this._pointers.length;t++)if(this._pointers[t]==e.pointerId){this._pointers.splice(t,1);return}}_isTrackingPointer(e){for(let t=0;t<this._pointers.length;t++)if(this._pointers[t]==e.pointerId)return!0;return!1}_trackPointer(e){let t=this._pointerPositions[e.pointerId];t===void 0&&(t=new nt,this._pointerPositions[e.pointerId]=t),t.set(e.pageX,e.pageY)}_getSecondPointerPosition(e){const t=e.pointerId===this._pointers[0]?this._pointers[1]:this._pointers[0];return this._pointerPositions[t]}_customWheelEvent(e){const t=e.deltaMode,n={clientX:e.clientX,clientY:e.clientY,deltaY:e.deltaY};switch(t){case 1:n.deltaY*=16;break;case 2:n.deltaY*=100;break}return e.ctrlKey&&!this._controlActive&&(n.deltaY*=10),n}}function dS(r){this.enabled!==!1&&(this._pointers.length===0&&(this.domElement.setPointerCapture(r.pointerId),this.domElement.addEventListener("pointermove",this._onPointerMove),this.domElement.addEventListener("pointerup",this._onPointerUp)),!this._isTrackingPointer(r)&&(this._addPointer(r),r.pointerType==="touch"?this._onTouchStart(r):this._onMouseDown(r)))}function fS(r){this.enabled!==!1&&(r.pointerType==="touch"?this._onTouchMove(r):this._onMouseMove(r))}function pS(r){switch(this._removePointer(r),this._pointers.length){case 0:this.domElement.releasePointerCapture(r.pointerId),this.domElement.removeEventListener("pointermove",this._onPointerMove),this.domElement.removeEventListener("pointerup",this._onPointerUp),this.dispatchEvent(Tu),this.state=wt.NONE;break;case 1:const e=this._pointers[0],t=this._pointerPositions[e];this._onTouchStart({pointerId:e,pageX:t.x,pageY:t.y});break}}function mS(r){let e;switch(r.button){case 0:e=this.mouseButtons.LEFT;break;case 1:e=this.mouseButtons.MIDDLE;break;case 2:e=this.mouseButtons.RIGHT;break;default:e=-1}switch(e){case Ji.DOLLY:if(this.enableZoom===!1)return;this._handleMouseDownDolly(r),this.state=wt.DOLLY;break;case Ji.ROTATE:if(r.ctrlKey||r.metaKey||r.shiftKey){if(this.enablePan===!1)return;this._handleMouseDownPan(r),this.state=wt.PAN}else{if(this.enableRotate===!1)return;this._handleMouseDownRotate(r),this.state=wt.ROTATE}break;case Ji.PAN:if(r.ctrlKey||r.metaKey||r.shiftKey){if(this.enableRotate===!1)return;this._handleMouseDownRotate(r),this.state=wt.ROTATE}else{if(this.enablePan===!1)return;this._handleMouseDownPan(r),this.state=wt.PAN}break;default:this.state=wt.NONE}this.state!==wt.NONE&&this.dispatchEvent(Vo)}function _S(r){switch(this.state){case wt.ROTATE:if(this.enableRotate===!1)return;this._handleMouseMoveRotate(r);break;case wt.DOLLY:if(this.enableZoom===!1)return;this._handleMouseMoveDolly(r);break;case wt.PAN:if(this.enablePan===!1)return;this._handleMouseMovePan(r);break}}function gS(r){this.enabled===!1||this.enableZoom===!1||this.state!==wt.NONE||(r.preventDefault(),this.dispatchEvent(Vo),this._handleMouseWheel(this._customWheelEvent(r)),this.dispatchEvent(Tu))}function vS(r){this.enabled!==!1&&this._handleKeyDown(r)}function xS(r){switch(this._trackPointer(r),this._pointers.length){case 1:switch(this.touches.ONE){case Ki.ROTATE:if(this.enableRotate===!1)return;this._handleTouchStartRotate(r),this.state=wt.TOUCH_ROTATE;break;case Ki.PAN:if(this.enablePan===!1)return;this._handleTouchStartPan(r),this.state=wt.TOUCH_PAN;break;default:this.state=wt.NONE}break;case 2:switch(this.touches.TWO){case Ki.DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchStartDollyPan(r),this.state=wt.TOUCH_DOLLY_PAN;break;case Ki.DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchStartDollyRotate(r),this.state=wt.TOUCH_DOLLY_ROTATE;break;default:this.state=wt.NONE}break;default:this.state=wt.NONE}this.state!==wt.NONE&&this.dispatchEvent(Vo)}function ES(r){switch(this._trackPointer(r),this.state){case wt.TOUCH_ROTATE:if(this.enableRotate===!1)return;this._handleTouchMoveRotate(r),this.update();break;case wt.TOUCH_PAN:if(this.enablePan===!1)return;this._handleTouchMovePan(r),this.update();break;case wt.TOUCH_DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchMoveDollyPan(r),this.update();break;case wt.TOUCH_DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchMoveDollyRotate(r),this.update();break;default:this.state=wt.NONE}}function SS(r){this.enabled!==!1&&r.preventDefault()}function yS(r){r.key==="Control"&&(this._controlActive=!0,this.domElement.getRootNode().addEventListener("keyup",this._interceptControlUp,{passive:!0,capture:!0}))}function MS(r){r.key==="Control"&&(this._controlActive=!1,this.domElement.getRootNode().removeEventListener("keyup",this._interceptControlUp,{passive:!0,capture:!0}))}function TS(r,e,t){const n=new cS({canvas:r,antialias:!0,alpha:!1});n.setPixelRatio(Math.min(devicePixelRatio,1.6));const a=new pg;a.background=new ft(328966),a.fog=new Bo(328966,.115);const o=new mn(36,1,.035,32);o.up.set(0,0,1);const u=new hS(o,r);u.enablePan=!1,u.minDistance=.7,u.maxDistance=4,u.maxPolarAngle=Math.PI*.48;const h=new Y,p=()=>Math.max(1.2,1.32*r.clientHeight/r.clientWidth);let f=p();function g(){u.target.copy(h),o.position.copy(h).addScaledVector(new Y(.98,1.02,.59),p()),u.update()}const v=new Sg(16776695,8622473,2.3),x=new Tg(16774884,2.8);x.position.set(-3,3,4),a.add(v,x);const y=document.createElement("canvas");y.width=y.height=128;const R=y.getContext("2d");R.fillStyle="#0b0c0e",R.fillRect(0,0,128,128),R.fillStyle="#34363a",R.fillRect(0,0,2,128),R.fillRect(0,0,128,2);const C=new lc(y);C.wrapS=C.wrapT=Ls,C.repeat.set(120,120),C.colorSpace=dn,C.anisotropy=Math.min(8,n.capabilities.getMaxAnisotropy());const E=new _n(new ar(24,24),new Ns({map:C}));a.add(E);const m=document.createElement("canvas");m.width=m.height=96;const O=m.getContext("2d"),U=O.createRadialGradient(48,48,6,48,48,48);U.addColorStop(0,"rgba(35,44,39,.37)"),U.addColorStop(1,"rgba(35,44,39,0)"),O.fillStyle=U,O.fillRect(0,0,96,96);const L=new _n(new ar(.78,1.05),new Ns({map:new lc(m),transparent:!0,depthWrite:!1}));a.add(L);let B=0;const D=t.layout.map(([z,K,te])=>{const Q=new Int16Array(e,B,3*K);B+=Q.byteLength;const ue=new Uint32Array(e.slice(B,B+te*4));B+=ue.byteLength;const se=new hi;se.setAttribute("position",new li(Float32Array.from(Q,Pe=>Pe*.001),3)),se.setIndex(new bn(ue,1)),se.computeVertexNormals();const ne=t.wheel_bodies.includes(z)?3553339:z===t.chassis?7830400:9869725,we=new _n(se,new vg({color:ne,roughness:.7,metalness:.24}));return a.add(we),[z,we]});let H=0,q=0;const P=new Y,T=new Y;return g(),{resetCamera:g,draw(z){if(H!==r.clientWidth||q!==r.clientHeight){H=r.clientWidth,q=r.clientHeight;const ue=p();o.position.sub(u.target).multiplyScalar(ue/f).add(u.target),f=ue,n.setSize(H,q,!1),o.aspect=H/q,o.updateProjectionMatrix()}const K=z.d.xpos,te=z.d.xquat;for(const[ue,se]of D){se.position.fromArray(K,3*ue);const ve=4*ue;se.quaternion.set(te[ve+1],te[ve+2],te[ve+3],te[ve])}const Q=t.chassis*3;T.set(K[Q],K[Q+1],H<620?.27:.21),P.copy(T).sub(h),u.target.add(P),o.position.add(P),h.copy(T),L.position.set(K[Q],K[Q+1],.002),L.rotation.z=Math.atan2(-z.d.xmat[t.chassis*9+1],z.d.xmat[t.chassis*9+4]),L.material.opacity=Math.min(1,.38/Math.max(.38,K[Q+2])),E.position.set(Math.round(K[Q]/.2)*.2,Math.round(K[Q+1]/.2)*.2,0),u.update(),n.render(a,o)}}}const wS=""+new URL("wilhelm-9W78Kp-b.mp3",import.meta.url).href,bS=""+new URL("okay-BfptI6dE.mp3",import.meta.url).href;function AS(){let r,e,t,n=0,a=!0;function o(){!a||!window.AudioContext||(r??(r=new AudioContext),r.state==="suspended"&&r.resume().catch(()=>{}),e||(e=Object.fromEntries(Object.entries({jump:wS,reset:bS}).map(([u,h])=>[u,fetch(h).then(p=>p.arrayBuffer()).then(p=>r.decodeAudioData(p)).catch(()=>null)]))))}return window.addEventListener("pointerdown",o,{capture:!0}),window.addEventListener("pointerup",o,{capture:!0}),window.addEventListener("keydown",o,{capture:!0}),{async play(u){const h=++n;if(t==null||t.stop(),!a||!e)return;const p=await e[u];if(!p||h!==n||r.state!=="running")return;const f=r.createGain();f.gain.value=u==="jump"?.52:.78;const g=r.createBufferSource();g.buffer=p,g.connect(f).connect(r.destination),g.onended=()=>{g.disconnect(),f.disconnect(),t===g&&(t=null)},t=g,g.start()},toggle(){return a=!a,a?o():(n++,t==null||t.stop()),a}}}const kt=r=>document.getElementById(r);for(const[r,e]of Object.entries({github:qm,keyboard:Wc,focus:$m}))document.querySelector(`[data-lucide="${r}"]`).replaceChildren(Rr(e));const RS={move:[["KeyW","前进",Xm],["KeyS","后退",Hm],["KeyA","左移",Vm],["KeyD","右移",Gm]],actions:[["Space","跳跃",Wm],["KeyR","重置",Ym]]},CS=[["W / S","前进 / 后退"],["A / D","左移 / 右移"],["← / → · Q / E","左转 / 右转"],["↑ / ↓","抬头 / 抬尾"],["空格","跳跃"],["R","重置"]],PS=[["左摇杆","前后 / 横移"],["右摇杆","转向 / 俯仰"],["A","跳跃"],["Menu","重置"]],DS=[["十字键","前后 / 横移"],["摇杆左右","转向"],["摇杆上下","俯仰"]],wu=matchMedia("(pointer: coarse)"),Os=new Set,ks=new Map,Go=new Map,bu={ArrowLeft:"KeyQ",ArrowRight:"KeyE"},LS=new Set(["KeyQ","KeyE","ArrowUp","ArrowDown"]),In=kt("stick"),Au=In.querySelector(".knob");let wr=null,Wo=0,Xo=0;const Ro=AS();kt("sound").replaceChildren(Rr(Xc));kt("sound").onclick=()=>{const r=Ro.toggle();kt("sound").replaceChildren(Rr(r?Xc:Km)),kt("sound").setAttribute("aria-pressed",String(r)),kt("sound").title=r?"关闭音效":"开启音效"};let en,xr,br=!1,Ar=!1,Ds=!1,Bc=!1,zc=!1;function $o(r){const e=wu.matches;kt("guideTitle").textContent=r?"Xbox 手柄":e?"触屏手柄":"键盘操作",kt("inputIcon").replaceChildren(Rr(r||e?jm:Wc)),kt("guide").replaceChildren(...(r?PS:e?DS:CS).flatMap(([t,n])=>{const a=document.createElement("dt"),o=document.createElement("dd");return a.textContent=t,o.textContent=n,[a,o]}))}$o(!1);wu.addEventListener("change",()=>$o(Ds));function Co(r){r==="Space"&&(br=!0),r==="KeyR"&&(Ar=!0)}for(const[r,e]of Object.entries(RS))for(const[t,n,a]of e){const o=document.createElement("button");o.type="button",o.title=n,o.setAttribute("aria-label",n),o.append(Rr(a)),r==="actions"&&o.append(document.createTextNode(n)),t==="Space"&&(o.className="jump"),o.onpointerdown=u=>{u.preventDefault(),o.setPointerCapture(u.pointerId),ks.set(u.pointerId,t),Co(t)},o.onlostpointercapture=o.onpointerup=o.onpointercancel=u=>ks.delete(u.pointerId),o.onclick=u=>{u.detail||Co(t)},Go.set(t,o),kt(r).append(o)}for(const r of["keydown","keyup"])window.addEventListener(r,e=>{var n,a;if(e.ctrlKey||e.metaKey||e.altKey)return;const t=bu[e.code]||e.code;!Go.has(t)&&!LS.has(t)||e.code==="Space"&&((a=(n=e.target).closest)!=null&&a.call(n,"button:not(.jump),a"))||(e.preventDefault(),r==="keyup"?Os.delete(e.code):e.repeat||(Os.add(e.code),Co(t)))});function Ru(r){if(r.pointerId!==wr)return;const e=In.getBoundingClientRect(),t=e.width*.27,n=(r.clientX-e.left-e.width/2)/t,a=(r.clientY-e.top-e.height/2)/t,o=Math.hypot(n,a),u=Math.max(1,o);Au.style.transform=`translate(${n/u*t}px,${a/u*t}px)`;const h=Math.max(0,(Math.min(o,1)-.13)/.87);Wo=o?-n/o*h:0,Xo=o?-a/o*h:0}function Cu(){wr=null,Wo=Xo=0,In.classList.remove("dragging"),Au.style.transform=""}In.onpointerdown=r=>{wr===null&&(r.preventDefault(),wr=r.pointerId,In.setPointerCapture(r.pointerId),In.classList.add("dragging"),Ru(r))};In.onpointermove=Ru;In.onpointerup=In.onpointercancel=In.onlostpointercapture=r=>{r.pointerId===wr&&Cu()};function Hs(){Os.clear(),ks.clear(),br=Ar=!1,Cu()}window.addEventListener("blur",Hs);document.addEventListener("visibilitychange",Hs);var Vc;(Vc=window.screen.orientation)==null||Vc.addEventListener("change",Hs);kt("camera").onclick=()=>xr==null?void 0:xr.resetCamera();function FS(){var o,u,h;const r=new Set([...Array.from(Os,p=>bu[p]||p),...ks.values()]);for(const[p,f]of Go)f.classList.toggle("active",r.has(p));const e=[r.has("KeyW")-r.has("KeyS"),r.has("KeyA")-r.has("KeyD"),r.has("KeyQ")-r.has("KeyE")+Wo,r.has("ArrowUp")-r.has("ArrowDown")+Xo],t=Array.from(((o=navigator.getGamepads)==null?void 0:o.call(navigator))||[]).find(p=>(p==null?void 0:p.mapping)==="standard");!!t!==Ds&&(Ds=!!t,$o(Ds));const n=!!((u=t==null?void 0:t.buttons[0])!=null&&u.pressed),a=!!((h=t==null?void 0:t.buttons[9])!=null&&h.pressed);if(t&&document.hasFocus()){for(const[p,f]of[1,0,2,3].entries()){const g=t.axes[f]||0;e[p]-=Math.sign(g)*Math.max(0,(Math.abs(g)-.16)/.84)}n&&!Bc&&(br=!0),a&&!zc&&(Ar=!0)}return Bc=n,zc=a,e.map((p,f)=>Math.max(-1,Math.min(1,p))*en.c.full[f])}async function Pu(r){const e=await fetch(r);if(!e.ok)throw Error(`资源加载失败 (${e.status})`);return e}async function Hc(r){const e=await(await Pu("./generated/"+r)).arrayBuffer(),t=new Uint8Array(e,0,2);return t[0]!==31||t[1]!==139?e:new Response(new Blob([e]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()}function IS(){const{forward:r,left:e,yaw:t,pitch:n}=en.motion();for(const[a,o,u]of[["forward",r,2],["left",e,2],["yaw",t*180/Math.PI,1],["pitch",n*180/Math.PI,1]])kt(a).textContent=(Math.abs(o)<.5*10**-u?0:o).toFixed(u);kt("state").textContent=en.phase,kt("clock").textContent=en.d.time.toFixed(2)+" s",kt("contact").textContent=en.contactMask().toString(2).replaceAll("0","").length,kt("notice").textContent=en.d.time<en.messageUntil?en.message:""}async function US(){const[r,e,t,n]=await Promise.all([km({locateFile:()=>Bm}),Pu("./generated/robot.json").then(g=>g.json()),Hc("robot.mjb.gz"),Hc("cad.bin.gz")]);r.FS.writeFile("/robot.mjb",new Uint8Array(t),{canOwn:!0});const a=new r.MjVFS,o=r.MjModel.from_binary_path("/robot.mjb",a);a.delete(),r.FS.unlink("/robot.mjb"),en=new Jm(r,o,e),xr=TS(kt("scene"),n,e),Hs(),kt("lamp").classList.add("live");let u=performance.now(),h=0,p=0;function f(g){const v=FS();Ar?(en.reset(),h=0,Ro.play("reset")):br&&en.requestJump(v),br=Ar=!1,h+=Math.min(.064,(g-u)/1e3),u=g;const x=en.jumping&&en.landing===null;for(;h>=e.dt;)en.step(v),h-=e.dt;x&&en.landing!==null&&Ro.play("jump"),g>=p&&(IS(),p=g+65),xr.draw(en),requestAnimationFrame(f)}requestAnimationFrame(f)}US().catch(r=>{console.error(r),kt("state").textContent="加载失败",kt("notice").textContent=r.message+" · 请刷新重试"});const NS=Object.freeze(Object.defineProperty({__proto__:null},Symbol.toStringTag,{value:"Module"}));
