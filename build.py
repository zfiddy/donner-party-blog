import re,subprocess
# Builds site/index.html (what goes on Netlify) from source.html.
# Needs: npm install esbuild@0.24.0  (in this folder)
p='site/index.html';s=open('source.html').read()
s=s.replace('const LIVE=false','const LIVE=true').replace('src="cams/cabin.jpg" ','').replace('<title>','<meta name="robots" content="noindex"><title>',1)
i=s.index("$('msg').textContent='Live search isn’t");j=s.index(';return}',i);s=s[:i]+s[j+1:]
L,D={},{}
def sub(m):
    L[m[1]],D[m[1]]=m[2],m[3];return f'{m[1]}:{m[2]}'
s,n=re.subn(r'(--\w+):light-dark\((#\w+),(#\w+)\)',sub,s);print(n)
rule='@media(prefers-color-scheme:dark){:root{'+';'.join(f'{k}:{v}' for k,v in D.items())+'}}\n:root[data-theme=light]'
assert s.count(':root[data-theme=light]')==1;s=s.replace(':root[data-theme=light]',rule)
assert 'light-dark(' not in s
# old browsers without flex gap / aspect-ratio
s=s.replace('.upd p{','.upd>*{margin:3px 0}.upd p{',1).replace('aspect-ratio:352/286;','height:auto;aspect-ratio:352/286;',1)
i=s.rindex('<script>')+8;j=s.rindex('</script>');js=s[i:j]
poly='''if(!Element.prototype.replaceChildren)Element.prototype.replaceChildren=function(){while(this.firstChild)this.removeChild(this.firstChild);this.append.apply(this,arguments)};
if(!Array.prototype.flatMap)Array.prototype.flatMap=function(f){return[].concat.apply([],this.map(f))};
if(!window.ResizeObserver)window.ResizeObserver=function(f){this.observe=function(){addEventListener("resize",f)}};
'''
out=subprocess.run(['node_modules/.bin/esbuild','--target=safari12,chrome64','--charset=utf8'],input=js,capture_output=True,text=True);print(out.stderr[:800]);assert out.returncode==0
s=s[:i]+poly+out.stdout+s[j:]
print({k:len(re.findall(re.escape(k),s)) for k in ['??','?.','catch {','light-dark']})
open(p,'w').write(s)
