"""Cross-platform bootstrap for the existing GRBRK installer payload."""
import argparse, os, pathlib, re, subprocess, sys, json
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--skip-mcp',action='store_true')
    args=parser.parse_args()
    root=pathlib.Path(os.environ.get('BRAIN_HOME',str(pathlib.Path.home()/'Brain'))).expanduser().resolve()
    if args.dry_run:
        print(f'Would install into {root}'); return
    source=pathlib.Path(__file__).with_name('install-hybrid-brain.sh').read_text()
    # Reuse the existing Python payload without invoking Bash.
    blocks=re.findall(r"<<'PY'\s*\n(.*?)\nPY(?:\n|$)",source,re.S)
    if len(blocks)!=4:
        raise RuntimeError('Installer payload changed; review bootstrap compatibility.')
    os.environ['BRAIN_HOME']=str(root)
    root.mkdir(parents=True,exist_ok=True)
    exec(compile(blocks[0],'<vault setup>','exec'),{})
    for name,body in zip(('brain.py','mcp_brain.py'),blocks[1:3]):
        p=root/name
        if not p.exists(): p.write_text(body+'\n',encoding='utf-8')
    subprocess.run([sys.executable,'-m','venv',str(root/'.venv')],check=True)
    python=root/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if not args.skip_mcp:
        subprocess.run([str(python),'-m','pip','install','mcp>=1,<2'],check=True)
    for scope in ('Personal','Enterprise'):
        p=root/scope/'.cursor/mcp.json'
        if not p.exists():
            p.write_text(json.dumps({'mcpServers':{'brain':{'command':str(python),'args':[str(root/'mcp_brain.py'),scope]}}},indent=2)+'\n',encoding='utf-8')
    subprocess.run([str(python),str(root/'brain.py'),'search','Personal','Brain'],check=True)
    print(f'Installed at {root}')
if __name__=='__main__': main()
