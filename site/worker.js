'use strict';
const base=new URL('./vendor/',self.location.href).href;
let ready;
async function boot(){
  importScripts(base+'pyodide.js');
  const py=await loadPyodide({indexURL:base,fullStdLib:false});
  const lock=await (await fetch(base+'pyodide-lock.json')).json();
  const extras=['sqlite3','hashlib','ssl','lzma','decimal','zoneinfo','bz2','pyexpat'].filter(k=>lock.packages[k]);
  if(extras.length)await py.loadPackage(extras);
  return py;
}
const harness=String.raw`
import io, contextlib, ast, tempfile, os, traceback, json, sys, pathlib
payload=json.loads(payload)
class Capture(io.StringIO):
    def write(self,text):
        if self.tell()+len(text)>64000:
            raise RuntimeError('Console limit reached (64,000 characters).')
        return super().write(text)
def run_case(source, sample, stdin, filetext):
    stdout, stderr = Capture(), Capture()
    oldin, cwd = sys.stdin, os.getcwd()
    failed=False
    with tempfile.TemporaryDirectory() as directory:
        try:
            os.chdir(directory)
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                value = ast.literal_eval(sample)
                sys.stdin = io.StringIO(str(value)+'\n' if stdin is None else stdin)
                pathlib.Path('input.txt').write_text(str(value) if filetext is None else filetext,encoding='utf-8')
                env={'__name__':'__main__','data':value}
                exec(compile(source,'lesson.py','exec'),env)
        except BaseException:
            failed=True
            stderr.seek(0,2)
            io.StringIO.write(stderr, traceback.format_exc()[-4000:])
        finally:
            sys.stdin=oldin
            os.chdir(cwd)
    return dict(out=stdout.getvalue().removesuffix('\n'),err=stderr.getvalue(),failed=failed)
json.dumps([run_case(payload['source'],v,payload.get('stdin'),payload.get('file')) for v in payload['samples']])
`;
onmessage=async ({data})=>{
  try{
    const py=await (ready??=boot());
    postMessage({started:true});
    const start=performance.now();
    const env=py.toPy({payload:JSON.stringify(data)});
    try{
      const results=JSON.parse(py.runPython(harness,{globals:env}));
      postMessage({results,ms:Math.round(performance.now()-start)});
    }finally{env.destroy()}
  }catch(e){postMessage({error:String(e)})}
};
