// OpenDots Community
(()=>{
const locale=localStorage.getItem('opendots-language')||dotPrefs.language
const pl=locale==='pl'
const mint='/Dot.png?v=mint14'
const host=document.createElement('div')
document.body.append(host)
const ui=host.attachShadow({mode:'closed'})
ui.innerHTML=`<style>
button{cursor:pointer;font:14px 'Segoe UI';border:none;color:#edf5ff;background:#262942;padding:10px 14px;border-radius:14px}
button:hover{background:#414d77}
#dot{position:fixed;right:14px;top:66px;z-index:43;background:#102123;border:1px solid #386d69;box-shadow:0 3px 14px #0003;padding:6px;display:flex;align-items:center}
img{width:36px;height:36px;animation:bob 4s infinite ease-in-out}@keyframes bob{50%{transform:translateY(-3px)}}@media(prefers-reduced-motion:reduce){img{animation:none}}
dialog{background:#121528;color:white;padding:0;border:1px solid #525b81;border-radius:22px;width:min(940px,94vw);height:min(740px,90vh);overflow:hidden}
dialog::backdrop{background:#05081999;backdrop-filter:blur(4px)}
iframe{width:100%;height:100%;border:0}
</style><button id="dot" title="OpenDots (Alt+D)" aria-label="OpenDots"><img src="/Dot.png?v=mint14"></button><dialog><iframe title="Dot" allow="clipboard-read; clipboard-write"></iframe></dialog>`
const dlg=ui.querySelector('dialog'),frame=ui.querySelector('iframe')
function open(){
 if(!frame.src)frame.src='/lab.html?v=mint14'
 dlg.showModal()
}
ui.querySelector('button').onclick=open
window.addEventListener('keydown',e=>{if(e.altKey&&e.key==='d'){e.preventDefault();open()}})
window.addEventListener('message',e=>{
 if(e.origin!==location.origin||e.source!==frame.contentWindow)return
 let {action,text}=e.data||{}
 if(action==='language'){location.reload();return}
 if(action==='close')dlg.close()
 if(action==='insert'){
 const p=document.querySelector('#chat-input')
 if(!p||p.innerText.trim()){alert(pl?'Otwórz pusty edytor wiadomości.':'Open an empty chat input first.');return}
 dlg.close();p.focus();document.execCommand('insertText',false,text)
 }
 if(action==='last'){
 const blocks=[...document.querySelectorAll('pre code,pre')].filter(n=>n.innerText.trim())
 frame.contentWindow.postMessage({code:blocks.at(-1)?.innerText||''},location.origin)
 }
})
})()
