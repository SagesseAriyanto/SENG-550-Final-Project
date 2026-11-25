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
- **Dataset ([Alibaba `cluster-trace-v2018`](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-v2018/trace_2018.md) | [Schema](https://github.com/alibaba/clusterdata/blob/master/cluster-trace-v2018/schema.txt)):** 8 days of production telemetry across ~4,000 machines running mixed online services and batch jobs, using four core tables: `machine_meta.csv` (capacity), `machine_usage.csv` (CPU/memory utilization), `container_meta.csv` (resource allocation), and `batch_task.csv` (task execution times).
- **1. Ingestion & Raw Storage (Amazon S3):** Upload raw headerless CSVs to `s3://seng550-alibaba-trace/raw/` and apply table definitions from `schema.txt`.
- **2. Distributed ETL & Feature Engineering (Spark / Athena):**
  - *Clean:* Filter invalid sensor anomalies (`< 0` or `> 100`, catching `-1` and `101`) and null timestamps.
  - *Transform & Join:* Compute `task_duration = end_time - start_time`, join utilization with machine metadata, and aggregate into 1-, 5-, and 15-minute windows with lag features (`cpu_t-1`, `cpu_t-2`, `mem_t-1`).
  - *Load:* Write curated tables back to `s3://seng550-alibaba-trace/curated/` in Apache Parquet format and measure CSV vs. Parquet storage compression.
- **3. Machine Learning & Pattern Discovery (Spark MLlib / Python):**
  - *Clustering:* Run **K-Means** on CPU, memory, and task density to identify workload archetypes (e.g., Idle/Over-provisioned, CPU-Intensive Batch, Memory-Heavy Online Service, Balanced).
  - *Forecasting:* Train **Linear Regression** (baseline), **Random Forest**, and **Gradient-Boosted Trees (GBT)** to predict $t+1$ CPU and memory demand.
- **4. Scalability & Performance Benchmarking:**
  - *Horizontal Scaling:* Compare execution time, speedup, and throughput (rows/sec, MB/sec) across 1-, 2-, and 4-worker clusters.
  - *Data Volume Scaling:* Evaluate runtime and throughput across 1-, 4-, and 8-day trace subsets.
  - *Monitoring Intervals:* Benchmark prediction accuracy ($\text{RMSE}$, $\text{MAE}$, $R^2$) and processing latency across 10-second, 1-minute, and 5-minute intervals.

## Setup
You need an authenticator app (Google Authenticator, Duo, etc.) added as an MFA device on your AWS account. Passkeys don't work with the CLI.

1. **Step 1: Install dependencies**

   **Mac**
   ```
   brew install awscli
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   **Windows**
   ```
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
   Make a `.env` file in the project root:
   ```
   AWS_REGION=us-east-1
   ATHENA_DATABASE=seng550
   ATHENA_S3_STAGING=s3://seng550-cloud-traces/athena-results/
   ```

3. **Step 3: Run the pipeline**

   Log in first. It lasts 12 hours.
   ```
   aws-mfa
   ```
   Then run:

   **Mac**
   ```
   python3 main.py
   ```
   **Windows**
   ```
   python main.py
   ```

## Individual Contributions
* **Sagesse Ariyanto (`30219629`)**
  * **Technical Contributions:**
    * **What:** `None yet.`
    * **Why:** `N/A`
    * **How:** `N/A`
  * **Non-Technical Contributions:**
    * Created the GitHub repository.
    * Prepared the presentation and IEEE report templates.
* **Alisha Malik (`30174405`)**
  * **Technical Contributions:**
    * **What:** `Placeholder`
    * **Why:** `Placeholder`
    * **How:** `Placeholder`
  * **Non-Technical Contributions:** `Placeholder`
* **Ahmed J. Tahmid (`30175756`)**
    * **What:** ` - Evaluated dataset options and chose the Alibaba cluster-trace-v2018
      - Helped split the project into 3 parts at the first meeting, and co-led Part 1 (the ELT pipeline) with Alisha
      - Set up the group's AWS environment
      - Set up Athena and defined the 4 raw tables from the trace schema
      - Cleaned the data and converted it to Parquet split by day (`curated_machine_usage`)
      - Averaged the readings into 1-, 5- and 15-minute tables `
  * **Non-Technical Contributions:** `Placeholder`
* **Bhavna Rikhi (`30171786`)**
  * **Technical Contributions:**
    * **What:** `Placeholder`
    * **Why:** `Placeholder`
    * **How:** `Placeholder`
  * **Non-Technical Contributions:** `Placeholder`
