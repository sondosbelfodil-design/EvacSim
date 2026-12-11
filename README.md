# EvacSim — Presentation Edition (design-only update)

A navy/white/orange landing page, EvacSim wordmark, animated decorative agent network, three feature cards, a real Launch simulation navigation button, and optional native Streamlit dark theme. No changes to the ABM, fire scenario, population, statistics, or 3D animation engine. No extra Python packages.

## GitHub only — recommended

1. Extract this ZIP. In your existing EvacSim repository upload `evacsim_theme.py` (Add file → Upload files → Commit changes).
2. Open the Python file that Streamlit actually runs. It should normally be named `app.py` (no space before `.py`). If it is `app .py`, do not upload a competing entry point; use the same entry point or correct its filename and Streamlit setting together. Make sure this is your latest fire/population version.
3. Click the pencil to edit that existing file. Immediately after `st.set_page_config(...)`, insert:

```python
from evacsim_theme import apply_theme, render_homepage
apply_theme(st)
```

4. Locate the sidebar navigation radio. Add `key="evacsim_navigation"` to its existing arguments (do not add a second key if one is already present; use that existing key in step 5 instead). Example using the public repository's navigation:

```python
page = st.sidebar.radio('Navigate', ['Overview', '3D simulation', 'Statistical analysis', 'Methodology'], key='evacsim_navigation')
```

5. In `if page == 'Overview':`, replace the old `st.title(...)` line (only that line) with:

```python
    render_homepage(st, 'evacsim_navigation', '3D simulation')
```

Keep all other Overview content and metrics. If the navigation label differs, use the exact label of the existing simulation page. If your sidebar radio already has a key, use that key as the second argument.
6. Commit. For a consistent dark theme throughout the app, create a new GitHub file named `.streamlit/config.toml` and copy the supplied file contents into it. If one already exists, edit only its theme settings and preserve any other configuration.
7. Return to the existing Streamlit app and refresh or reboot it. Verify Overview, Launch simulation, the existing population and emergency controls, and Statistical analysis. No new Colab notebook or deployment is required.

## Optional automatic local patch (Python 3.9+)

If you have downloaded your latest repository to your computer, extract this update next to it and run:

```bash
python apply_design.py "PATH/TO/YOUR/app.py"
```

The script recognizes the public repository's page configuration, literal sidebar radio, and Overview branch. It refuses unrecognized layouts rather than rewriting the model. It saves a backup and preserves existing theme configuration. Upload only the updated app file, `evacsim_theme.py`, and optional `.streamlit/config.toml` to GitHub. Do not upload the patch script or backup.

## Scope and testing

This is an update package, not the full application. The newest V2 source archive was not available in the working session; the public repository appeared to contain the older Overview layout. The module and patch utility were syntax-checked, and the patch was tested on representative navigation code. The actual V2 app and live Streamlit interface were not tested. Decorative agents are not simulation output; the animation honors reduced-motion preferences. Native widgets and plots continue to use their existing application code.
