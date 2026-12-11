"""Patch the current app's UI only. Run from any directory: python apply_design.py /path/to/app.py"""
import ast
import pathlib
import shutil
import sys


def is_call(node, name):
    return isinstance(node, ast.Call) and ast.unparse(node.func) == name


def upgrade(source):
    if 'from evacsim_theme import apply_theme, render_homepage' in source:
        raise ValueError('Presentation module already imported; no changes made.')
    tree = ast.parse(source)
    config = next((n for n in tree.body if isinstance(n, ast.Expr) and is_call(n.value, 'st.set_page_config')), None)
    radio = next((n for n in tree.body if isinstance(n, ast.Assign) and is_call(n.value, 'st.sidebar.radio') and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)), None)
    if config is None or radio is None:
        raise ValueError('Could not identify page configuration or sidebar radio. Use the manual README instructions.')
    pagevar = radio.targets[0].id
    branch = next((n for n in ast.walk(tree) if isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and isinstance(n.test.left, ast.Name) and n.test.left.id == pagevar and len(n.test.ops)==1 and isinstance(n.test.ops[0], ast.Eq) and len(n.test.comparators)==1 and isinstance(n.test.comparators[0], ast.Constant) and str(n.test.comparators[0].value).lower()=='overview'), None)
    if branch is None:
        raise ValueError('Could not identify the Overview branch. Use the manual README instructions.')
    options = radio.value.args[1] if len(radio.value.args) > 1 else next((k.value for k in radio.value.keywords if k.arg=='options'),None)
    if not isinstance(options, (ast.List, ast.Tuple)):
        raise ValueError('Navigation choices are not literal; use the manual README instructions.')
    sim_page = next((e.value for e in options.elts if isinstance(e, ast.Constant) and isinstance(e.value,str) and e.value.lower()=='3d simulation'),None)
    if sim_page is None:
        raise ValueError('Could not identify 3D simulation navigation option.')
    nav_keyword = next((k for k in radio.value.keywords if k.arg=='key'),None)
    nav_key = 'evacsim_navigation'
    if nav_keyword:
        if not isinstance(nav_keyword.value, ast.Constant) or not isinstance(nav_keyword.value.value,str):
            raise ValueError('Navigation key is dynamic; use manual instructions.')
        nav_key = nav_keyword.value.value
    lines = source.splitlines(keepends=True)
    # AST columns are UTF-8 byte offsets. Convert to Python character offsets.
    def offset(line, byte_col):
        return sum(map(len,lines[:line-1])) + len(lines[line-1].encode('utf-8')[:byte_col].decode('utf-8'))
    edits=[]
    after_config=sum(map(len,lines[:config.end_lineno]))
    edits.append((after_config,after_config,'\nfrom evacsim_theme import apply_theme, render_homepage\napply_theme(st)\n'))
    if nav_keyword is None:
        call_end=offset(radio.value.end_lineno,radio.value.end_col_offset)-1
        before=source[:call_end].rstrip()
        prefix=' ' if before.endswith(',') else ', '
        edits.append((call_end,call_end,prefix+f'key={nav_key!r}'))
    first=branch.body[0]
    pos=offset(first.lineno,first.col_offset)
    indent=' ' * first.col_offset
    hero=f'render_homepage(st, {nav_key!r}, {sim_page!r})'
    if isinstance(first,ast.Expr) and is_call(first.value,'st.title'):
        end=offset(first.end_lineno,first.end_col_offset)
        edits.append((pos,end,hero))
    else:
        edits.append((pos,pos,hero+'\n'+indent))
    for start,end,repl in sorted(edits,reverse=True):
        source=source[:start]+repl+source[end:]
    compile(source,'app.py','exec')
    return source


def main():
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python apply_design.py path/to/app.py')
    target=pathlib.Path(sys.argv[1]).expanduser().resolve()
    new=upgrade(target.read_text(encoding='utf-8'))
    src=pathlib.Path(__file__).resolve().parent
    backup=target.with_name(target.name+'.before_design.bak')
    if backup.exists():
        raise SystemExit(f'Backup already exists: {backup}. No files changed.')
    shutil.copy2(target,backup)
    if (src/'evacsim_theme.py').resolve() != (target.parent/'evacsim_theme.py').resolve():
        shutil.copy2(src/'evacsim_theme.py',target.parent/'evacsim_theme.py')
    config=target.parent/'.streamlit'/'config.toml'
    if not config.exists():
        config.parent.mkdir(exist_ok=True)
        if (src/'.streamlit'/'config.toml').resolve()!=config.resolve():
            shutil.copy2(src/'.streamlit'/'config.toml',config)
    else:
        print('Existing Streamlit theme configuration preserved. Merge the supplied theme manually if desired.')
    target.write_text(new,encoding='utf-8')
    print(f'Updated: {target}\nBackup: {backup}\nUpload app.py, evacsim_theme.py and optionally .streamlit/config.toml. Do not upload the backup.')

if __name__=='__main__':
    main()
