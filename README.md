# COMPAS Fairness Audit Web App

## Project Topic

This project is a **COMPAS Fairness Audit Web Application** that analyzes the fairness of criminal risk prediction models. It helps identify bias in model predictions across demographic groups such as race and gender.

---

## About the Project

This is a full-stack application built using:

- **Frontend:** Next.js (React)
- **Backend:** FastAPI (Python)
- **Dataset:** COMPAS dataset

The system allows users to:
- Run a machine learning pipeline
- Evaluate fairness across groups
- Analyze calibration of predictions
- Identify sensitive cases
- Route cases for human review
- Store review decisions

---

## Folder Structure
## Folder Structure

```
project-root/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── data.py
│   │   │   ├── pipeline.py
│   │   │   ├── fairness.py
│   │   │   ├── calibration.py
│   │   │   ├── sensitivity.py
│   │   │   ├── explain.py
│   │   │   ├── store.py
│   │   │   └── schemas.py
│   ├── data/
│   └── runs/
│
├── frontend/
│   ├── app/
│   │   ├── settings/
│   │   ├── fairness/
│   │   ├── calibration/
│   │   ├── routing/
│   │   ├── review/
│   ├── components/
│   ├── lib/
│
└── README.md
```


---

## Project Flow

1. Go to **Settings page**
2. Run pipeline → generates `run_id`
3. Backend stores model + predictions
4. Go to **Fairness page**
5. Go to **Calibration page**
6. Go to **Routing page**
7. Apply routing policy
8. Go to **Review page**
9. Review routed cases

---

## Webpages Explanation

### 1. Settings (`/settings`)
- Entry point of the app
- Runs the ML pipeline
- Generates `run_id`
- Displays AUC, accuracy

---

### 2. Fairness (`/fairness`)
- Shows fairness metrics across:
  - race
  - sex
  - intersection groups
- Detects bias in model

---

### 3. Calibration (`/calibration`)
- Shows how accurate predicted probabilities are
- Displays Brier score and calibration bins

---

### 4. Routing (`/routing`)
- Computes sensitivity of predictions
- Routes sensitive cases for human review
- Shows:
  - auto rate
  - routed rate
  - fairness gap

---

### 5. Review (`/review`)
- Displays routed cases
- Allows manual decision
- Stores review decisions

---

## Backend API Endpoints

- `GET /health`
- `POST /run`
- `GET /run/{run_id}/fairness`
- `GET /run/{run_id}/calibration`
- `POST /run/{run_id}/routing`
- `GET /run/{run_id}/cases`
- `POST /run/{run_id}/review`
- `GET /run/{run_id}/review`

---

## How to Run the Project

You need **two terminals**.

---

### Terminal 1 — Backend

```cmd
cd backend
python -m pip install fastapi uvicorn pandas scikit-learn
python -m uvicorn app.main:app --reload
```
Check backend:
```cmd
http://localhost:8000/health
```
Terminal 2 — Frontend
```cmd
cd frontend
npm install
npm run dev
```
Open frontend:
```cmd
http://localhost:3000/settings
```
## Persistence

- Runs are stored in **memory + disk**
- Models and predictions are saved
- Routing results are stored
- Reviews persist after backend restart

---

## What Is Completed

### Backend
- Pipeline execution
- Fairness metrics
- Calibration metrics
- Routing logic
- Review system
- Disk persistence added

### Frontend
- Settings page working
- Routing page working
- API integration done
- Charts and tables integrated

---

## What Needs Improvement

- Improve routing speed (add caching)
- Improve UI/UX
- Add loading indicators
- Enhance review interface
- Add better error handling
- Optimize sensitivity computation

---

## Important Notes

- Always start from `/settings`
- Review page depends on routing
- Routing depends on `run_id`
- Backend must run on port **8000**
- Frontend must run on port **3000**

---

## Final Status

The project is fully functional with:

- Working backend
- Working frontend
- Integrated workflow
- Persistence support

---

## Remaining Work

- Optimization
- UI improvements
- Final polishing

---

## Handoff

To continue:

1. Run backend
2. Run frontend
3. Start from `/settings`
4. Follow full workflow
5. Improve performance and UI

