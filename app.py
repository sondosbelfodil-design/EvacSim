                configured = partial(engine.simulate, population_size=population_size, scenario=scenario, **({} if time_limit is None else {'horizon': time_limit}))
                fig,summary=build_dashboard(configured, geometry(raw), strategy,seed,profile,opacity,scale,frame_step)
                if fire:
                    # Symbolic overlay, not tied to any building coordinates.
                    label = '🔥 FIRE DRILL · ' + severity.upper()
                    if smoke: label += ' · ☁ Smoke illustration enabled'
                    fig.add_annotation(xref='paper',yref='paper',x=0.01,y=1.04,text=label,
                        showarrow=False,xanchor='left',font=dict(color='#b45309',size=13),
                        bgcolor='#fff7ed',bordercolor='#f59e0b',borderpad=5)
                    fig.update_scenes(bgcolor='#f1f5f9' if smoke else '#fff7ed')
                summary.update(scenario=scenario, full_population=population_size, smoke=bool(fire and smoke), deadline=time_limit)
                html=fig.to_html(full_html=True,include_plotlyjs=True,auto_play=False,config={'responsive':True})
                st.session_state['last_run_v2']=(signature,summary,html,strategy,seed,profile)
        except Exception as e:
            st.error(f'{type(e).__name__}: {e}')
    saved=st.session_state.get('last_run_v2')
    if saved and saved[0]==signature:
        _,s,html,used_strategy,used_seed,used_profile=saved
        st.caption(f'Displayed run: {used_strategy.title()} · seed {used_seed} · group {used_profile}. Metrics below refer to the selected group, except total run duration.')
        st.caption(f"Full population: {s['full_population']} · Scenario: {SCENARIO_LABELS[s['scenario']]}")
        if s['scenario'] != 'normal':
            st.warning('🔥 Schematic fire-drill mode. ' + ('☁ Symbolic smoke display is on. ' if s['smoke'] else '') + 'No fire spread or smoke transport is calculated.')
        a,b,c,d,e=st.columns(5)
        a.metric('Group population',s['population']); b.metric('Evacuated',s['evacuated']); c.metric('Completion',f"{s['completion_rate']:.1f}%")
        d.metric('Mean time', 'N/A' if s['mean_time'] is None else f"{s['mean_time']:.1f} s"); e.metric('Full run duration',f"{s['full_run_duration']} s")
        if s.get('deadline') is not None:
            st.subheader(f"Evacuation outcome at {s['deadline']} seconds")
            on_time = s['evacuated']
            remaining = s['population'] - on_time
            a,b,c = st.columns(3)
            a.metric('Evacuated on time', on_time)
            b.metric('Not evacuated on time', remaining)
            c.metric('Completion by deadline', f"{s['completion_rate']:.1f}%")
            outcome = pd.DataFrame({'Status':['Evacuated on time','Not evacuated on time'], 'Individuals':[on_time,remaining]})
            st.plotly_chart(px.pie(outcome, names='Status', values='Individuals', hole=.55, color='Status', color_discrete_map={'Evacuated on time':'#22C55E','Not evacuated on time':'#F59E0B'}), use_container_width=True)
            st.caption('Selected mobility group only. Not evacuated on time does not mean deceased.')
        components.html(html,height=835,scrolling=True)
        st.download_button('Download animated HTML',html,file_name=f'EvacSim_{used_strategy}_{used_seed}.html',mime='text/html')
        st.caption('Building transparency, human size and separation are visualization choices. Check alignment of the GLB and model coordinates before interpreting the animation.')

elif page == 'Statistical analysis':
    st.title('Statistical analysis')
    st.write('Compare all five strategies with the same set of random seeds. Each run simulates the full fictional population.')
    stats_enable_time = st.checkbox('Enable evacuation time limit', value=False, key='stats_time_enabled')
    stats_time_limit = st.slider('Evacuation deadline (seconds)', 5, 300, 50, 5, key='stats_time_limit') if stats_enable_time else None
    with st.form('experiment_controls'):
        a,b=st.columns(2)
        n=int(a.number_input('Runs per strategy',min_value=5,max_value=100,value=30,step=5))
        first=int(b.number_input('First seed',min_value=0,max_value=99999,value=0,step=1))
        a,b=st.columns(2)
        experiment_population=int(a.number_input('Population size',10,100,50,5,key='stats_population'))
        experiment_scenario=b.selectbox('Compare normal conditions with',['normal','low','moderate','high'],format_func=lambda x:'Normal only' if x=='normal' else SCENARIO_LABELS[x])
        start=st.form_submit_button('Run statistical experiments',type='primary')
    if start:
        with st.spinner('Running repeated experiments…'):
            st.session_state['experiments_v2']=(n,first,run_experiments(n,first,experiment_population,experiment_scenario,deadline=stats_time_limit))
    if 'experiments_v2' in st.session_state:
        n,first,df=st.session_state['experiments_v2']
        df=df.copy(); df['completion_rate']=100*df['evacuated']/(df['evacuated']+df['remaining'])
        st.caption(f"{len(df)} runs · {n} per strategy and condition · seeds {first}–{first+n-1} · population {df['population_size'].iloc[0]}")
        summary=df.groupby(['scenario','strategy']).agg(runs=('seed','size'),mean_time=('mean_time','mean'),sd_time=('mean_time','std'),mean_duration=('total_time','mean'),completion_pct=('completion_rate','mean'),complete_runs_pct=('complete','mean'))
        summary['complete_runs_pct']*=100
        st.dataframe(summary.round(2),use_container_width=True)
        a,b=st.columns(2)
        a.plotly_chart(px.box(df,x='strategy',y='mean_time',color='scenario',category_orders={'strategy':STRATEGIES,'scenario':list(engine.SCENARIO_PACE)},title='Mean evacuation time per run (s)',points='outliers'),use_container_width=True)
        b.plotly_chart(px.box(df,x='strategy',y='total_time',color='scenario',category_orders={'strategy':STRATEGIES,'scenario':list(engine.SCENARIO_PACE)},title='Simulation duration (s)',points='outliers'),use_container_width=True)
        st.plotly_chart(px.bar(summary.reset_index(),x='strategy',y='completion_pct',color='scenario',barmode='group',category_orders={'strategy':STRATEGIES},title='Average completion rate (%)',range_y=[0,105]),use_container_width=True)
        if 'deadline' in df.columns and df['deadline'].notna().any():
            deadline = int(df['deadline'].dropna().iloc[0])
            st.subheader(f'Evacuation outcomes by the {deadline}-second deadline')
            deadline_summary = df.groupby(['scenario','strategy']).agg(evacuated=('evacuated','mean'),remaining=('remaining','mean'),completion=('completion_rate','mean')).reset_index()
            st.dataframe(deadline_summary.round(2),use_container_width=True)
            st.plotly_chart(px.bar(deadline_summary,x='strategy',y=['evacuated','remaining'],facet_col='scenario',barmode='stack',category_orders={'strategy':STRATEGIES},color_discrete_map={'evacuated':'#22C55E','remaining':'#F59E0B'},title='Average number completing evacuation by deadline',labels={'value':'Average individuals','variable':'Outcome'}),use_container_width=True)
            st.plotly_chart(px.box(df,x='strategy',y='completion_rate',color='scenario',category_orders={'strategy':STRATEGIES},title='Completion rate within the deadline (%)'),use_container_width=True)
            st.caption('Remaining individuals are not classified as deceased. These are schematic simulation outcomes, not mortality estimates.')
        st.download_button('Download all experimental results (CSV)',df.to_csv(index=False),'EvacSim_experiments.csv','text/csv')
        st.caption('Descriptive comparisons of simulated outcomes, not empirical estimates. Mean evacuation time includes only individuals who finished. Total duration can include runs stopped at the time limit.')
    else:
        st.info('Click Run statistical experiments to generate the comparisons.')

else:
    st.title('Methodology & limitations')
    st.markdown('''**Agent-based modeling.** The existing Chapter 4 engine represents heterogeneous individuals who select destinations and move in a fictional two-level schematic environment.

**Decision theory.** Nearest, Follow, Avoid, Adaptive and Mixed encode distinct simplified preferences and decision rules. In Chapter 4, Avoid uses a synthetic individual caution preference, not a physical fire model.

**Experimental design.** The default population contains 50 agents, adjustable from 10 to 100. Mobility proportions are rounded to whole individuals. A random seed fixes the pseudo-random inputs, allowing reproducible comparisons across strategies. Mobility groups use fixed illustrative proportions rather than empirical prevalence.

**Evaluation.** Completion, individual mean evacuation time and simulation duration are calculated directly from the original model. The optional deadline measures completion by a user-selected time, with the original mode preserved when disabled. No mortality or physical fire dynamics are estimated. Fire-drill severity is a uniform illustrative walking-pace multiplier (normal 1.0, low 0.90, moderate 0.75, high 0.60). The smoke control changes the visual presentation only. Avoid still uses synthetic caution preferences. No pedestrian collision model or calibrated capacity is included.

**Limitations.** Geometry is schematic; the imported building is a visual layer, not a calibrated navigation model. Walking poses, marker separation and human scale are illustrative. The application is not suitable for real-world safety certification or emergency planning without independent validation.''')
