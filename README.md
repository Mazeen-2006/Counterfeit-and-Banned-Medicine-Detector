# SafeMeds App

This repository contains the backend and frontend for the SafeMeds application, which utilizes YOLOv8 to detect counterfeit medical packages.

## Requirements

Install the dependencies first:
```bash
pip install -r requirements.txt
```

## How to Run

1. Open a terminal and run the backend (FastAPI):
   ```bash
   uvicorn main:app --reload
   ```

2. Keep the first terminal running, open another terminal, and run the frontend (Streamlit):
   ```bash
   streamlit run app.py
   ```
