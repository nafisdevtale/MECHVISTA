<!--
MECHVISTA | Predictive Maintenance Intelligence
Project documentation maintained by Nafis Devtale.
-->

<p align="center">
  <img src="assets/mechvista-banner.svg" alt="MECHVISTA | Predictive Maintenance Intelligence" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/nafisdevtale/MECHVISTA"><img src="https://img.shields.io/badge/PROJECT-MECHVISTA-142B35?style=for-the-badge" alt="MECHVISTA" /></a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Next.js-14-111111?style=for-the-badge&logo=nextdotjs&logoColor=white" alt="Next.js 14" />
  <img src="https://img.shields.io/badge/scikit--learn-ML-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
</p>

<p align="center">
  <strong>Condition monitoring · Predictive modelling · Bearing diagnostics · Telemetry · RUL research</strong>
</p>

<p align="center">
  <a href="#the-system">THE SYSTEM</a> &nbsp;·&nbsp;
  <a href="#model-tracks">MODEL TRACKS</a> &nbsp;·&nbsp;
  <a href="#results">RESULTS</a> &nbsp;·&nbsp;
  <a href="#run-locally">RUN LOCALLY</a> &nbsp;·&nbsp;
  <a href="#api-map">API MAP</a>
</p>

---

> **Research and engineering demonstration.** MECHVISTA combines benchmark-trained models, simulated telemetry and application workflows to explore predictive maintenance. The AI4I dataset is synthetic, the operational machine baseline is illustrative, and the CWRU/RUL models have explicit research limitations. Nothing in this repository is validated for safety-critical industrial control, automatic shutdown or unsupervised maintenance decisions.

## The system

MECHVISTA started as a predictive-maintenance machine-learning project. It has grown into a modular condition-monitoring platform: data and model registries, multiple inference tracks, telemetry ingestion, operational diagnostics, alert handling, remaining-useful-life research, role-based access and a browser dashboard.

The goal is to make the full path inspectable:

**measure → validate → extract features → evaluate condition → explain → record**

It is not just a classifier wrapped in a dashboard. The repository separates benchmark inference from operational telemetry, keeps model and input contracts explicit, and documents where the available data does *not* support a real-world claim.

### A tour through the platform

| Area | What it does |
|---|---|
| **Overview** | Summarises benchmark and asset state, model status and condition indicators. |
| **Assets** | Registers reference assets and their associated sensors. |
| **Monitoring** | Displays sensor readings, vibration windows, condition trends and data-quality state. |
| **Diagnostics** | Runs track-specific inference, reviews alerts and displays feature-attribution output. |
| **Intelligence** | Compares model evaluation, statistical analysis and bearing RUL research. |
| **Data & Audit** | Shows dataset provenance, model/schema metadata, audit information and session CSV export. |
| **Simulator** | Generates controlled sensor scenarios for repeatable demonstrations and testing. |

---

## The system architecture

The frontend and backend are deliberately separated. The frontend handles the operator-facing workflow; the FastAPI service owns validation, model execution, telemetry processing, persistence and authorization.

```mermaid
flowchart LR
    U[Engineer / Operator] --> FE[Next.js dashboard]
    FE <-->|HTTPS / JSON| API[FastAPI service]

    subgraph Inputs
      AI[AI4I benchmark records]
      CW[CWRU bearing features]
      SIM[Telemetry simulator]
      EXT[HTTP batch ingestion]
      MQTT[MQTT adapter]
    end

    AI --> REG[Dataset + schema registry]
    CW --> REG
    REG --> INF[Track-aware inference engine]
    SIM --> TEL[Telemetry pipeline]
    EXT --> TEL
    MQTT --> TEL

    TEL --> BUF[Per-sensor buffers]
    BUF --> WIN[Windowing + quality checks]
    WIN --> FEAT[Operational feature extraction]
    FEAT --> DIAG[Anomaly and diagnostic services]

    INF --> DIAG
    DIAG --> ALERT[Alert lifecycle + explainability]
    DIAG --> RUL[Research RUL estimator]

    API --> REG
    API --> INF
    API --> TEL
    API --> DIAG
    API --> RUL
    API --> DB[(SQLite / PostgreSQL repositories)]
    API --> SEC[JWT + role-based access]
    ALERT --> DB
    TEL --> DB
    SEC --> DB
```

### Engineering boundaries

- **Benchmark inference is not operational telemetry inference.** AI4I and CWRU inputs are checked against versioned schemas. Operational vibration features are kept on their own track rather than being passed into incompatible benchmark models.
- **Models travel with their contracts.** Dataset, task, model and schema identifiers are resolved through registries. Input feature order, numeric domains, missing-value policy, model lifecycle and artifact integrity are checked.
- **The telemetry path is separate from offline training.** Incoming waveform batches are validated, buffered, windowed and converted into operational features before diagnostic services evaluate them.
- **Persistence is behind repositories.** Local development and tests use SQLite in WAL mode. Production mode selects PostgreSQL through DATABASE_URL and fails closed if the database is not configured correctly.

---

## Model tracks

The platform currently exposes three distinct modelling areas. Their data sources and evaluation boundaries are intentionally not interchangeable.

### 01 — AI4I 2020 machine-failure benchmark

**Task:** Binary classification of the Machine failure target using the UCI AI4I 2020 MECHVISTA dataset.

- 10,000 synthetic observations.
- Six original predictors: product type, air temperature, process temperature, rotational speed, torque and tool wear.
- Two engineered predictors: temperature difference and mechanical power.
- Logistic Regression baseline and Random Forest model pipelines.
- Preprocessing is stored with each estimator in a scikit-learn Pipeline.
- The selected decision threshold is chosen by maximising F2 on five-fold out-of-fold training probabilities.

**Leakage controls matter here.** UDI and Product ID are identifiers, not predictors. The failure-mode flags TWF, HDF, PWF, OSF and RNF are excluded because they reveal information that would not be available before the overall failure label is known.

### 02 — CWRU bearing-fault research track

Two separate research tasks use the Case Western Reserve University Bearing Data Center benchmark:

| Task | Classes | Evaluation boundary |
|---|---|---|
| Four-class health-state recognition | Normal, Ball, Inner Race, Outer Race | Recording-disjoint and operating-condition holdout protocols |
| Three-class fault-mode diagnosis | Ball, Inner Race, Outer Race | Specimen-disjoint evaluation; Normal is excluded |

The CWRU inference path is **disabled by default** and requires the explicit research feature flag ENABLE_CWRU_RESEARCH_INFERENCE. Its output probabilities are documented as uncalibrated tree-ensemble frequencies, not physical certainty.

### 03 — Synthetic bearing degradation / RUL research

The RUL module estimates remaining useful life from degradation features such as RMS progression, peak-to-peak growth, kurtosis trend, crest-factor trend, high-frequency energy ratio and window variation.

**Provenance is important:** this model is trained on a physically motivated synthetic run-to-failure dataset. It does **not** train on raw NASA IMS sensor files. NASA IMS is referenced as a research provenance candidate, not as the model's training data.

---

## Results

The numbers below are read from the evaluation artifacts committed in this repository. They describe benchmark evaluation, not expected performance on an unseen industrial plant.

### AI4I Random Forest — held-out test set

<details open>
<summary><strong>Model results at the training-selected threshold of 0.31</strong></summary>

| Metric | Held-out test result |
|---|---:|
| Average precision / PR-AUC | **0.8687** |
| ROC-AUC | **0.9684** |
| Precision | **0.6556** |
| Recall | **0.8676** |
| F1 | **0.7468** |
| F2 | **0.8149** |
| Balanced accuracy | **0.9258** |
| Brier score | **0.0113** |

The 0.31 cutoff was selected by F2 maximisation using five-fold out-of-fold training probabilities. At that cutoff, the held-out set contains 59 true positives, 9 false negatives, 31 false positives and 1,901 true negatives.

The lower threshold increases recall relative to the default 0.50 cutoff, while also increasing false alarms. The choice of threshold is an explicit operating trade-off, not a universal maintenance rule.

</details>

### CWRU evaluation protocols

| Protocol | Task / split | Balanced accuracy | Macro-F1 | Brier score |
|---|---|---:|---:|---:|
| A | Four-class, recording-disjoint | **99.39%** | 0.9914 | 0.0125 |
| B | Three-class, specimen-disjoint | **78.24%** | 0.7780 | 0.7833 |
| C | Four-class, 3 HP operating-condition holdout | **98.60%** | 0.9800 | 0.0245 |

**Interpret these with the split design.** Protocol A separates recordings, not physical bearing specimens; the Normal class is represented by only one physical bearing specimen. Protocol C holds out the 3 HP operating condition but physical specimens overlap between train and test. Protocol B is the specimen-disjoint fault-mode protocol and is materially harder. The high Brier score in Protocol B also highlights poor probability calibration.

<details>
<summary><strong>How to read the CWRU protocols</strong> — what each split does and does not test</summary>

- **Protocol A — recording-disjoint:** separates recording runs. It is useful for checking consistency across runs, but it does not test generalisation to a completely unseen physical bearing. The Normal class has only one physical bearing specimen in the available cohort.
- **Protocol B — specimen-disjoint:** holds bearing specimens out of training. This is the most direct of the three protocols for testing specimen-level separation, and it produces the lower, more challenging result shown above.
- **Protocol C — operating-condition holdout:** trains on 0, 1 and 2 HP loads and evaluates on the held-out 3 HP condition. Because bearing specimens overlap, it tests operating-load transfer rather than unseen-bearing transfer.

The four-class and three-class models are different tasks. The three-class task excludes Normal and must not be used to distinguish healthy from faulty bearings.
</details>

### Synthetic RUL evaluation

| Metric | Held-out synthetic bearing |
|---|---:|
| MAE | **57.84 hours** |
| RMSE | **82.91 hours** |
| Test samples | 700 |
| Uncertainty representation | Tree-ensemble dispersion, **uncalibrated** |

The interval is not a calibrated coverage guarantee. It should be treated as a research uncertainty indicator only.

<details>
<summary><strong>RUL provenance and interval interpretation</strong></summary>

The model is trained on generated bearing-degradation trajectories with a bearing-disjoint train/test protocol. The synthetic trajectories are parameterised from published run-to-failure characteristics; they are not raw NASA IMS files.

The reported lower/upper interval is derived from dispersion across the tree ensemble. It has not been calibrated to a target coverage level, so it should not be described as an 80% or 90% confidence interval. The held-out error values are specific to the synthetic evaluation set.
</details>

---

## Visual evaluation

The plots below are generated from the repository's stored evaluation outputs.

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>Model comparison</strong><br/>
      <img src="outputs/figures/model_comparison.png" alt="Logistic Regression and Random Forest model comparison" width="100%" />
    </td>
    <td width="50%" valign="top">
      <strong>ROC curves</strong><br/>
      <img src="outputs/figures/roc_curves.png" alt="ROC curves for predictive maintenance models" width="100%" />
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>Precision–recall curves</strong><br/>
      <img src="outputs/figures/precision_recall_curves.png" alt="Precision recall curves" width="100%" />
    </td>
    <td width="50%" valign="top">
      <strong>Random Forest confusion matrix</strong><br/>
      <img src="outputs/figures/confusion_matrix_rf_test_optimal.png" alt="Random Forest confusion matrix at selected threshold" width="100%" />
    </td>
  </tr>
</table>

---

## Real-time telemetry and diagnostics

The operational pipeline is designed around sensor-level ingestion rather than treating each HTTP request as an isolated model prediction.

### Telemetry workflow

1. Register an asset and one or more sensors.
2. Submit scalar readings or a batch of vibration samples.
3. Validate sample metadata and signal quality.
4. Buffer samples per sensor and form sliding windows.
5. Extract operational time- and frequency-domain features.
6. Evaluate anomaly and diagnostic state.
7. Persist relevant readings, features, alerts and audit events.

### Built-in simulation conditions

The simulator can generate repeatable examples of:
- Stable baseline operation.
- Increased vibration amplitude / imbalance.
- Periodic impact behaviour associated with an outer-race-style defect.
- Impulsive disturbances.
- Rotational-frequency shifts.
- Intermittent sampling gaps.
- Sensor disconnection / flatline.

For the vibration demo, the documented configuration uses 2,048 Hz samples, 2,048-sample windows and 50% overlap. Consecutive windows therefore share samples and are correlated; they must not be treated as independent observations.

<details>
<summary><strong>Windowing, overlap and alert timing assumptions</strong></summary>

- Window length: 2,048 samples at 2,048 Hz, equivalent to a 1-second window.
- Overlap: 50%, so the next evaluation begins after 1,024 new samples (0.5 seconds).
- Alert debounce: the hysteresis logic requires three consecutive anomalous window evaluations before creating an alert.
- Under ideal synchronous conditions, a sustained abnormal signal takes approximately 2 seconds from signal onset to alert creation: 1 second to fill the first window, then two 0.5-second evaluation strides.

These are analytical timing estimates, not a guaranteed physical detection latency. Transport delay, queueing, scheduling jitter, data-quality rejection and structural ringing can change observed timing.
</details>

### Diagnostics and alert handling

- Robust baseline statistics and anomaly scoring.
- Alert hysteresis requiring repeated anomalous windows before alert creation.
- Alert lifecycle operations: acknowledge and resolve, with role checks and audit records.
- Local feature attribution using Saabas-style greedy decision-tree path decomposition.

The attribution method is **not TreeSHAP**, does not provide causal explanations and should not be interpreted as proof of a physical failure mechanism.

### MQTT boundary

An MQTT adapter is included as an integration point, with simulated message handling for development. A live external broker, plant sensor network and device provisioning are infrastructure integrations; they are not automatically supplied by this repository.

---

## Application and access control

The Next.js dashboard contains seven views: Overview, Assets, Monitoring, Diagnostics, Intelligence, Data & Audit, and Simulator.

The backend protects operational actions with signed bearer tokens and role-based access control:

| Role | Access level |
|---|---|
| VIEWER | Read-only monitoring, assets and diagnostic information |
| OPERATOR | Inference, simulator operation and alert acknowledgement |
| MAINTAINER | Asset/sensor management and alert resolution |
| ADMIN | User administration and privileged audit access |

Security implementation includes:
- HMAC-SHA256 signed JWTs with explicit claim validation.
- PBKDF2-HMAC-SHA256 password hashing with 600,000 iterations.
- Random per-user salts and constant-time password verification.
- Password-length and blocklist checks for production bootstrap credentials.
- Token revocation and role checks.
- Sliding-window request throttling and audit records for security-relevant actions.

Production settings are validated at startup. Never commit database connection strings, JWT secrets, bootstrap credentials or local environment files.

---

## Demo login credentials

### Deployed dashboard

Open the live dashboard: **[https://mechvista.vercel.app](https://mechvista.vercel.app)**.

The backend provisions these account usernames when its user database is first initialized:

| Account | Username | Production password |
|---|---|---|
| Administrator | `admin` | The private value configured as `BOOTSTRAP_ADMIN_PASSWORD` at initial database provisioning |
| Operator | `operator` | The private value configured as `BOOTSTRAP_OPERATOR_PASSWORD` at initial database provisioning |

**There is no shared or hard-coded production password.** The production passwords are private deployment secrets and must not be published in this repository. Changing either environment variable after the accounts have been created does **not** change the existing account password; the database stores the password hash and the bootstrap process does not overwrite existing users. If a deployed password has been lost, retrieve it from the secure credential record used during initial provisioning or carry out an authorised password reset against the existing user database. Do not re-run first-time database bootstrap on a populated database.


**PostgreSQL deployment note:** The FastAPI runtime does not automatically create PostgreSQL users. Initial accounts are provisioned explicitly from a trusted operations environment with `python -m src.storage.postgres_bootstrap`, using `DATABASE_URL`, `BOOTSTRAP_ADMIN_PASSWORD` and `BOOTSTRAP_OPERATOR_PASSWORD`. This command creates the two accounts only when the users table is empty; it reports existing accounts and does not reset their passwords. The API currently has no self-service password-reset endpoint.

### Local development defaults only

For a fresh local SQLite development database, when the bootstrap variables are not set, the non-production defaults are:

| Account | Username | Local-only password |
|---|---|---|
| Administrator | `admin` | `AdminPass123!` |
| Operator | `operator` | `OperatorPass123!` |

These local defaults are **not production credentials**. For a local setup, preferably set your own values for `BOOTSTRAP_ADMIN_PASSWORD` and `BOOTSTRAP_OPERATOR_PASSWORD` before the first application startup. If the local users table already contains accounts, changing those variables will not reset existing passwords.

---

## Technology stack

| Layer | Main technologies |
|---|---|
| Frontend | Next.js 14 · React 18 · TypeScript · Tailwind CSS · Recharts |
| API | Python 3.12 · FastAPI · Pydantic |
| Machine learning | scikit-learn · NumPy · Pandas · SciPy · Joblib |
| Signal processing | NumPy · SciPy · operational feature extraction |
| Data analysis | Mann–Whitney U · Benjamini–Hochberg FDR · Chi-square |
| Persistence | SQLite (local/test) · PostgreSQL with Psycopg 3 (production) |
| Security | JWT HS256 · PBKDF2-HMAC-SHA256 · RBAC |
| Testing | pytest · HTTPX · Vitest · Testing Library |
| Deployment tooling | Vercel-compatible split frontend/backend · Docker |

---

## Run locally

### Requirements

- Python **3.12**
- Node.js and npm compatible with the frontend lockfile
- Git

### 1. Clone and prepare the backend

```bash
git clone https://github.com/nafisdevtale/MECHVISTA.git
cd MECHVISTA

python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

The local backend uses SQLite by default. The dataset and pre-trained model artifacts are included in the repository. To refresh the AI4I dataset from UCI, use the downloader documented in data/README.md.

### 2. Configure local environment

Set the following in your shell. Use local-only values; do not commit them.

```bash
export ENVIRONMENT=development
export DATABASE_PATH=data/production_maintenance.db
export ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
export ENABLE_CWRU_RESEARCH_INFERENCE=false

# Supply private local development secrets before using authentication:
export JWT_SECRET_KEY="replace-with-a-random-local-secret-of-at-least-32-characters"
export BOOTSTRAP_ADMIN_PASSWORD="replace-with-a-strong-local-admin-passphrase"
export BOOTSTRAP_OPERATOR_PASSWORD="replace-with-a-strong-local-operator-passphrase"
```

### 3. Start FastAPI

In the repository root:

```bash
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

Local API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Liveness: http://localhost:8000/api/v2/health/live
- Readiness: http://localhost:8000/api/v2/health/ready

### 4. Start the Next.js dashboard

Open a second terminal:

```bash
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

The dashboard runs at http://localhost:3000 and calls the backend at http://localhost:8000 by default.

---

## API map

The API is organised by domain. All protected operations require a valid bearer token and the appropriate role.

| Prefix / endpoint group | Purpose |
|---|---|
| /api/overview · /api/model/metrics · /api/statistics | Legacy AI4I overview and evaluation endpoints |
| /api/v2/config · /datasets · /models · /schemas | Track, dataset, model and feature-schema registries |
| /api/v2/predict | Versioned, track-aware inference |
| /api/v2/telemetry | Assets, sensors, scalar readings, vibration batches, windows and quality state |
| /api/v2/diagnostics | Condition summaries, trends, alerts and model explanations |
| /api/v2/rul | RUL model metadata, prediction, trajectory and benchmark provenance |
| /api/v2/auth | Login, session identity, logout and user administration |
| /api/v2/health | Liveness and readiness probes |
| /api/v2/metrics | Backend and telemetry observability metrics |

For request and response schemas, run the API locally and inspect the generated OpenAPI documentation at /docs. In production mode, interactive API documentation is disabled by the application configuration.

---

## Production deployment

The repository is structured for a split deployment:

- **Frontend project:** deploy the Next.js application with the Vercel project root set to frontend/.
- **Backend project:** deploy the FastAPI application from the repository root, where app.py and requirements.txt are located.
- **Database:** production mode requires a PostgreSQL DATABASE_URL. Local SQLite is not used as a silent production fallback.

### Required production configuration

| Variable | Purpose |
|---|---|
| ENVIRONMENT=production | Enables fail-closed production configuration |
| DATABASE_URL | PostgreSQL connection URL |
| JWT_SECRET_KEY | High-entropy signing key, at least 32 characters |
| BOOTSTRAP_ADMIN_PASSWORD | Initial admin passphrase, at least 15 characters and not blocklisted |
| BOOTSTRAP_OPERATOR_PASSWORD | Initial operator passphrase, at least 15 characters and not blocklisted |
| ALLOWED_ORIGINS | Exact frontend origin(s); do not use wildcard CORS in production |
| ENABLE_CWRU_RESEARCH_INFERENCE=false | Keeps the CWRU research track gated by default |

Apply or validate PostgreSQL schema migrations and seed initial accounts from a trusted environment:

```bash
python -m src.storage.postgres_bootstrap
```

For a read-only connectivity and schema check:

```bash
python -m src.storage.postgres_bootstrap --check-only
```

Set real secrets in the deployment provider's secret manager. Do not paste production values into shell history, issue trackers or this README.

<details>
<summary><strong>Split Vercel project layout</strong> — deployment shape</summary>

1. **Backend project:** connect this repository and use the repository root. The FastAPI entrypoint is app.py and production dependencies are in requirements.txt. The root .vercelignore excludes frontend assets, tests, raw/local data and figure files from the backend bundle.
2. **Frontend project:** connect the same repository and set the project root directory to frontend/. Configure NEXT_PUBLIC_API_BASE_URL to the deployed backend URL, without a trailing slash.
3. **Database:** attach a PostgreSQL database and set DATABASE_URL in the backend environment.
4. **CORS:** set ALLOWED_ORIGINS to the exact deployed frontend origin. Avoid wildcard origins for public production deployments.
5. **Research gate:** leave ENABLE_CWRU_RESEARCH_INFERENCE=false unless the CWRU research endpoint is intentionally being made available.

Run the PostgreSQL bootstrap/migration command from a trusted environment with the database URL and bootstrap secrets available. Production mode disables interactive API documentation; use local development or the health and readiness endpoints for verification.
</details>

The repository also includes a Dockerfile for container packaging. The active production database selector requires PostgreSQL when production mode is enabled; review the deployment configuration against src/storage/db.py before using a container host or older SQLite-only deployment instructions.

---

## Tests and quality checks

Run the backend test suite from the repository root:

```bash
PYTHONPATH=. pytest
```

Run frontend checks:

```bash
cd frontend
npm test
npm run lint
npm run build
```

The test suite covers data validation, feature engineering, model pipelines, evaluation, inference contracts, telemetry, alerts, authentication, role permissions, persistence and frontend views. A test command should be run in the target environment before treating a build as verified.

---

## Data, research and provenance

### AI4I 2020 MECHVISTA Dataset

- Source: [UCI Machine Learning Repository — AI4I 2020](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset)
- DOI: [10.24432/C5HS5C](https://doi.org/10.24432/C5HS5C)
- Licence: CC BY 4.0
- Dataset documentation and schema: [data/README.md](data/README.md)

### CWRU Bearing Data Center

The CWRU track uses bearing vibration benchmark recordings and documents its cohort harmonisation, task labels, split protocols and calibration limitations in the model metadata and research tests. See the model metadata under models/cwru/.

### RUL provenance

The current RUL estimator uses synthetic degradation trajectories. It does not consume raw NASA IMS bearing files. The model metadata under models/rul/ records this provenance and its uncalibrated uncertainty method.

---

## Repository map

```text
MECHVISTA/
├── app.py                      # FastAPI application entrypoint
├── src/
│   ├── data/                   # Dataset download and validation
│   ├── features/               # Feature engineering and leakage boundaries
│   ├── models/                 # AI4I pipelines and prediction service
│   ├── inference/              # Track-aware inference and adapters
│   ├── registry/               # Dataset, model and schema registries
│   ├── telemetry/              # Buffers, ingestion, quality and MQTT adapter
│   ├── diagnostics/            # Anomaly scoring, alerts and explainability
│   ├── rul/                    # Bearing degradation and RUL research
│   ├── security/               # Authentication, tokens and RBAC
│   ├── storage/                # SQLite / PostgreSQL persistence
│   └── observability/          # Health and metrics endpoints
├── frontend/                   # Next.js 14 dashboard
├── data/                       # AI4I dataset and provenance
├── models/                     # Serialized models and metadata
├── outputs/                    # Evaluation JSON, statistics and figures
├── tests/                      # Backend tests
├── docs/                       # Deployment and engineering notes
├── requirements.txt            # Backend runtime dependencies
├── requirements-dev.txt        # Development and testing dependencies
└── Dockerfile                  # Backend container image
```

---

## Limitations worth keeping visible

1. **AI4I is synthetic.** Its 10,000 observations are benchmark data, not a live industrial historian.
2. **The baseline machine is illustrative.** Severity bands and thresholds are engineering heuristics, not ISO-certified vibration limits or manufacturer-calibrated setpoints.
3. **CWRU results are protocol-dependent.** Recording-disjoint and operating-condition holdout results do not establish generalisation to unseen physical bearing specimens. The three-class specimen-disjoint result is lower and its probabilities are uncalibrated.
4. **RUL is synthetic research.** The model is not trained on raw NASA IMS data, and its tree-dispersion intervals are not calibrated prediction intervals.
5. **Telemetry simulation is not field validation.** External sensors, broker infrastructure, network reliability, calibration and plant-specific acceptance testing remain separate engineering work.
6. **Explainability is not causality.** Saabas-style path attributions describe model contributions, not physical root causes.

---

## Author

**Nafis Devtale** — Instrumentation & Control Engineering, embedded systems, industrial automation and applied machine learning.

- [GitHub](https://github.com/nafisdevtale)
- [LinkedIn](https://www.linkedin.com/in/nafisdevtale07/)
- [Email](mailto:nafisdevtale7@gmail.com)

<p align="center">
  <sub>Built to make the modelling, data boundaries and engineering trade-offs visible — not to hide them behind a prediction score.</sub>
</p>
