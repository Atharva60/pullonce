# PullOnce Streamlit Prototype v8

Hackathon demo prototype for a centralized data-pull request and reuse platform.

## Run locally

```bash
cd pullonce-streamlit-v8
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## What this version demonstrates

- Actual client list:
  - Grubhub, Kroger, Costco, Walmart, United Airlines, Delta Airlines, Target AU, QVC, Viator, Dick's Sporting Goods, REI, Walgreens
- Actual source dropdown:
  - Accertify Payments Data
  - Accertify Chargebacks Data
  - InAuth Device Data
  - Account Protection
  - UBA
- Source-specific column checkboxes
- Mandatory columns are always selected and cannot be deselected:
  - Transaction ID
  - Time
  - Hierarchy ID
- Optional columns are selected by default and can be deselected
- Multiple client selection for a single data pull request
- Data Pull Registry seeded with 100 historical completed entries
- Previous pull matching logic:
  1. Source must match exactly
  2. At least one selected client must overlap with the previous entry
  3. Date range and columns are not used for match eligibility
- All useful previous pulls are displayed
- Demo AI-powered best match selection ranks matching entries using client overlap and reusable breadth
- Mock Spark job only when no useful previous pull exists
- Registry tab for previous pulls


## Streamlit Community Cloud deployment fix

If deployment fails while installing Pillow or pandas and the logs show Python 3.14, redeploy the app using Python 3.12 from Streamlit Cloud Advanced settings.

Recommended deployment steps:

1. Push `app.py`, `requirements.txt`, `packages.txt`, `runtime.txt`, and `.python-version` to the root of your GitHub repo.
2. In Streamlit Community Cloud, delete the failed app deployment if it already exists.
3. Create a new deployment.
4. Open **Advanced settings** before deploying.
5. Select **Python 3.12**.
6. Set main file path to `app.py`.
7. Deploy again.

Reason: the failed deployment used Python 3.14.5. Some pinned dependencies tried to build from source instead of using prebuilt wheels, which caused the Pillow/zlib failure.
