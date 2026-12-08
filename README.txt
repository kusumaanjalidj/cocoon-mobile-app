# Silkworm Cocoon Classification – Mobile Web App

This starter app lets you upload a screenshot of your model output and creates:
- Pie chart of the number of detected cocoons per class
- Bar graph of average confidence per class
- Flowchart of the image-to-chart workflow
- CSV download of the extracted rows

## Publish it free with Streamlit Community Cloud

1. On a computer, create/sign in to GitHub: https://github.com/
2. Create a new **public** repository, for example `cocoon-mobile-app`.
3. Upload `app.py`, `requirements.txt`, and `packages.txt` from this folder.
4. Open https://share.streamlit.io/ and sign in with GitHub.
5. Click **Create app**, select your repository, branch `main`, and main file `app.py`.
6. Deploy. Streamlit will install the dependencies. Wait until the app says it is running.
7. Copy the app URL. Open that URL on your Android phone in Chrome.
8. In Chrome, tap ⋮ → **Add to Home screen** (or **Install app**, if shown). It will then appear like an app icon.

## Important
- This version reads text from a screenshot using OCR. Tilted, blurry, or small text may be read incorrectly.
- Always review/edit the extracted table before trusting the charts.
- It does not run your original AI cocoon classification model. To classify a fresh cocoon photo directly, the trained model file and its inference code must be connected to this app.
