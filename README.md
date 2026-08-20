# OPTI-PRAVAH — Optimized Predictive Railway Analytics & Visualization

**OPTI-PRAVAH** is a high-fidelity geospatial railway intelligence simulation framework designed to model, predict, and optimize train traffic across the Indian block-network. 

It tracks synthetic Indian Railway conditions over a topological graph spanning 12 major nodes (CSMT, Pune, Nagpur, Bhusawal, etc.), generating massive systemic analysis including real-time path deviation due to delay, AI traffic pattern insights, and 60-FPS vector interpolation visualizations.

---

## 🔥 Features & Capabilities

- **AI Delay Prediction:** Simulates predicting block-level delays using a combined XGBoost + PyTorch LSTM ensemble learning model reading metrics like weather, speed limits, disruption statuses, and physical line congestion.
- **Automated Routing (Segmented Dijkstra & Collision Avoidance):** Executes intelligent path recalculation dynamically across the *entire remaining journey*. Transitioned from simple node analytics to **hyper-granular Track-Level routing (e.g. `PF3` and `Track T1`)**. The engine mathematically parses `platform_track_connections.csv` logic, dynamically generating unique Switcher Penalties (`delay_added`), saving times, and completely sidestepping cascading closures over the Next.js visual topology.
- **Reroute Analytics Dashboard:** Rerouting commands natively render detailed chronological impact analysis on the UI including accurate time-saved algorithms, precise string arrays of tracks adopted, and highlights of granular sequence changes spanning the entire network.
- **Live Train Telemetry Engine:** Real-time polling generating deterministic but dynamic motion across Map layers using 60-FPS `requestAnimationFrame` interpolations to emulate geospatial GPS feeds. High-contrast Light and Dark mode rendering natively tracks basemap visibility.
- **Dynamic Scenario Stress-Tests:** Toggle live global contexts instantly. Simulate "NORMAL DAY," "MONSOON STORM," or "RUSH HOUR" to radically alter delay variables universally across all trains—natively syncing downwards into the Python XGBoost constraints to influence dynamic collision weights.
- **Tiered Graphical Hierarchy:** Major Networks Hubs spawn glowing Hexagonal rings, mid-size Junctions render Shield UI cards, and deep-line local stops show minimalist bold dot targets based purely on Node Degree connectivity computations.

---

## 📽️ Project Presentation & Slide Deck

Inside the root directory, you will find `opti-pravah_presentation.md`.
This markdown document has been expertly curated in **Marp formatting** to be converted natively into a high-fidelity PowerPoint / Speaker Slide-deck. It breaks down the math behind the ML models and the execution limits of the Application graphically.

For publication/report reuse, a paper-ready delay-metrics asset is available at:
- `docs/research/delay_prediction_metrics.md` (includes figure + benchmarking template table)

---

## 🏗️ The Tech Stack

| Domain | Technology | Use Case |
|-------|-----------|----------|
| **Backend Core** | FastAPI / Python 3.8+ | REST Server handling core logic processing and data sourcing |
| **Machine Learning** | PyTorch, XGBoost, Scikit | Ensemble training modeling pipeline (`delay_model.pkl`) |
| **Operations Research**| NetworkX (DiGraph) | BFS / Dijkstra pathfinding over simulated graph |
| **Frontend Runtime** | Next.js 14 App Router | React Server Components controlling DOM hydration & execution |
| **Map Engine** | MapLibre GL JS | Low-level WebGL Canvas manipulation |
| **Styling** | Tailwind CSS + BaseUI | Unified CSS Variables building "Neon / Cybernetic" themes |

---

## 🚀 Quick Launch (Run Commands)

Here are the essential commands to run the OPTI-PRAVAH platform locally. You will need two terminal windows.

### 1. Backend Service (Port 8000)

*Open a terminal window and navigate to the project root.*

```bash
cd opti/
pip install -r requirements.txt
python -m pip install torch torchvision torchaudio  # Core AI requirement

# Generate Base Data Matrices (first run only)
python scripts/generate_indian_railways_datasets.py
python scripts/generate_schedules.py

# Train the Hybrid ML Models
python backend/ml/train_delay_model.py

# Launch the Uvicorn API Server
python -m uvicorn backend.api.main:app --reload
```

### 2. Frontend Modern UI (Port 3000)

*Open a second terminal window.*

```bash
cd opti/frontend-next/
npm install
npm run dev
```

The system is now live at **[http://localhost:3000](http://localhost:3000)**.

---

## 🧠 Core System Architecture & Logic Flow

The repository is split into dual execution models (`opti/backend` doing the math, `opti/frontend-next/` drawing the paint). 

### Backend Infrastructure (`opti/backend`)
Handles massive calculation arrays completely disconnected from client polling requests.
- `API/`: RESTful entry layers. Houses endpoints like `/live-status` (telemetry generation), `/predict-delay` (lazy-loaded AI inferencing), and `/auto-reroute` (Graph Pathfinding).
- `ML/`: `hybrid_engine.py` wraps the offline trained XGBoost `.pkl` states alongside PyTorch structures. 
- `Routing/`: `auto_reroute.py` acts as the master AI agent—it loads current constraints, sweeps the NetworkX Digraph for alternative blocks, ensures collision checking against moving nodes, and mathematically stitches disjointed routes together to form bypass trajectories.

### Frontend Modern Dashboard (`opti/frontend-next`)
Built purely in React/Next.js 14 utilizing Client Hooks for map interaction.
- `src/components/map/MapboxMap.tsx`: The heart of the display. Controls a `MapLibre` native DOM reference. Generates vector layers for raw land tracks (Ballast, Sleepers, Rail-cores) and manages thousands of DOM element calculations per frame to animate Train movement using `turf.js`.
- `src/components/ntes/`: Portions of "National Train Enquiry System" layouts. Houses highly typed `<Select>` interactions and tabular rendering data.
- `src/components/panels/`: Action items. The UI that allows triggers. E.g., clicking on the Map highlights a train globally, firing `page.tsx` states, dropping down the `TrainDetail` action card which enables the user to press "Initialize Auto Reroute."

### The Global Sync Bridge
Because Next.js expects a strict one-way React flow, Opti-Pravah handles synchronization by placing state high up the rendering tree (`app/page.tsx`). 

When a user selects a train in a nested grid component (`TrainList.tsx`), it executes a callback prop up to `page.tsx`. `page.tsx` then prop-drills the new `selectedTrainId` down into `<MapboxMap />`. The Map intercepting the updated ID automatically toggles CSS z-indexes to raise the selected train markers to the top of the GUI, fires backend calls to grab BFS path history, draws a glowing Ghost Line, and physically zooms the WebGL Camera into the coordinates—all entirely decoupled.