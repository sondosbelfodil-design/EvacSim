"""EvacSim: Streamlit interface for the existing fictional Chapter 4 ABM."""
from pathlib import Path
from io import BytesIO
import hashlib
import pandas as pd
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import trimesh
import chapter4_clean_engine as engine
from abm_interactive_app import build_dashboard, COLORS

st.set_page_config(page_title='EvacSim | ABM laboratory', page_icon='🏢', layout='wide')
ROOT = Path(__file__).resolve().parent
STRATEGIES = engine.STRATEGIES
PALETTE = {**COLORS, 'mixed':'#64748b'}

@st.cache_resource(max_entries=3)
def geometry(raw):
    scene = trimesh.load(BytesIO(raw), file_type='glb', force='scene')
    meshes = [m for m in scene.dump() if isinstance(m, trimesh.Trimesh)]
    if not meshes:
        raise ValueError('The GLB contains no mesh geometry.')
    return trimesh.util.concatenate(meshes)

@st.cache_data(max_entries=20)
def run_experiments(n, first_seed):
    return pd.DataFrame([engine.simulate(s, seed)[0] for seed in range(first_seed, first_seed+n) for s in STRATEGIES])

st.sidebar.title('EvacSim')
st.sidebar.caption('ABM · Decision theory · Statistics')
page = st.sidebar.radio('Navigate', ['Overview', '3D simulation', 'Statistical analysis', 'Methodology'])
st.sidebar.divider()
st.sidebar.caption('Fictional educational model. Not a certified evacuation or fire-safety analysis.')

if page == 'Overview':
    st.title('EvacSim | Agent-based simulation laboratory')
    st.write('Explore how individual decisions and heterogeneous mobility affect collective evacuation outcomes in a fictional public building.')
    a,b,c=st.columns(3)
    a.metric('Population', engine.N); b.metric('Decision strategies',len(STRATEGIES)); c.metric('Mobility profiles',len(engine.MOBILITY))
    st.subheader('Research objective')
    st.write('Compare individual decision rules and their consequences using reproducible simulation experiments, 3D animation and statistical analysis.')
    st.info('Choose 3D simulation in the sidebar, add your Blender GLB file, and run a scenario. Choose Statistical analysis to run repeated experiments without needing the 3D file.')
    st.subheader('Project architecture')
    st.code('Blender GLB → 3D viewer\nPython ABM → recorded agent positions → walking animation\nRepeated Python runs → statistical comparisons', language=None)

elif page == '3D simulation':
    st.title('3D simulation')
    st.caption('Run the original model with a reproducible seed. Mobility selection filters the display only.')
    local = ROOT/'building.glb'
    upload=st.file_uploader('Blender building (.glb)', type=['glb'], key='building_upload')
    if upload is not None:
        st.session_state['geometry_bytes']=upload.getvalue()
    raw=st.session_state.get('geometry_bytes')
    if raw is None and local.exists(): raw=local.read_bytes()
    if raw is None:
        st.warning('Upload your exported building.glb (or building (1).glb), or copy it into this folder as building.glb. Statistical analysis is available without it.')
    with st.form('simulation_controls'):
        a,b,c=st.columns(3)
        strategy=a.selectbox('Decision strategy',STRATEGIES,index=4,format_func=str.title)
        seed=int(b.number_input('Random seed',0,99999,0,1))
        profile=c.selectbox('Display mobility group',['all',*engine.MOBILITY],format_func=lambda x:x.replace('_',' ').title())
        a,b,c=st.columns(3)
        opacity=a.slider('Building opacity',.03,.65,.12,.01)
        scale=b.slider('Human size',.5,1.5,1.,.1)
        frame_step=c.selectbox('Animation quality',[1,2,4],index=1,format_func={1:'High',2:'Balanced',4:'Lightweight'}.get)
        run=st.form_submit_button('Run simulation',type='primary',disabled=raw is None)
    signature=hashlib.sha256(raw).hexdigest() if raw else None
    if run:
        try:
            with st.spinner('Generating simulation and 3D animation…'):
                fig,summary=build_dashboard(engine.simulate, geometry(raw), strategy,seed,profile,opacity,scale,frame_step)
                html=fig.to_html(full_html=True,include_plotlyjs=True,auto_play=False,config={'responsive':True})
                st.session_state['last_run']=(signature,summary,html,strategy,seed,profile)
        except Exception as e:
            st.error(f'{type(e).__name__}: {e}')
    saved=st.session_state.get('last_run')
    if saved and saved[0]==signature:
        _,s,html,used_strategy,used_seed,used_profile=saved
        st.caption(f'Displayed run: {used_strategy.title()} · seed {used_seed} · group {used_profile}. Metrics below refer to the selected group, except total run duration.')
        a,b,c,d,e=st.columns(5)
        a.metric('Group population',s['population']); b.metric('Evacuated',s['evacuated']); c.metric('Completion',f"{s['completion_rate']:.1f}%")
        d.metric('Mean time', 'N/A' if s['mean_time'] is None else f"{s['mean_time']:.1f} s"); e.metric('Full run duration',f"{s['full_run_duration']} s")
        components.html(html,height=835,scrolling=True)
        st.download_button('Download animated HTML',html,file_name=f'EvacSim_{used_strategy}_{used_seed}.html',mime='text/html')
        st.caption('Building transparency, human size and separation are visualization choices. Check alignment of the GLB and model coordinates before interpreting the animation.')

elif page == 'Statistical analysis':
    st.title('Statistical analysis')
    st.write('Compare all five strategies with the same set of random seeds. Each run simulates the full fictional population.')
    with st.form('experiment_controls'):
        a,b=st.columns(2)
        n=int(a.number_input('Runs per strategy',min_value=5,max_value=100,value=30,step=5))
        first=int(b.number_input('First seed',min_value=0,max_value=99999,value=0,step=1))
        start=st.form_submit_button('Run statistical experiments',type='primary')
    if start:
        with st.spinner('Running repeated experiments…'):
            st.session_state['experiments']=(n,first,run_experiments(n,first))
    if 'experiments' in st.session_state:
        n,first,df=st.session_state['experiments']
        df=df.copy(); df['completion_rate']=100*df['evacuated']/(df['evacuated']+df['remaining'])
        st.caption(f'{len(df)} runs · {n} per strategy · seeds {first}–{first+n-1}')
        summary=df.groupby('strategy').agg(runs=('seed','size'),mean_time=('mean_time','mean'),sd_time=('mean_time','std'),mean_duration=('total_time','mean'),completion_pct=('completion_rate','mean'),complete_runs_pct=('complete','mean')).reindex(STRATEGIES)
        summary['complete_runs_pct']*=100
        st.dataframe(summary.round(2),use_container_width=True)
        a,b=st.columns(2)
        a.plotly_chart(px.box(df,x='strategy',y='mean_time',color='strategy',color_discrete_map=PALETTE,category_orders={'strategy':STRATEGIES},title='Mean evacuation time per run (s)',points='outliers'),use_container_width=True)
        b.plotly_chart(px.box(df,x='strategy',y='total_time',color='strategy',color_discrete_map=PALETTE,category_orders={'strategy':STRATEGIES},title='Simulation duration (s)',points='outliers'),use_container_width=True)
        st.plotly_chart(px.bar(summary.reset_index(),x='strategy',y='completion_pct',color='strategy',color_discrete_map=PALETTE,title='Average completion rate (%)',range_y=[0,105]),use_container_width=True)
        st.download_button('Download all experimental results (CSV)',df.to_csv(index=False),'EvacSim_experiments.csv','text/csv')
        st.caption('Descriptive comparisons of simulated outcomes, not empirical estimates. Mean evacuation time includes only individuals who finished. Total duration can include runs stopped at the time limit.')
    else:
        st.info('Click Run statistical experiments to generate the comparisons.')

else:
    st.title('Methodology & limitations')
    st.markdown('''**Agent-based modeling.** The existing Chapter 4 engine represents heterogeneous individuals who select destinations and move in a fictional two-level schematic environment.

**Decision theory.** Nearest, Follow, Avoid, Adaptive and Mixed encode distinct simplified preferences and decision rules. In Chapter 4, Avoid uses a synthetic individual caution preference, not a physical fire model.

**Experimental design.** The population contains 50 agents. A random seed fixes the pseudo-random inputs, allowing reproducible comparisons across strategies. Mobility groups use fixed illustrative proportions rather than empirical prevalence.

**Evaluation.** Completion, individual mean evacuation time and simulation duration are calculated directly from the original model. No mortality or physical fire dynamics are estimated in this chapter.

**Limitations.** Geometry is schematic; the imported building is a visual layer, not a calibrated navigation model. Walking poses, marker separation and human scale are illustrative. The application is not suitable for real-world safety certification or emergency planning without independent validation.''')
