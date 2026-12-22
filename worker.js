importScripts('/pyodide/pyodide.js')
onmessage=async({data:{code,file}})=>{
 try{
 const py=await loadPyodide({indexURL:location.origin+'/pyodide/',stdout:s=>postMessage({line:s}),stderr:s=>postMessage({line:s})})
 if(/\bdocx\b/.test(code))await py.loadPackage('python-docx')
 await py.loadPackagesFromImports(code)
 py.FS.mkdir('/job');py.FS.chdir('/job')
 if(file)py.FS.writeFile('input.'+file.name.split('.').pop().replace(/[^a-z0-9]/gi,''),new Uint8Array(await file.arrayBuffer()))
 await py.runPythonAsync("import os\nos.environ['MPLBACKEND']='Agg'")
 await py.runPythonAsync(code)
 for(const name of py.FS.readdir('/job')){
 if(!name.startsWith('input.')&&/\.(png|jpe?g|csv|docx|xlsx|pdf|txt|json|zip)$/i.test(name))
 postMessage({name,bytes:py.FS.readFile('/job/'+name)})
 }
 postMessage({done:true})
 }catch(e){postMessage({line:String(e),done:true})}
}
