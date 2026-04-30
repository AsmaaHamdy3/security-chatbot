<<<<<<< HEAD
# CISC 886 – Cloud Computing Project
## Cybersecurity Q&A Fine-Tuned LLM on AWS
**Student NetID:** 20596351  
**Course:** CISC 886 – Cloud Computing  
**Institution:** School of Computing, Queen's University, Kingston, Canada

---

## Project Overview

This project builds a complete end-to-end cloud-based cybersecurity chat assistant on AWS. It covers infrastructure provisioning (VPC, EMR), data preprocessing with PySpark, LLM fine-tuning, EC2 deployment with llama.cpp, and a live Gradio web interface.

**Model used:** Qwen2.5-1.5B-Instruct (fine-tuned, Q4_K_M GGUF)  
**Dataset:** cybersecurity-qa-v1  
**AWS Region:** eu-west-1 (Europe – Ireland)

---

## Prerequisites

Before replicating this project, make sure you have the following:

- AWS Account with access to EMR, EC2, S3, and VPC services
- AWS CLI installed and configured (`aws configure`)
- Python 3.10+
- Git
- SSH key pair named `Project` (or update commands with your own key name)
- Basic familiarity with Linux terminal commands

---

## Cost Summary

| AWS Service | Usage | Approximate Cost |
|-------------|-------|-----------------|
| Amazon S3 | Input dataset + output parquet files + model storage | ~$0.50 |
| Amazon EMR | 1x m5.xlarge primary node (~1.5 hrs) | ~$0.80 |
| Amazon EC2 | 1x instance for LLM serving | ~$1.00–$3.00/day |
| VPC & Networking | VPC, Subnet, Internet Gateway, Route Table | $0.00 |
| **Total (approximate)** | | **~$2–5** |

> **Important:** Always terminate EMR clusters immediately after use to avoid unnecessary charges. EC2 instance should be stopped when not in use.

---

## Repository Structure

```
cisc886-project/
├── README.md                             # This file
├── preprocess.py                         # PySpark preprocessing script (Section 4)
└── cybersecurity_finetuning.ipynb        # Fine-tuning notebook (Section 5)
```

---

## Replication Steps

### Section 2 – VPC & Networking

1. Log in to the AWS Console and navigate to **VPC**.
2. Click **Create VPC** and select **VPC and more**.
3. Set the following:
   - **Name tag:** `20596351-vpc`
   - **IPv4 CIDR block:** `10.0.0.0/16`
   - **Number of Availability Zones:** 1
   - **Number of public subnets:** 1
   - **Number of private subnets:** 0
   - **NAT gateways:** None
   - **VPC endpoints:** None
4. Click **Create VPC**.

**Create Security Group:**

5. Go to **Security Groups** → **Create security group**.
6. Set:
   - **Name:** `20596351-sg`
   - **Description:** Allow SSH, Web UI, and API access
   - **VPC:** Select `20596351-vpc`
7. Add the following **Inbound Rules**:

| Type | Protocol | Port | Source | Purpose |
|------|----------|------|--------|---------|
| SSH | TCP | 22 | 0.0.0.0/0 | Remote terminal access |
| Custom TCP | TCP | 7860 | 0.0.0.0/0 | Gradio Web Interface |
| Custom TCP | TCP | 8000 | 0.0.0.0/0 | llama.cpp API server |

8. Click **Create security group**.

---

### Section 4 – Data Preprocessing with EMR + PySpark

**Step 1: Upload dataset to S3**

```bash
aws s3 cp cybersecurity-qa-v1.csv s3://20596351-cloud-project/input/cybersecurity-qa-v1.csv
```

**Step 2: Create EMR Cluster**

1. Go to **Amazon EMR** → **Create cluster**.
2. Set:
   - **Name:** `20596351-emr-cluster`
   - **EMR Release:** `emr-7.13.0`
   - **Application bundle:** Spark Interactive
   - **Instance type (Primary):** `m5.xlarge`
   - **VPC:** `20596351-vpc`
   - **Subnet:** `20596351-subnet-public1-eu-west-1a`
   - **EC2 key pair:** Project
   - **Service role:** `AmazonEMR-ServiceRole-...`
   - **EC2 instance profile:** `EMR_EC2_DefaultRole`
3. Click **Create cluster** and wait for status: **Waiting**.

**Step 3: Submit PySpark Job**

```bash
aws emr add-steps \
  --cluster-id YOUR_CLUSTER_ID \
  --steps Type=Spark,Name="Preprocess",ActionOnFailure=CONTINUE,\
Args=[--deploy-mode,cluster,--master,yarn,\
s3://20596351-cloud-project/scripts/preprocess.py]
```

Or upload `preprocess.py` to S3 first:

```bash
aws s3 cp preprocess.py s3://20596351-cloud-project/scripts/preprocess.py
```

**Step 4: Verify Output in S3**

After the job completes, verify output files:

```bash
aws s3 ls s3://20596351-cloud-project/output/cleaned_data/
```

You should see: `_SUCCESS`, `part-00000-....snappy.parquet`, `part-00001-....snappy.parquet`

**Step 5: Terminate EMR Cluster**

```bash
aws emr terminate-clusters --cluster-ids YOUR_CLUSTER_ID
```

Wait until cluster status shows **Terminated** in the EMR console.

---

### Section 5 – Model Fine-Tuning

1. Open `cybersecurity_finetuning.ipynb` in Google Colab or a local Jupyter environment with GPU.
2. Install dependencies:

```bash
pip install unsloth transformers datasets trl peft
```

3. Run all cells in order. The notebook covers:
   - Loading the Qwen2.5-1.5B-Instruct base model via Unsloth
   - Loading and formatting the cybersecurity Q&A dataset
   - LoRA fine-tuning with the hyperparameters below
   - Saving the model in GGUF format (Q4_K_M quantization)

**Hyperparameters:**

| Parameter | Value |
|-----------|-------|
| Learning rate | 2e-4 |
| Batch size | 2 |
| Gradient accumulation steps | 4 |
| Epochs | 3 |
| LoRA rank (r) | 16 |
| LoRA alpha | 16 |
| Max sequence length | 2048 |
| Optimizer | adamw_8bit |
| LR scheduler | linear |

4. Upload the exported GGUF model to S3:

```bash
aws s3 cp qwen2.5-1.5b-instruct.Q4_K_M.gguf \
  s3://20596351-cloud-project/model/qwen2.5-1.5b-instruct.Q4_K_M.gguf
```

---

### Section 6 – Model Deployment on EC2

**Step 1: Connect to your EC2 instance**

```bash
ssh -i "Project.pem" ubuntu@YOUR_EC2_PUBLIC_DNS
```

Or use EC2 Instance Connect from the AWS Console.

**Step 2: Install dependencies**

```bash
sudo apt update
sudo apt install python3-pip build-essential unzip jq -y
```

```bash
python3 -m pip install llama-cpp-python[server] gradio
```

**Step 3: Install AWS CLI and download model**

```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip -q awscliv2.zip
sudo ./aws/install

aws s3 cp s3://20596351-cloud-project/model/qwen2.5-1.5b-instruct.Q4_K_M.gguf \
  /home/ubuntu/qwen2.5-1.5b-instruct.Q4_K_M.gguf
```

Wait for download to reach 100%.

**Step 4: Start the API server**

```bash
python3 -m llama_cpp.server \
  --model /home/ubuntu/qwen2.5-1.5b-instruct.Q4_K_M.gguf \
  --host 0.0.0.0 \
  --port 8000
```

**Step 5: Test the API (in a new terminal)**

```bash
curl -s -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "What is Phishing?"}]}' | jq
```

---

### Section 7 – Web Interface (Gradio)

**Step 1: Create the app file**

```bash
nano /home/ubuntu/app.py
```

Paste the following code:

```python
import gradio as gr
import requests

def chat(message, history):
    payload = {
        "messages": [{"role": "user", "content": message}]
    }
    response = requests.post(
        "http://localhost:8000/v1/chat/completions",
        json=payload
    )
    return response.json()["choices"][0]["message"]["content"]

gr.ChatInterface(
    fn=chat,
    title="Cybersecurity AI - 20596351",
    description="Powered by Qwen2.5-1.5B-Instruct (fine-tuned, Q4_K_M GGUF)"
).launch(server_name="0.0.0.0", server_port=7860)
```

**Step 2: Run the interface**

```bash
python3 /home/ubuntu/app.py
```

Access the interface in your browser at:
```
http://YOUR_EC2_PUBLIC_IP:7860
```

**Step 3: Auto-start on server reboot (optional)**

```bash
# Create a systemd service
sudo nano /etc/systemd/system/gradio-app.service
```

Paste:

```ini
[Unit]
Description=Gradio Cybersecurity Chat App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu
ExecStart=/usr/bin/python3 /home/ubuntu/app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then enable:

```bash
sudo systemctl daemon-reload
sudo systemctl enable gradio-app
sudo systemctl start gradio-app
```

---

## Notes

- All AWS resources are prefixed with NetID `20596351` as required by course policy.
- The EMR cluster was terminated after the preprocessing job completed (as shown in the Terminated screenshot).
- The llama.cpp server runs on port 8000 and Gradio runs on port 7860, both opened in the security group.
- No AWS credentials or `.pem` key files are included in this repository.
=======
# security-chatbot
>>>>>>> 9c42a3f8c534b66a53fb47563f1c50a141551326
