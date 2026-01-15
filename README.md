# A/B Experimentation Platform

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An end-to-end A/B testing platform that automates user assignment, metric computation, statistical hypothesis testing, and experiment decision-making. Built for data-driven product development with robust statistical methods including CUPED variance reduction.

## 🎯 Overview

This platform provides a complete solution for running A/B experiments, from deterministic user assignment to statistical analysis and decision-making. It includes:

- **Deterministic User Assignment** - Hash-based assignment preventing Sample Ratio Mismatch (SRM)
- **Comprehensive Metrics** - CTR, conversion rates, session duration, and guardrail metrics
- **Statistical Testing** - Z-tests, t-tests, and bootstrap confidence intervals
- **CUPED Variance Reduction** - Advanced technique for more powerful experiments
- **Interactive Dashboard** - Streamlit-based visualization and analysis
- **Data Validation** - Automatic checks for data quality and experiment integrity

## 📋 Table of Contents

- [Features](#-features)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Usage](#-usage)
- [Architecture](#-architecture)
- [Statistical Methods](#-statistical-methods)
- [Examples](#-examples)
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)
- [License](#-license)

## ✨ Features

### Core Capabilities

- ✅ **Deterministic User Assignment** - Same user always sees same variant
- ✅ **Multiple Metric Types** - Proportions (CTR, conversion) and means (session duration)
- ✅ **Statistical Hypothesis Testing** - Z-test, t-test with proper assumptions
- ✅ **Guardrail Metrics** - Monitor bounce rate, error rate, retention
- ✅ **CUPED Implementation** - Variance reduction using pre-experiment data
- ✅ **Data Validation** - SRM checks, missing data detection, date validation
- ✅ **Interactive Dashboard** - Real-time experiment analysis
- ✅ **Experiment Logging** - Complete experiment history and decisions

### Statistical Methods

- **Z-test** for proportions (CTR, conversion rate)
- **t-test** for means (session duration, revenue)
- **Bootstrap** for confidence intervals
- **CUPED** for variance reduction (20-50% variance reduction typical)

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd project1
   ```

2. **Create virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 Quick Start

### 1. Generate Synthetic Data

```bash
python src/generate_data.py
```

This creates:
- `data/raw_events.csv` - Event-level experiment data
- `data/users.csv` - User-level summary data

### 2. Run Streamlit Dashboard

```bash
streamlit run app/dashboard.py
```

The dashboard provides:
- Data validation and SRM checks
- Metric computation and comparison
- Statistical hypothesis testing
- Confidence intervals
- Experiment decision (Ship / No Ship / Continue)
- Guardrail metrics monitoring
- Interactive visualizations

### 3. Run Analysis Notebooks

Open Jupyter notebooks in `notebooks/`:
- `01_data_validation.ipynb` - Data quality checks
- `02_metrics.ipynb` - Metric computation examples
- `03_hypothesis_testing.ipynb` - Statistical testing walkthrough

## 📖 Usage

### Basic Experiment Analysis

```python
import pandas as pd
from src.metrics import compute_all_metrics, calculate_lift
from src.statistics import test_hypothesis
from src.utils import validate_experiment_data

# Load experiment data
df = pd.read_csv("data/raw_events.csv")

# Step 1: Validate experiment data
validation = validate_experiment_data(df)
if not validation['is_valid']:
    print("⚠️ Experiment validation failed!")
    print(validation['errors'])
    exit()

# Step 2: Compute metrics
metrics = compute_all_metrics(df, primary_metric="ctr")
print(f"Control CTR: {metrics['primary']['control']:.4f}")
print(f"Treatment CTR: {metrics['primary']['treatment']:.4f}")

# Step 3: Calculate lift
lift = calculate_lift(
    metrics['primary']['treatment'],
    metrics['primary']['control']
)
print(f"Lift: {lift:.2f}%")

# Step 4: Statistical test
test_results = test_hypothesis(df, metric_type="ctr")
print(f"P-value: {test_results['p_value']:.4f}")
print(f"Statistically significant: {test_results['p_value'] < 0.05}")

# Step 5: Make decision
if test_results['p_value'] < 0.05 and lift > 0:
    print("🚀 Ship the feature!")
elif test_results['p_value'] < 0.05 and lift < 0:
    print("❌ Do not ship - negative impact")
else:
    print("⏸️ Continue experiment - not enough evidence")
```

### User Assignment

```python
from src.assignment import assign_variant

# Assign user to variant (deterministic)
user_id = "user_123"
variant = assign_variant(user_id, split=0.5)
print(f"User {user_id} assigned to: {variant}")

# Same user always gets same variant
assert assign_variant("user_123", split=0.5) == assign_variant("user_123", split=0.5)
```

### CUPED Variance Reduction

```python
from src.cuped import compute_cuped_adjustment
import numpy as np

# Example: Pre-experiment and post-experiment CTR
treatment_pre = np.array([0.05, 0.06, 0.04, ...])  # Pre-experiment CTR
control_pre = np.array([0.05, 0.05, 0.05, ...])
treatment_post = np.array([0.07, 0.08, 0.06, ...])  # Post-experiment CTR
control_post = np.array([0.05, 0.05, 0.05, ...])

# Compute CUPED-adjusted metrics
lift, t_stat, p_value = compute_cuped_adjustment(
    treatment_post, control_post,
    treatment_pre, control_pre
)

print(f"CUPED Lift: {lift:.2f}%")
print(f"P-value: {p_value:.4f}")
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Streamlit Dashboard                    │
│              (app/dashboard.py)                         │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼────────┐      ┌─────────▼──────────┐
│ Data Validation│      │  Metric Computation│
│  (utils.py)    │      │   (metrics.py)     │
└───────┬────────┘      └─────────┬──────────┘
        │                         │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  Statistical Testing   │
        │  (statistics.py)        │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │   CUPED Adjustment      │
        │   (cuped.py)            │
        └─────────────────────────┘
```

## 📊 Project Structure

```
project1/
├── app/
│   └── dashboard.py              # Streamlit interactive dashboard
├── data/
│   ├── raw_events.csv            # Synthetic experiment events
│   └── users.csv                  # User summary data
├── notebooks/
│   ├── 01_data_validation.ipynb  # Data quality checks
│   ├── 02_metrics.ipynb           # Metric computation
│   └── 03_hypothesis_testing.ipynb # Statistical testing
├── src/
│   ├── assignment.py              # Deterministic user assignment
│   ├── metrics.py                 # Metric computation
│   ├── statistics.py              # Statistical hypothesis testing
│   ├── utils.py                   # Data validation & utilities
│   ├── cuped.py                   # CUPED variance reduction
│   └── generate_data.py           # Synthetic data generation
├── README.md
└── requirements.txt
```

## 🔬 Statistical Methods

### Hypothesis Testing Framework

- **Null Hypothesis (H₀)**: No difference between control and treatment
- **Alternative Hypothesis (H₁)**: Treatment is better than control
- **Significance Level**: α = 0.05 (default)
- **Decision Rule**: 
  - p < 0.05 and lift > 0 → Ship feature
  - p < 0.05 and lift < 0 → Do not ship
  - p ≥ 0.05 → Continue experiment

### Metric Types

**Proportions** (Z-test):
- Click-Through Rate (CTR)
- Conversion Rate
- Bounce Rate

**Means** (t-test):
- Session Duration
- Revenue per User
- Page Views per Session

### CUPED (Controlled-experiment Using Pre-Experiment Data)

CUPED reduces variance by using pre-experiment baseline as a control covariate:

```
Y_adj = Y_post - θ × (X_pre - E[X_pre])
```

Where θ = Cov(Y_post, X_pre) / Var(X_pre)

**Benefits:**
- 20-50% variance reduction typical
- More powerful statistical tests
- Faster experiment decisions
- Smaller required sample sizes

## 📈 Example Output

### Dashboard Features

- **Data Validation Panel**: SRM checks, missing data alerts
- **Metric Comparison**: Side-by-side control vs treatment metrics
- **Statistical Results**: P-values, confidence intervals, lift
- **Decision Recommendation**: Ship / No Ship / Continue
- **Guardrail Monitoring**: Bounce rate, error rate, retention
- **Visualizations**: Distribution plots, time series, comparison charts

### Experiment Log

Each experiment logs:
- Experiment ID and timestamp
- Start/end dates
- Computed metrics (primary + guardrails)
- P-value and lift
- Statistical significance
- Final decision

## 🧪 Testing

Run example notebooks to verify installation:

```bash
# Start Jupyter
jupyter notebook

# Open notebooks in order:
# 1. 01_data_validation.ipynb
# 2. 02_metrics.ipynb
# 3. 03_hypothesis_testing.ipynb
```

## 📚 Key Concepts

### Sample Ratio Mismatch (SRM)

SRM occurs when the actual split differs from the intended split (e.g., 48/52 instead of 50/50). This platform prevents SRM through:
- Deterministic hash-based assignment
- Automatic SRM detection
- Alerts when SRM is detected

### Guardrail Metrics

Metrics monitored to ensure the experiment doesn't harm the product:
- **Bounce Rate** - Should not increase significantly
- **Error Rate** - Should remain stable
- **Retention** - D1/D7 retention should not drop

### Experiment Power

The platform helps ensure experiments have sufficient power by:
- Calculating required sample sizes
- Monitoring statistical significance
- Using CUPED to reduce variance

## 🎓 Use Cases

- **Product Feature Testing** - Test new homepage layouts, features
- **UI/UX Experiments** - Compare different designs
- **Algorithm Testing** - A/B test recommendation algorithms
- **Pricing Experiments** - Test different pricing strategies
- **Marketing Campaigns** - Test email subject lines, ad creatives

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional statistical tests (Bayesian methods, sequential testing)
- More metric types
- Enhanced visualizations
- Performance optimizations
- Documentation improvements

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- [Evan Miller's A/B Testing Guide](https://www.evansmiller.com/ab-testing/)
- [CUPED Paper](https://exp-platform.com/Documents/2013-02-CUPED-ImprovingSensitivityOfControlledExperiments.pdf)
- [Sample Ratio Mismatch (SRM) Guide](https://www.optimizely.com/optimization-glossary/sample-ratio-mismatch/)

## 📞 Support

For questions or issues, please open an issue on GitHub.

---

**Built with ❤️ for data-driven product development**
