"""Presentation-only UI components. No simulation or statistics imports."""

STYLE = '''
<style>
@import url('');
:root { --ev-ink: #eaf1fc; --ev-muted: #9fb2cb; --ev-orange: #ff9b55; }
[data-testid="stSidebar"] { border-right: 1px solid rgba(130,154,190,.19); }
[data-testid="stMetric"] { border: 1px solid rgba(130,154,190,.22); border-radius: 15px; padding: 15px; }
.st-key-evacsim_launch button { background: #ff9b55 !important; color: #101a2d !important; border: 0 !important; font-weight: 750; border-radius: 10px; padding: .65rem 1.25rem; }
.ev-hero { box-sizing:border-box; position:relative; overflow:hidden; isolation:isolate; display:grid; grid-template-columns: 1.25fr 1fr; gap: 28px; align-items:center; padding: clamp(24px,4vw,48px); margin: 0 0 20px; min-height: 330px; border: 1px solid #33465f; border-radius: 22px; color:var(--ev-ink); background: radial-gradient(ellipse at 90% 10%,#263b57 0%,transparent 54%),linear-gradient(135deg,#101a2d,#14243b); }
.ev-kicker { display:flex; align-items:center; gap:9px; letter-spacing:.15em; text-transform:uppercase; font-size:11px; font-weight:700; color:#b7c9df; }
.ev-mark { display:inline-grid; place-items:center; width:34px;height:34px;border:1px solid #ff9b55;border-radius:10px;color:#ff9b55;font-size:20px; }
.ev-hero h1 { font-size:clamp(44px,7vw,82px); line-height:1; letter-spacing:-.065em; color:#f7f9ff; margin:24px 0 10px; padding:0; }
.ev-hero h1 span { color:var(--ev-orange); }
.ev-tag { font-size:clamp(18px,2.2vw,27px); color:#f2f5fb; font-weight:650; margin:0 0 14px; }
.ev-copy { max-width: 540px; color:var(--ev-muted); font-size:15px; line-height:1.65; }
.ev-pills { display:flex; gap:7px; flex-wrap:wrap; margin-top:20px; }
.ev-pills span { font-size:11px; color:#cbd8ea; padding:6px 10px; border:1px solid #435773; border-radius:100px; }
.ev-art { position:relative; min-height:250px; display:grid; place-items:center; border:1px solid #3b506c; border-radius:16px; background:linear-gradient(90deg,rgba(144,172,207,.08) 1px,transparent 1px),linear-gradient(rgba(144,172,207,.08) 1px,transparent 1px),#111e32; background-size:30px 30px; overflow:hidden; }
.ev-art svg { width:100%; max-width:340px; height:auto; display:block; }
.ev-pulse { transform-box:fill-box;transform-origin:center; animation:ev-pulse 3s ease-out infinite; }
.ev-pulse2 { animation-delay:1.3s; }
.ev-float { animation:ev-float 3s ease-in-out infinite alternate; }
.ev-float2 { animation-delay:-1.3s; }
.ev-scan { animation:ev-scan 5s ease-in-out infinite alternate; }
.ev-art-label { position:absolute; bottom:12px; left:14px; right:14px; color:#a9bbd1; font-size:10px; text-transform:uppercase; letter-spacing:.12em; }
.ev-status { position:absolute; right:13px; top:13px; border:1px solid #3c6071; background:#193143; border-radius:20px; padding:5px 9px; color:#8ce4cc; font-size:10px; letter-spacing:.08em; }
.ev-features { display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:18px 0 24px; }
.ev-feature { background:#17263b;color:#eaf1fc;border:1px solid #33465f;border-radius:14px;padding:18px; }
.ev-feature small { color:#ff9b55;font-weight:700;letter-spacing:.12em; }
.ev-feature h3 { color:#eaf1fc;font-size:17px;margin:9px 0 5px;padding:0; }
.ev-feature p { color:#a9bbd1;font-size:13px;line-height:1.5;margin:0; }
@keyframes ev-pulse {0%{opacity:.65;transform:scale(.8)}100%{opacity:0;transform:scale(1.75)}}
@keyframes ev-float {from{transform:translateY(-3px)}to{transform:translateY(5px)}}
@keyframes ev-scan {from{opacity:.3}to{opacity:.95}}
@media(max-width:760px){.ev-hero{grid-template-columns:1fr;gap:18px}.ev-art{min-height:210px}.ev-features{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.ev-hero *{animation:none!important;transition:none!important}}
</style>
'''.replace("@import url('');", "")

# Decorative, non-spatial agent illustration, not a real simulation or building map.
HERO = '''
<section class="ev-hero" aria-label="EvacSim introduction">
<div><div class="ev-kicker"><span class="ev-mark" aria-hidden="true">E</span> Agent-based modeling laboratory</div>
<h1>Evac<span>Sim</span></h1><p class="ev-tag">Individual decisions. Collective safety.</p>
<p class="ev-copy">Explore the science of evacuation through agent-based modeling, decision theory and reproducible statistical experiments.</p>
<div class="ev-pills"><span>Decision intelligence</span><span>3D visualization</span><span>Statistical analysis</span></div></div>
<div class="ev-art"><div class="ev-status">ABM · CONCEPT</div>
<svg viewBox="0 0 340 240" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Decorative network of individual agents">
<g fill="none" stroke="#44617e" stroke-width="1.3" stroke-dasharray="5 6"><path d="M78 93L169 57L261 102L226 170L111 171Z M78 93L226 170 M169 57L111 171 M261 102L111 171"/></g>
<g class="ev-scan" fill="none" stroke="#ff9b55" stroke-width="1.4"><circle cx="169" cy="113" r="44" stroke-dasharray="3 7"/><circle cx="169" cy="113" r="58" opacity=".45"/></g>
<g fill="none" stroke="#83e1cb" stroke-width="1.5"><circle class="ev-pulse" cx="78" cy="93" r="24"/><circle class="ev-pulse ev-pulse2" cx="261" cy="102" r="24"/></g>
<g fill="#21354d" stroke="#5c7795"><circle cx="78" cy="93" r="25"/><circle cx="169" cy="57" r="25"/><circle cx="261" cy="102" r="25"/><circle cx="226" cy="170" r="25"/><circle cx="111" cy="171" r="25"/></g>
<g fill="#8ce4cc" class="ev-float"><circle cx="78" cy="83" r="5"/><path d="M70 91Q78 86 86 91L88 102H82V113H74V102H68Z"/><circle cx="226" cy="160" r="5"/><path d="M218 168Q226 163 234 168L236 179H230V190H222V179H216Z"/></g>
<g fill="#9cbcff" class="ev-float ev-float2"><circle cx="169" cy="47" r="5"/><path d="M161 55Q169 50 177 55L179 66H173V77H165V66H159Z"/><circle cx="111" cy="161" r="5"/><path d="M103 169Q111 164 119 169L121 180H115V191H107V180H101Z"/></g>
<g fill="#ff9b55" class="ev-float"><circle cx="261" cy="92" r="5"/><path d="M253 100Q261 95 269 100L271 111H265V122H257V111H251Z"/></g>
<g transform="translate(154 99)" fill="none" stroke="#ff9b55" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="30" height="28" rx="5"/><path d="M7 14h15m-6-6 6 6-6 6"/></g></svg>
<div class="ev-art-label">Illustrative agent network · not simulation output</div></div></section>
'''
FEATURES = '''<section class="ev-features" aria-label="Application features">
<div class="ev-feature"><small>01 / MODEL</small><h3>Agent-based simulation</h3><p>Explore heterogeneous individuals and decision-making strategies.</p></div>
<div class="ev-feature"><small>02 / VISUALIZE</small><h3>Interactive 3D</h3><p>Discover the existing simulation and its animated agents.</p></div>
<div class="ev-feature"><small>03 / ANALYZE</small><h3>Statistical experiments</h3><p>Compare simulated outcomes and reproducible results.</p></div></section>'''

def apply_theme(st):
    """Call after st.set_page_config. No state or model changes."""
    st.markdown(STYLE, unsafe_allow_html=True)


def render_homepage(st, navigation_key='evacsim_navigation', simulation_page='3D simulation'):
    """Render on the Overview page, with a callback to the existing sidebar radio."""
    st.markdown(HERO, unsafe_allow_html=True)
    def navigate():
        st.session_state[navigation_key] = simulation_page
    st.button('Launch simulation  →', key='evacsim_launch', type='primary', on_click=navigate)
    st.markdown(FEATURES, unsafe_allow_html=True)
