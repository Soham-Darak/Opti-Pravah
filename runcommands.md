# OPTI-PRAVAH Run Commands

Here are the essential commands to run the OPTI-PRAVAH project locally.

## 1. Backend (FastAPI / Python)

*Open a terminal window and navigate to the root `opti` directory.*

```bash
cd opti
pip install -r requirements.txt
python -m pip install torch torchvision torchaudio  # PyTorch is required for LSTM models

# Generate synthetic network data (only needed on first run or if data drops)
python scripts/generate_indian_railways_datasets.py
python scripts/generate_schedules.py

# Train the Hybrid ML Model (XGBoost + LSTM)
python backend/ml/train_delay_model.py

# Start the FastAPI Server
python -m uvicorn backend.api.main:app --reload
```
*The backend API will run at http://localhost:8000. You can view docs at http://localhost:8000/docs.*

## 2. Frontend (Next.js 14 App Router)

*Open a second terminal window.*

```bash
cd opti/frontend-next
npm install
npm run dev
```

*The frontend application will compile and launch on http://localhost:3000.*

## Quick Launch (Windows Users)
If you have a customized script:
```bat
.\launch_opti.bat
```
