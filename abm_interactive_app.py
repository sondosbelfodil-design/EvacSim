"""Interactive viewer for the existing Chapter 4 schematic teaching ABM."""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import numpy as np
import trimesh
import plotly.graph_objects as go
from plotly.subplots import make_subplots

COLORS = {'nearest':'#2563eb','follow':'#9333ea','avoid':'#16a34a','adaptive':'#ea580c'}
STRATEGIES = [*COLORS, 'mixed']
PROFILES = ['normal','reduced','very_slow']

def load_building(path):
    scene = trimesh.load(str(path), force='scene')
    meshes = [m for m in scene.dump() if isinstance(m, trimesh.Trimesh)]
    if not meshes:
        raise ValueError('No mesh geometry found in the GLB file.')
    return trimesh.util.concatenate(meshes)

def rz(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def rx(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])

@lru_cache(maxsize=100)
def body(strategy, pose):
    parts, colors = [], []
    shirt=COLORS.get(strategy,'#888888')
    swing=0 if pose<0 else np.deg2rad(26)*np.sin(2*np.pi*pose/16)
    def add(mesh,center,color,pivot=None,angle=0):
        mesh.apply_translation(center)
        if pivot is not None:
            p=np.asarray(pivot)
            mesh.vertices=(mesh.vertices-p)@rx(angle).T+p
        parts.append(mesh)
        colors.extend([color]*len(mesh.faces))
    def box(size,center,color,pivot=None,angle=0):
        add(trimesh.creation.box(extents=size),center,color,pivot,angle)
    add(trimesh.creation.icosphere(subdivisions=0,radius=.15),[0,0,1.53],'#e5b895')
    box([.36,.23,.57],[0,0,1.05],shirt)
    for side in (-1,1):
        shoulder=[side*.25,0,1.31]
        hip=[side*.10,0,.78]
        box([.12,.15,.48],[side*.25,0,1.05],shirt,shoulder,side*swing)
        add(trimesh.creation.icosphere(subdivisions=0,radius=.06),[side*.25,0,.77],'#e5b895',shoulder,side*swing)
        box([.15,.18,.68],[side*.10,0,.40],'#243447',hip,-side*swing)
        box([.17,.29,.12],[side*.10,.05,.06],'#171717',hip,-side*swing)
    m=trimesh.util.concatenate(parts)
    return np.asarray(m.vertices),np.asarray(m.faces),colors

def mesh_trace(v,f,**kwargs):
    return go.Mesh3d(x=v[:,0].astype('float32'),y=v[:,1].astype('float32'),z=v[:,2].astype('float32'),
                     i=f[:,0].astype('int32'),j=f[:,1].astype('int32'),k=f[:,2].astype('int32'),**kwargs)

def build_dashboard(simulate, building, strategy='mixed', seed=0, profile='all', opacity=.12, scale=1., frame_step=2):
    result,people,frames=simulate(strategy,int(seed),record=True)
    selected={a['id']:a for a in people if profile=='all' or a['mobility']==profile}
    if not selected or not frames: raise ValueError('No matching agents or simulation frames.')
    total=len(selected)
    times=[f['t'] for f in frames]
    counts=[]
    previous={}; headings={}; distance=defaultdict(float)
    chosen=[]
    for index,frame in enumerate(frames):
        state={p[0]:p[4] for p in frame['people'] if p[0] in selected}
        counts.append([sum(v==s for v in state.values()) for s in ('waiting','moving','evacuated')])
        render=index%frame_step==0 or index==len(frames)-1
        vs,fs,cs=[],[],[]; offset=0
        groups=defaultdict(list)
        for p in frame['people']:
            aid=p[0]
            if aid not in selected: continue
            pos=np.array(p[1:4],dtype=float)
            delta=pos-previous.get(aid,pos)
            previous[aid]=pos.copy()
            d=float(np.linalg.norm(delta[:2]))
            if d>1e-4:
                headings[aid]=np.arctan2(delta[1],delta[0])-np.pi/2
                distance[aid]+=d
            if render and p[4]!='evacuated':
                pose=int(16*distance[aid]/1.2)%16 if d>1e-4 else -1
                groups[tuple(pos)].append((aid,pose))
        if not render: continue
        for position,members in groups.items():
            for j,(aid,pose) in enumerate(members):
                pos=np.array(position)
                if len(members)>1:
                    ang=2*np.pi*j/len(members)
                    pos[:2]+=.35*np.array([np.cos(ang),np.sin(ang)])
                v,f,c=body(selected[aid]['behavior'],pose)
                vs.append((v*scale)@rz(headings.get(aid,0)).T+pos)
                fs.append(f+offset); cs.extend(c); offset+=len(v)
        if vs:
            human=mesh_trace(np.vstack(vs),np.vstack(fs),facecolor=cs,flatshading=True,opacity=1,
                             name='People',hoverinfo='skip',showlegend=False,
                             lighting=dict(ambient=.8,diffuse=.8,specular=.1))
        else:
            human=go.Mesh3d(x=[],y=[],z=[],i=[],j=[],k=[],facecolor=[],opacity=0,name='People',showlegend=False)
        chosen.append((index,human))
    counts=np.asarray(counts)
    fig=make_subplots(rows=2,cols=2,specs=[[{'type':'scene','rowspan':2},{'type':'xy'}],[None,{'type':'xy'}]],
                      column_widths=[.64,.36],subplot_titles=['3D building','Evacuation progress','Current group state'],vertical_spacing=.14)
    fig.add_trace(mesh_trace(np.asarray(building.vertices),np.asarray(building.faces),color='#aab4c0',opacity=opacity,
                             hoverinfo='skip',showlegend=False),row=1,col=1)
    fig.add_trace(chosen[0][1],row=1,col=1)
    for label,color in COLORS.items():
        fig.add_trace(go.Scatter3d(x=[None],y=[None],z=[None],mode='markers',marker=dict(size=7,color=color),name=label.title()),row=1,col=1)
    fig.add_trace(go.Scatter(x=times,y=counts[:,2],name='Evacuated',line=dict(color='#16a34a',width=3)),row=1,col=2)
    fig.add_trace(go.Scatter(x=times,y=total-counts[:,2],name='Remaining',line=dict(color='#64748b',width=3)),row=1,col=2)
    cursor=len(fig.data)
    fig.add_trace(go.Scatter(x=[times[0]]*2,y=[0,total],mode='lines',line=dict(color='#64748b',dash='dash'),showlegend=False),row=1,col=2)
    bar=len(fig.data)
    fig.add_trace(go.Bar(x=['Waiting','Moving','Evacuated'],y=counts[0],text=counts[0],textposition='outside',
                         marker_color=['#eab308','#2563eb','#16a34a'],showlegend=False),row=2,col=2)
    fig.frames=[go.Frame(name=str(times[i]),traces=[1,cursor,bar],data=[mesh,go.Scatter(x=[times[i]]*2),go.Bar(y=counts[i],text=counts[i])]) for i,mesh in chosen]
    fig.update_scenes(aspectmode='data',camera=dict(eye=dict(x=1.5,y=-1.5,z=1.6)),
                      xaxis=dict(visible=False),yaxis=dict(visible=False),zaxis=dict(visible=False),uirevision='building')
    fig.update_yaxes(range=[0,total+max(2,total*.1)],row=1,col=2)
    fig.update_yaxes(range=[0,total+max(2,total*.15)],row=2,col=2)
    fig.update_xaxes(title_text='Simulation time (s)',row=1,col=2)
    fig.update_layout(template='plotly_white',height=790,title=f'{strategy.title()} | seed {seed} | group: {profile} ({total} people)',
                      legend=dict(orientation='h',y=-.17),margin=dict(l=15,r=20,t=90,b=125),
                      updatemenus=[dict(type='buttons',direction='left',x=0,y=-.05,buttons=[
                          dict(label='Play',method='animate',args=[None,dict(fromcurrent=True,frame=dict(duration=180,redraw=True),transition=dict(duration=0))]),
                          dict(label='Pause',method='animate',args=[[None],dict(mode='immediate',frame=dict(duration=0,redraw=True),transition=dict(duration=0))])])],
                      sliders=[dict(x=.18,len=.82,y=-.05,currentvalue=dict(prefix='Time (s): '),steps=[
                          dict(label=f.name,method='animate',args=[[f.name],dict(mode='immediate',frame=dict(duration=0,redraw=True),transition=dict(duration=0))]) for f in fig.frames])])
    completed=[a for a in selected.values() if a['finish'] is not None]
    mean=float(np.mean([a['finish'] for a in completed])) if completed else None
    summary=dict(group=profile,population=total,evacuated=len(completed),remaining=total-len(completed),
                 completion_rate=100*len(completed)/total,mean_time=mean,full_run_duration=result['total_time'],full_run_complete=result['complete'])
    return fig,summary

def launch(simulate, building_path='building.glb'):
    import ipywidgets as w
    from IPython.display import display, clear_output, FileLink, Markdown
    building=load_building(building_path)
    strategy=w.Dropdown(options=STRATEGIES,value='mixed',description='Strategy:')
    seed=w.BoundedIntText(value=0,min=0,max=99999,description='Seed:')
    profile=w.Dropdown(options=[('All people','all'),('Normal','normal'),('Reduced','reduced'),('Very slow','very_slow')],value='all',description='Mobility:')
    opacity=w.FloatSlider(value=.12,min=.03,max=.65,step=.01,description='Opacity:',continuous_update=False)
    scale=w.FloatSlider(value=1,min=.5,max=1.5,step=.1,description='Human size:',continuous_update=False)
    quality=w.Dropdown(options=[('Every frame',1),('Balanced',2),('Lightweight',4)],value=2,description='Quality:')
    run=w.Button(description='Run simulation',button_style='primary',icon='play')
    save=w.Button(description='Download HTML',icon='download',disabled=True)
    out=w.Output(); status=w.Output(); current={}
    def on_run(_):
        run.disabled=True; save.disabled=True
        with out:
            clear_output(wait=True)
            try:
                fig,summary=build_dashboard(simulate,building,strategy.value,seed.value,profile.value,opacity.value,scale.value,quality.value)
                current['fig']=fig
                current['filename']=f'ABM_{strategy.value}_seed{seed.value}_{profile.value}.html'
                m=summary['mean_time']; mean='N/A' if m is None else f'{m:.1f} s'
                display(Markdown(f"**Selected group:** {summary['population']} | **Evacuated:** {summary['evacuated']} | **Remaining:** {summary['remaining']} | **Completion:** {summary['completion_rate']:.1f}% | **Mean evacuation time:** {mean}"))
                fig.show()
                save.disabled=False
            except Exception as e:
                print(f'{type(e).__name__}: {e}')
            finally:
                run.disabled=False
    def on_save(_):
        if 'fig' not in current: return
        with status:
            clear_output(wait=True)
            filename=current['filename']
            current['fig'].write_html(filename,include_plotlyjs=True,auto_play=False)
            try:
                from google.colab import files
                files.download(filename)
            except ImportError:
                display(FileLink(filename))
    run.on_click(on_run); save.on_click(on_save)
    display(w.VBox([w.HTML('<h2>Interactive ABM — Chapter 4</h2><p>Fictional schematic teaching model. Mobility selects the displayed group; the whole population is still simulated.</p>'),
                    w.HBox([strategy,seed]),w.HBox([profile,quality]),w.HBox([opacity,scale]),w.HBox([run,save]),status,out]))
