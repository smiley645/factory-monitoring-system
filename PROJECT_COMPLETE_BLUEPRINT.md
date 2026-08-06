# Factory Monitoring System — Master Project Blueprint & Execution Roadmap

This document provides a comprehensive detail of everything built so far in the **Factory Monitoring System** (`factory-monitoring-system`) and outlines step-by-step instructions on **what to do from now onwards** according to the master architecture flow.

---

## 🏗️ Master Architecture Flow

```text
Live Telemetry Stream (generator/data_generator.py)
                    │
                    ▼
      Python Preprocessing & Cost Allocation (preprocessing/preprocess.py)
                    │
                    ▼
     AWS Dispatcher Bridge (aws/send_to_aws.py -> API Gateway)
                    │
                    ▼
     AWS Lambda Serverless Handler (aws/lambda_function.py)
                    │
                    ▼
      Amazon DynamoDB NoSQL Cloud Storage (database/dynamodb.py)
                    │
                    ▼
   Streamlit Executive Dashboard (dashboard/app.py & charts.py)
```

---

## 📋 PART 1: Detailed Breakdown of What Has Been Built

### 1. Project Configuration & Metadata (`config.py`)
- **Production Lines**:
  - `Power-Transformer-Line`
  - `Distribution-Transformer-Line`
  - `Switchgear-Line`
- **Master Machines (`M01` to `M05`)**:
  - `M01`: `Core Winding Station 1` (`Power-Transformer-Line`)
  - `M02`: `Tank Fabrication & Welding 1` (`Power-Transformer-Line`)
  - `M03`: `Vacuum Drying & Oil Impregnation 1` (`Distribution-Transformer-Line` - Crisis Outlier)
  - `M04`: `Vacuum Interrupter Assembly 1` (`Switchgear-Line`)
  - `M05`: `High-Voltage Test Bench 1` (`Switchgear-Line`)
- **Cloud Settings**: `AWS_REGION = "us-east-1"`, `DYNAMODB_TABLE_PREFIX = "Factory"`, `USE_LOCAL_MOCK = True`.

### 2. Telemetry Data Generator (`generator/data_generator.py`)
- Generates shift-level production runs (`production_id`, `timestamp`, `date`, `shift`, `line_id`, `machine_id`, `product_code`, `units_produced`, `defect_count`, `downtime_minutes`, `operator_id`).
- Generates defect quality inspection logs (`check_id`, `defect_type`, `severity`, `inspector_id`).
- Generates daily line operating costs (`material_cost`, `labor_cost`, `overhead_cost`).

### 3. Preprocessing & Cost Allocation Engine (`preprocessing/preprocess.py`)
- **Data Cleaning & Bounds**: Clamps $0 \le \text{defect\_count} \le \text{units\_produced}$ and downtime $\ge 0$.
- **Cost Allocation Model (Prevents BI Double-Counting)**:
  $$\text{Allocation Ratio} = \frac{\text{Shift Run Units Produced}}{\text{Line Daily Total Units Produced}}$$
  $$\text{Allocated Shift Cost} = \text{Daily Line Cost} \times \text{Allocation Ratio}$$
- **Dynamic Machine Health Evaluator**: Automatically triggers status badges (`NORMAL 🟢`, `ATTENTION NEEDED 🟡`, `CRITICAL 🔴`) for overdue maintenance ($>180$ days), high defect rates ($>5.0\%$), and downtime spikes ($>30$ mins).

### 4. AWS Serverless & Cloud Storage (`aws/` & `database/dynamodb.py`)
- `aws/send_to_aws.py`: HTTP POST dispatcher to AWS API Gateway URL.
- `aws/lambda_function.py`: AWS Lambda handler ingesting payloads and saving records.
- `database/dynamodb.py`: DAO interface managing 4 DynamoDB tables (`FactoryMachines`, `FactoryProduction`, `FactoryDefects`, `FactoryCosts`).

### 5. Streamlit Executive Command Center (`dashboard/app.py` & `dashboard/charts.py`)
- **4 Glassmorphic KPI Cards**: Total Output, Defect Rate %, Downtime Hours, and Unit Cost Efficiency ($/unit).
- **Line-Filtered Equipment Status Cards**: `M01` to `M05` cards filtering dynamically by line selection with white/cyan text styling.
- **3 Interactive Analytics Tabs**: Production Volume Output, Quality & Defect Breakdown, and Operating Cost Breakdown.
- **⚡ Executive Decision Support System (What-If Simulator)**: Models operational improvements (defect targets, material negotiations) to calculate annual dollar savings.

### 6. Pipeline Driver CLI (`main.py`)
- Command line interface supporting `--mode stream --interval 2`, `--mode batch --days 7`, and `--mode single`.

### 7. Automated CI/CD & Testing (`.github/workflows/pipeline_cicd.yml` & `tests/`)
- `tests/`: 12 automated unit tests covering data generation, cleaning, cost allocation, and Lambda handlers (`12/12 PASSED`).
- `.github/workflows/pipeline_cicd.yml`: GitHub Actions pipeline for automated pytest runs and Lambda zip packaging.

---

## 🗺️ PART 2: Roadmap & Step-by-Step Instructions (From Now Onwards)

### 🟢 Phase A: Local Execution & Demonstration (Current Stage)
You can run and showcase the full native system locally right now:

1. **Verify All Unit Tests**:
   ```bash
   pytest tests/ -v
   ```
2. **Start Live Telemetry Streaming Simulator**:
   ```bash
   python main.py --mode stream --interval 2
   ```
3. **Launch Executive Dashboard**:
   ```bash
   streamlit run dashboard/app.py
   ```

---

### 🔵 Phase B: Deploying to Real AWS Cloud Services (Production Cloud Setup)

When you are ready to connect to actual AWS cloud infrastructure:

#### **Step 1: Create DynamoDB Tables in AWS Console / CLI**
Run the following AWS CLI commands to create your 4 DynamoDB tables in `us-east-1`:
```bash
aws dynamodb create-table \
    --table-name FactoryMachines \
    --attribute-definitions AttributeName=machine_id,AttributeType=N \
    --key-schema AttributeName=machine_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST

aws dynamodb create-table \
    --table-name FactoryProduction \
    --attribute-definitions AttributeName=production_id,AttributeType=S AttributeName=timestamp,AttributeType=S \
    --key-schema AttributeName=production_id,KeyType=HASH AttributeName=timestamp,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST

aws dynamodb create-table \
    --table-name FactoryDefects \
    --attribute-definitions AttributeName=check_id,AttributeType=S AttributeName=timestamp,AttributeType=S \
    --key-schema AttributeName=check_id,KeyType=HASH AttributeName=timestamp,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST

aws dynamodb create-table \
    --table-name FactoryCosts \
    --attribute-definitions AttributeName=line_id,AttributeType=S AttributeName=date,AttributeType=S \
    --key-schema AttributeName=line_id,KeyType=HASH AttributeName=date,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST
```

#### **Step 2: Create AWS Lambda Function**
1. In the AWS Lambda Console, create a new function named `FactoryMonitoringHandler` (Python 3.11).
2. Attach an IAM Role with `AmazonDynamoDBFullAccess` permissions.

#### **Step 3: Create AWS API Gateway Endpoint**
1. In AWS API Gateway, create a REST API named `FactoryTelemetryAPI`.
2. Add a `POST /telemetry` route and integrate it with `FactoryMonitoringHandler` Lambda.
3. Deploy API to stage `prod` and copy the Invoke URL (e.g. `https://xyz.execute-api.us-east-1.amazonaws.com/prod/telemetry`).

#### **Step 4: Connect Cloud Configuration in `config.py`**
In `config.py`, change:
```python
USE_LOCAL_MOCK = False
API_GATEWAY_URL = "https://xyz.execute-api.us-east-1.amazonaws.com/prod/telemetry"
```

#### **Step 5: Add GitHub Secrets for Automated Deployment**
In your GitHub repository settings (`Settings -> Secrets and variables -> Actions`), add:
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_REGION` (`us-east-1`)

Now every time you git push, GitHub Actions will test your code and automatically deploy the updated Lambda handler to AWS!

---

### 🟣 Phase C: Hosting the Streamlit Dashboard Live

To host your dashboard online so anyone can view it via URL:
1. **Free Hosting via Streamlit Community Cloud**:
   - Push your repository to GitHub.
   - Go to [share.streamlit.io](https://share.streamlit.io), connect your GitHub account, and select `dashboard/app.py` as the main file path.
   - Click **Deploy** to get a public URL for your dashboard.
2. **Enterprise Hosting via AWS EC2 / ECS**:
   - Launch an AWS EC2 instance (Ubuntu 22.04).
   - Clone your repo, install requirements, and run `streamlit run dashboard/app.py --server.port 8501`.

---

## 📌 Summary Checklist

- [x] Data Ingestion Simulator (`generator/data_generator.py`)
- [x] Preprocessing & Cost Allocation Engine (`preprocessing/preprocess.py`)
- [x] AWS Lambda Handler & Dispatcher (`aws/`)
- [x] DynamoDB Client Layer (`database/dynamodb.py`)
- [x] Executive Streamlit Dashboard UI (`dashboard/app.py`)
- [x] Transparent Plotly Charts (`dashboard/charts.py`)
- [x] CLI Execution Driver (`main.py`)
- [x] 12 Automated Unit Tests (`tests/`)
- [x] GitHub Actions CI/CD Pipeline (`.github/workflows/pipeline_cicd.yml`)
- [x] Interview Presentation Guide (`PRESENTATION_GUIDE.md`)
- [ ] Deploy Live to AWS Cloud (Optional Phase B when ready)
