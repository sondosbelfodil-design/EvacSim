# EvacSim — Chapter 4 website

1. Extract this folder and open it in VS Code.
2. Optional: copy your Blender export into this folder and name it `building.glb`. Alternatively upload the GLB inside the app.
3. In the VS Code terminal, run:

   ```powershell
   python -m pip install -r requirements.txt
   python -m streamlit run app.py
   ```

4. Open the local URL printed by Streamlit (usually http://localhost:8501). Keep the terminal running. The Statistical analysis page works without a GLB.

The app uses the original Chapter 4 simulation engine and the previous walking-agent visualization. The actual GLB is not bundled; export it from your existing Blender project or download it from Colab. Check coordinate alignment and remove duplicate static characters from your export if necessary. This is an educational model, not validated safety software.

To publish online: create a GitHub repository with these files and optionally the fictional GLB (only if you have permission to share it), then deploy `app.py` on Streamlit Community Cloud. Do not upload private data. The host must run Python; a static HTML host cannot execute the model.
