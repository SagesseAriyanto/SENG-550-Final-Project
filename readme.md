# SENG 550: Group 9
**Topic 34:** Cloud Computing Resource Utilization and Workload Prediction

**Overview:** [Final Project.pdf](./Final%20Project.pdf)
<table>
<tr>
<td valign="top">

| Deliverable | Date | Details | File / Link |
| :--- | :--- | :--- | :--- |
| **Code ZIP** | Dec 1 | Working code | `Group_9_SENG550_CloudWorkloadPrediction_Demo.zip` |
| **Tech Demo** | Dec 2 | Live demo (ENA 305) | In-person |
| **Presentation** | Dec 4 | Slides & 20-min video | [PPT Slides](https://docs.google.com/presentation/d/1arG606yjptKayeS7pGjhPy4g503iShqIv5JrN72d7p4/edit?usp=sharing) (`Group_9_SENG550_CloudWorkloadPrediction_Presentation.pptx`) |
| **Project Report** | Dec 4 | IEEE paper (5+ pages) | [IEEE Report](https://docs.google.com/document/d/1qLtsaxhYRJ5ecovO7cJU7RBa70PG092YuCpt5o-N9RQ/edit?usp=sharing) (`Group_9_SENG550_CloudWorkloadPrediction_ProjectReport.pdf`) |

</td>
<td valign="top">

| Member | UCID |
| :--- | :--- |
| **Sagesse Ariyanto** | `30219629` |
| **Alisha Malik** | `30174405` |
| **Ahmed J. Tahmid** | `30175756` |
| **Bhavna Rikhi** | `30171786` |

</td>
</tr>
</table>

## Project Summary

### Dataset

We use Alibaba's [`cluster-trace-v2018`](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-v2018/trace_2018.md), which records how computers and jobs behave. Each CSV file contains a different kind of information:

| File | What it contains |
|---|---|
| `machine_meta.csv` | Details about each computer and its capacity |
| `machine_usage.csv` | How each computer uses its CPU, memory, and other resources over time |
| `container_meta.csv` | Details about each container and the resources it requests |
| `container_usage.csv` | How much of those resources each container uses |
| `batch_task.csv` | Batch jobs and the tasks they contain |
| `batch_instance.csv` | Records of each task run |

The CSV files don't include column names. Use Alibaba's [schema](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-v2018/schema.txt) to see what each column means.

### How the Project Works

1. **Store the data (Jawad & Alisha):** Keep the original files in Amazon S3.
2. **Prepare the data (Jawad & Alisha):** Use Spark to clean and combine the files, then save them in Parquet format.
3. **Analyze the data (Sagesse):** Look for workload patterns and predict resource usage with machine learning.
4. **Evaluate the results (Bhavna):** Compare processing time and prediction quality using different amounts of data and cluster sizes (use AWS EMR/AWS Glue).

**Project files:**

- `main.py` — runs the pipeline.
- `athena_client.py` — connects to Athena.
- `pipeline/` — data-processing scripts.
- `ml.ipynb` — machine-learning analysis.
- `results/` — generated reports.

## Setup
You need an authenticator app (Google Authenticator, Duo, etc.) added as an MFA device on your AWS account. Passkeys don't work with the CLI.

1. **Step 1: Install dependencies**

   **Mac**
   ```
   cd Group_9_SENG550_CloudWorkloadPrediction_Demo
   brew install awscli
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   **Windows**
   ```
   cd Group_9_SENG550_CloudWorkloadPrediction_Demo
   winget install -e --id Amazon.AWSCLI
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Step 2: Connect to AWS**

   Add your access key. Use `us-east-1` for the region and `json` for the output.
   ```
   aws configure
   ```
   Open the credentials file:

   **Mac**
   ```
   open -e ~/.aws/credentials
   ```
   **Windows**
   ```
   notepad $env:USERPROFILE\.aws\credentials
   ```
   Change it to (for both):
   ```
   [default-long-term]
   aws_access_key_id = YOUR_ACCESS_KEY_ID
   aws_secret_access_key = YOUR_SECRET_ACCESS_KEY
   aws_mfa_device = arn:aws:iam::247011206135:mfa/YOUR_DEVICE_NAME
   ```
   Make a `.env` file in the repository root:
   ```
   AWS_REGION=us-east-1
   ATHENA_DATABASE=seng550
   ATHENA_S3_STAGING=s3://seng550-cloud-traces/athena-results/
   ```

3. **Step 3: Sign in and run the pipeline**

   Your AWS session lasts 12 hours. Sign in with your authenticator code:
   ```
   aws-mfa
   ```
   Enter the current 6-digit code when prompted.

   Then run:

   **Mac**
   ```
   python3 main.py
   ```
   **Windows**
   ```
   python main.py
   ```

- **Sagesse Ariyanto (`30219629`)**
  - **Technical Contributions:**
    - **What:**
      - Implemented Linear Regression and XGBoost models to predict 5-minute future CPU and memory usage (`target_cpu_next` and `target_mem_next`).
      - Visualized model prediction performance using Matplotlib and generated evaluation comparison tables.
    - **Why:**
      - Forecast short-term resource demand from historical usage so organizations can predict peak hours and optimize costs.
    - **How:**
      - Queried `features_5min` (prepared by Jawad and Alisha) using Amazon Athena into a local DataFrame for 500 machines across 8 days, splitting into Days 0–5 (train) and Days 6–7 (test).
      - Engineered 4 new features to improve accuracy: `cpu_trend` and `mem_trend` (usage change vs. 5 minutes ago), `cpu_spike` (peak jump above average), and `cpu_share` (average CPU work per active container).
      - Paired Linear Regression (simple baseline) with XGBoost (decision tree that learns from past mistakes) to predict non-linear workload patterns, building on prior internship experience.
      - Evaluated both models using MAE (steady trends), RMSE (spike errors), and $R^2$ (overall prediction accuracy).
  - **Non-Technical Contributions:**
    - Created and organized the team GitHub repository.
    - Prepared the IEEE report and presentation templates.
    - Drafted the Abstract, Keywords, and Introduction with team placeholders.
* **Alisha Malik (`30174405`)**
  * **Technical Contributions:**
    * **What:**
      - Co-led Part 1 (the ELT pipeline) with Ahmed
      - Profiled and cleaned `machine_meta`, `container_meta` and `batch_task` in Amazon Athena (`clean_machine_meta`, `clean_container_meta`, `clean_batch_task`)
      - Designed and built the galaxy-schema warehouse: two dimension tables (`dim_machine`, `dim_time`) and two fact tables (`fact_container_allocation`, `fact_batch_task`)
      - Wrote the Athena client used by the pipeline and notebooks, and the main script that runs the pipeline
    * **Why:**
      - The raw trace has missing, invalid and inconsistent values that had to be found and fixed before analysis
      - A galaxy schema lets container allocations and batch tasks be analyzed on a shared time dimension
      - Transforming data in place with Athena (ELT) avoids moving large tables out of S3, and lets cleaning rules be changed and rerun without backfilling
    * **How:**
      - Profiled the three tables with SQL checks for missing values, duplicates, invalid ranges, status values and broken references, and saved the results as CSVs
      - Turned each issue found into an Athena `CREATE TABLE AS SELECT` cleaning rule that writes Parquet to S3
      - Verified the cleaning with before/after row count checks
      - Made each step drop its table and delete its S3 files before rebuilding, so the whole pipeline can be rerun safely
  * **Non-Technical Contributions:**
    * Wrote the data profiling and cleaning findings report used for the report's dataset and preprocessing section
* **Ahmed J. Tahmid (`30175756`)**
    * **What:** `
      - Helped split the project into 3 parts at the first meeting, and co-led Part 1 (the ELT pipeline) with Alisha
      - Set up the group's AWS environment
      - Set up Athena and defined the 4 raw tables from the trace schema
      - Cleaned the data and converted it to Parquet split by day (`curated_machine_usage`)
      - Averaged the readings into 1-, 5- and 15-minute tables `
      - Built the ML feature tables `features_1min`, `features_5min` and `features_15min` with lag features, rolling mean/std, hour of day, machine capacity, container-reserved resources, and next-window CPU/memory targets
    * **Why:**
      - Raw readings arrive at irregular intervals (~10–60 s) with gaps, so forecasting models need evenly spaced windows
      - The project topic requires evaluating scalability across monitoring intervals, hence the 1-, 5- and 15-minute versions
      - Keeping the pipeline in S3 + Athena (a serverless lakehouse) avoids the cost of running a database or cluster****
    * **How:**
      - ELT in Amazon Athena: raw CSVs loaded into S3, then transformed in place with SQL `CREATE TABLE AS SELECT` into Snappy-compressed Parquet
      - Joined machine capacity (machine_meta) and each container's latest reservation (container_meta) per machine
      - Verified every stage with row-count checks and a row-by-row spot-check of lag and target alignment
  * **Non-Technical Contributions:** 
   - Evaluated dataset options and chose the Alibaba cluster-trace-v2018
   - Managed the group's AWS account where I created IAM users for each teammate, fixed access and MFA issues and monitored costs with budget alerts
   - Co-wrote (with Alisha) the data storage and ETL parts of the IEEE report: abstract, introduction (challenges and objectives), Background and Theory, dataset characteristics and 5Vs analysis, ELT implementation, tools and reproducibility, limitations, and conclusions
    - Contributed to the IEEE references and the AWS setup notes for reproducibility
* **Bhavna Rikhi (`30171786`)**
  * **Technical Contributions:**
    * **What:**
      - Evaluated the prediction accuracy, processing throughput, and scalability of the ML models through three experiments, where the number of machines (Experiment 1), workload traces (Experiment 2), and monitoring intervals (Experiment 3) were increased.
      - Stored evaluation metrics into csv files, and visualized results from each experiment using Matplotlib.
    * **Why:**
      - To test whether the ETL pipeline and ML models continue to perform well as the cluster size, workload trace volume, and monitoring frequency increase.
    * **How:**
      - Used the same ML models and features from `ml.ipynb` to query `features_1min`, `features_5min `, and `features_15min` in three experiments
      - Experiment 1: The number of machines that are loaded from `features_5min` were gradually increased (50, 100, 250, 500, 1000, 2000) and the ML models (`Linear Regression` and `XGBoost`) were trained on days 0-5 and tested on days 6-7 for predicting CPU utilization and memory consumption. The `MAE`, `RMSE`, `R^2`, `query throughput (rows/sec)` for getting data from Athena, `training throughput (rows/sec)` for model training, and `prediction throughput (rows/sec)` for model predictions were determined and stored in `experiment1_results.csv`.
      - Experiment 2: The number of days of data the models are trained on (workload traces) are gradually increased (from 1 to 6 days of workload trace data). The data from `features_5min` was used and the models were tested on days 6-7 of data for predicting CPU utilization and memory consumption. The `MAE`, `RMSE`, `R^2`, `query throughput (rows/sec)` for getting data from Athena, `training throughput (rows/sec)` for model training, and `prediction throughput (rows/sec)` for model predictions were determined and stored in `experiment2_results.csv`.
      - Experiment 3: The monitoring interval for machine usage is increased from one reading per minute (`features_1min`) to one reading per 5 minutes (`features_5min`) and one reading per 15 minutes (`features_15min`). The ML models were trained to predict the CPU utilization and memory consumption for each interval's next window and were tested on days 6-7 of data. The `MAE`, `RMSE`, `R^2`, `query throughput (rows/sec)` for getting data from Athena, `training throughput (rows/sec)` for model training, and `prediction throughput (rows/sec)` for model predictions were determined and stored in `experiment3_results.csv`.
  * **Non-Technical Contributions:**
    - Discussed results of performance and scalability in the project report. 
