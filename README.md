# 🏭 Factory Monitoring System

### A Real-Time Factory Monitoring and Cost Analysis System Using Python, AWS, and Streamlit

---

## 📌 1. About the Project

The **Factory Monitoring System** is a Python-based project that helps monitor factory production, machine health, product quality, and operating costs.

In many factories, production data, machine problems, product defects, and operating costs are checked separately. This makes it difficult to understand what is happening on the factory floor.

This project brings all this information into one system.

It collects factory data, processes the data, sends it to cloud storage, and displays the results in an interactive dashboard.

The dashboard helps factory managers understand production performance, find machine problems, check product quality, and make better decisions to reduce costs.

**In simple words:**

This project helps factory managers understand:
- How much the factory produces.
- Which machines are working well.
- Which machines need attention.
- How many products have defects.
- How much money the factory spends.
- Where the factory can save money.

---

## 🎯 2. Problem Statement

Factories face several common problems:

1. **Production Tracking:** It is difficult to track production output from different machines and production lines.
2. **Machine Problems:** Machine downtime and maintenance problems can reduce production.
3. **Product Quality:** Defects can increase production costs and waste materials.
4. **Operating Costs:** Material, labor, and other costs are not always easy to track for each production run.
5. **Decision Making:** Managers may not have all the important information in one place.

### My Solution

I developed a Factory Monitoring System that collects and processes factory data automatically.

It shows important production, quality, machine health, and cost information in one dashboard.

This helps managers find problems early and take action.

---

## 💡 3. Main Goals of the Project

The main goals are:

- Monitor production from multiple factory lines.
- Track machine performance and downtime.
- Monitor product defects and quality.
- Calculate production costs for each shift.
- Identify machines that need maintenance.
- Store factory data in AWS DynamoDB.
- Display important information using a Streamlit dashboard.
- Help managers understand possible cost savings.

---

## ⚙️ 4. How Does the System Work?

The system follows a simple data flow.

```text
       Factory Data Generator
       (Live Production Data)
                  |
                  ▼
       Python Data Processing
       (Cleaning and Cost Calculation)
                  |
                  ▼
          AWS Dispatcher
          (API Gateway)
                  |
                  ▼
          AWS Lambda
          (Data Processing)
                  |
                  ▼
         Amazon DynamoDB
          (Cloud Storage)
                  |
                  ▼
        Streamlit Dashboard
          (Data Visualization)
                  |
                  ▼
       Factory Performance Analysis
```

### Step-by-Step Workflow

**Step 1: Generate Factory Data**

The Python data generator creates sample factory data.

It generates:
- Production details.
- Machine information.
- Product defect records.
- Machine downtime.
- Daily operating costs.

**Step 2: Process the Data**

The preprocessing module cleans the generated data.

It also calculates production costs and checks machine health.

For example:
- Negative downtime values are corrected.
- Defect counts are limited to the total number of units produced.
- Daily operating costs are divided across production shifts based on production volume.

**Step 3: Send Data to AWS**

The AWS dispatcher sends the processed data to an API Gateway endpoint.

**Step 4: Process Data Using AWS Lambda**

AWS Lambda receives the data and sends the records to the database layer.

**Step 5: Store Data in DynamoDB**

Amazon DynamoDB stores factory information in four tables:

- FactoryMachines
- FactoryProduction
- FactoryDefects
- FactoryCosts

**Step 6: Display Data in the Dashboard**

The Streamlit dashboard displays the factory information using KPI cards, charts, and machine status cards.

Managers can select production lines and view their performance.

**Note:** The project currently supports local mock mode for testing and demonstration. Real AWS cloud deployment is an optional next step.

---

## 🏭 5. Factory Setup

The system currently monitors three production lines and five machines.

### Production Lines

| Production Line | Description |
|---|---|
| Power-Transformer-Line | Power transformer production |
| Distribution-Transformer-Line | Distribution transformer production |
| Switchgear-Line | Switchgear production |

### Machines

| Machine ID | Machine Name | Production Line |
|---|---|---|
| M01 | Core Winding Station 1 | Power-Transformer-Line |
| M02 | Tank Fabrication & Welding 1 | Power-Transformer-Line |
| M03 | Vacuum Drying & Oil Impregnation 1 | Distribution-Transformer-Line |
| M04 | Vacuum Interrupter Assembly 1 | Switchgear-Line |
| M05 | High-Voltage Test Bench 1 | Switchgear-Line |

**Special Case:** M03 is configured as a crisis outlier to demonstrate how the system identifies machines with poor performance.

---

## 📊 6. Main Features

### 1. Production Monitoring

- Tracks the total number of products produced.
- Shows production performance.
- Supports multiple production lines.
- Records production details for each shift.

### 2. Machine Health Monitoring

The system checks machine health using different conditions.

| Machine Condition | Status |
|---|---|
| Normal machine operation | 🟢 NORMAL |
| Machine needs attention | 🟡 ATTENTION NEEDED |
| Serious machine problem | 🔴 CRITICAL |

The system checks:
- Maintenance overdue by more than 180 days.
- Defect rate above 5%.
- Downtime above 30 minutes.

These conditions help identify machines that may need attention.

### 3. Product Quality Monitoring

- Tracks the number of defective products.
- Calculates the defect rate.
- Records defect types and severity.
- Helps identify quality problems.

### 4. Production Cost Calculation

The system calculates the operating cost for each production shift.

Daily production costs include:

- Material cost.
- Labor cost.
- Overhead cost.

To avoid counting the same daily cost multiple times, the system divides the cost based on each shift's share of daily production.

**Cost Allocation Formula:**

Allocation Ratio:

`Shift Production Units / Total Daily Production Units`

Allocated Shift Cost:

`Daily Line Cost × Allocation Ratio`

This gives each shift its fair share of the daily operating cost.

### 5. Executive Dashboard

The dashboard provides four main KPI cards:

| KPI | What It Shows |
|---|---|
| Total Output | Total products produced |
| Defect Rate | Percentage of defective products |
| Downtime Hours | Total machine downtime |
| Unit Cost | Average production cost per unit |

The dashboard also contains three analytics sections:

- Production Volume Output
- Quality & Defect Breakdown
- Operating Cost Breakdown

Users can filter the dashboard by production line.

### 6. What-If Cost Saving Simulator

This feature helps managers understand how operational improvements can reduce factory costs.

For example:
- What happens if the defect rate is reduced?
- What happens if material costs are reduced?

The simulator estimates possible yearly savings based on the selected improvements.

It helps managers compare different improvement plans before making decisions.

---

## 🛠️ 7. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data processing |
| Streamlit | Interactive dashboard |
| Plotly | Charts and graphs |
| AWS Lambda | Serverless data handling |
| Amazon API Gateway | Data transfer to AWS |
| Amazon DynamoDB | Cloud database |
| Boto3 | AWS communication |
| Pytest | Automated testing |
| Git & GitHub | Version control |
| GitHub Actions | Automated testing and deployment workflow |

---

## 📁 8. Project Folder Structure

```text
factory-monitoring-system/
│
├── aws/
│   ├── send_to_aws.py
│   └── lambda_function.py
│
├── dashboard/
│   ├── app.py
│   └── charts.py
│
├── database/
│   └── dynamodb.py
│
├── generator/
│   └── data_generator.py
│
├── preprocessing/
│   └── preprocess.py
│
├── tests/
│   └── test_*.py
│
├── .github/
│   └── workflows/
│       └── pipeline_cicd.yml
│
├── config.py
├── main.py
├── requirements.txt
├── PRESENTATION_GUIDE.md
└── README.md
```

### Folder Explanation

| Folder / File | Purpose |
|---|---|
| `generator/` | Creates sample factory data |
| `preprocessing/` | Cleans data and calculates costs |
| `aws/` | Sends data to AWS and handles incoming data |
| `database/` | Manages DynamoDB operations |
| `dashboard/` | Displays factory information |
| `tests/` | Contains automated tests |
| `.github/workflows/` | Runs the CI/CD pipeline |
| `config.py` | Stores project settings |
| `main.py` | Main program to run the system |
| `requirements.txt` | Lists required Python packages |

---

## 🚀 9. How to Install and Run the Project

Follow these steps to run the project on your computer.

### Step 1: Clone the GitHub Repository

```bash
git clone <your-github-repository-url>
```

Move into the project folder:

```bash
cd factory-monitoring-system
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it.

**Windows:**

```bash
venv\Scripts\activate
```

**Mac / Linux:**

```bash
source venv/bin/activate
```

### Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 4: Run the Unit Tests

```bash
pytest tests/ -v
```

The project currently has 12 automated unit tests.

**Current test result: 12/12 tests passed.**

### Step 5: Run the Factory Monitoring System

The project supports three execution modes.

**Option 1: Live Data Streaming**

```bash
python main.py --mode stream --interval 2
```

This generates factory data continuously with a 2-second interval.

**Option 2: Batch Data Generation**

```bash
python main.py --mode batch --days 7
```

This generates factory data for 7 days.

**Option 3: Single Data Generation**

```bash
python main.py --mode single
```

This runs one data generation cycle.

---

## 📈 10. How to Open the Dashboard

After generating the factory data, open another terminal in the project folder.

Run:

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your web browser.

You can use it to:

1. View total production.
2. Check defect percentages.
3. Monitor machine downtime.
4. View production costs.
5. Select different production lines.
6. Check machine health status.
7. Use the cost-saving simulator.

**Important:** Keep the data generator running while using live streaming mode. The dashboard needs available data from the configured storage source.

---

## ☁️ 11. AWS Cloud Deployment

The project is designed to support AWS cloud services.

The AWS architecture uses the following services:

| AWS Service | Purpose |
|---|---|
| API Gateway | Receives factory data |
| AWS Lambda | Handles incoming data |
| Amazon DynamoDB | Stores factory records |

### Steps to Deploy on AWS

1. Create the four DynamoDB tables:
   - FactoryMachines
   - FactoryProduction
   - FactoryDefects
   - FactoryCosts

2. Create an AWS Lambda function named:

   `FactoryMonitoringHandler`

3. Give the Lambda function the required DynamoDB permissions.

4. Create an API Gateway REST API named:

   `FactoryTelemetryAPI`

5. Create a POST endpoint:

   `/telemetry`

6. Connect the API Gateway endpoint to the Lambda function.

7. Deploy the API and copy its endpoint URL.

8. Update the AWS settings in `config.py`.

```python
USE_LOCAL_MOCK = False

API_GATEWAY_URL = "YOUR_API_GATEWAY_URL"
```

9. Configure AWS credentials securely using environment variables or an IAM role.

10. Send factory data to the real AWS cloud environment.

**Note:** AWS cloud deployment is not yet completed. The current project is configured for local mock mode. AWS deployment is the next planned phase.

---

## 🔄 12. Testing and CI/CD

The project includes automated testing using Pytest and GitHub Actions.

### Unit Testing

Currently, there are 12 automated tests covering:

- Factory data generation.
- Data cleaning.
- Cost allocation.
- AWS Lambda data handling.

Run the tests using:

```bash
pytest tests/ -v
```

### GitHub Actions

The project includes a GitHub Actions workflow.

It is designed to:
- Run automated tests when code is pushed.
- Check whether the main functions work correctly.
- Package the AWS Lambda code.

The AWS deployment step requires the correct AWS configuration and GitHub secrets. A successful test and packaging workflow does not by itself mean that the Lambda function has been deployed.

---

## 🔮 13. Future Improvements

The following improvements can be added in the future:

- Connect real factory machines using IoT sensors.
- Collect live production data from industrial equipment.
- Deploy the complete system to AWS.
- Add automatic alerts for machine failures.
- Add machine maintenance history.
- Improve production forecasting.
- Add user login and access control.
- Host the Streamlit dashboard online.
- Add more production lines and machines.

---

## 🏁 14. Conclusion

The Factory Monitoring System is designed to bring factory production, machine health, product quality, and operating costs into one place.

It uses Python to generate and process factory data, AWS services for cloud data handling and storage, and Streamlit to display the results in an easy-to-understand dashboard.

The system helps managers find production problems, identify machines that need attention, understand product defects, and estimate possible cost savings.

**The main idea of this project is simple:**

Make factory information easy to understand so that managers can find problems early, reduce unnecessary costs, and improve factory performance.

---
## 👨‍💻 Author

**Developed by: GitHub User**

- GitHub Profile: [@smiley645](https://github.com/smiley645)
- Project: Factory Monitoring System

Thank you for visiting my project! Feel free to explore the repository.

---
