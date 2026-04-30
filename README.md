# CISC 886 – Cloud Computing Project

## Cybersecurity Q&A Fine-Tuned LLM on AWS

**Student NetID:** 20596351
**Course:** CISC 886 – Cloud Computing
**Institution:** School of Computing, Queen's University, Kingston, Canada

---

## Project Overview

This project presents a complete end-to-end cloud-based cybersecurity chatbot deployed on AWS. The system integrates big data processing, distributed computing, and large language model fine-tuning to deliver an intelligent conversational assistant specialized in cybersecurity.

The pipeline includes data storage on S3, preprocessing using Apache Spark on EMR, model fine-tuning, and deployment on EC2 with a live web interface using Gradio.

**Model used:** Qwen2.5-1.5B-Instruct (fine-tuned, Q4_K_M GGUF)
**Dataset:** cybersecurity-qa-v1
**AWS Region:** eu-west-1 (Europe – Ireland)

---

## Architecture

The system follows a cloud-based ML pipeline:

```
Dataset → Amazon S3 → EMR (Apache Spark) → Fine-Tuning → Model Storage (S3) → EC2 Deployment → Gradio Chat Interface
```

---

## Repository Structure

```
security-chatbot/
├── README.md
├── preprocessing/
│   └── preprocess.py
├── training/
│   └── finetuning.ipynb
├── app/
│   └── app.py
├── requirements.txt
```

---

## Prerequisites

Before replicating this project, ensure the following:

* AWS account with access to S3, EMR, EC2, and VPC
* AWS CLI configured (`aws configure`)
* Python 3.10+
* Git installed
* SSH key pair (e.g., `Project.pem`)
* Basic Linux command-line knowledge

Install dependencies:

```
pip install -r requirements.txt
```

---

## Cost Summary

| AWS Service | Usage                     | Approximate Cost |
| ----------- | ------------------------- | ---------------- |
| Amazon S3   | Dataset + outputs + model | ~$0.50           |
| Amazon EMR  | 1 × m5.xlarge (~1.5 hrs)  | ~$0.80           |
| Amazon EC2  | Model serving             | ~$1–3/day        |
| Networking  | VPC, Subnet, IGW          | $0.00            |
| **Total**   |                           | **~$2–5**        |

>  Always terminate EMR clusters and stop EC2 instances to avoid extra charges.

---

## VPC & Networking Setup

* Create VPC (`10.0.0.0/16`)
* Create public subnet
* Create security group with ports:

  * 22 (SSH)
  * 8000 (API)
  * 7860 (Gradio UI)

---

## Data Preprocessing (EMR + PySpark)

### 1. Upload Dataset to S3

```
aws s3 cp cybersecurity-qa-v1.csv s3://20596351-cloud-project/input/
```

### 2. Upload Script

```
aws s3 cp preprocess.py s3://20596351-cloud-project/scripts/
```

### 3. Submit Spark Job

```
aws emr add-steps \
--cluster-id YOUR_CLUSTER_ID \
--steps Type=Spark,Name="Preprocess",ActionOnFailure=CONTINUE,\
Args=[--deploy-mode,cluster,--master,yarn,\
s3://20596351-cloud-project/scripts/preprocess.py]
```

### 4. Verify Output

```
aws s3 ls s3://20596351-cloud-project/output/cleaned_data/
```

### 5. Terminate EMR

```
aws emr terminate-clusters --cluster-ids YOUR_CLUSTER_ID
```

---

## Model Fine-Tuning

1. Open `finetuning.ipynb`
2. Install dependencies:

```
pip install unsloth transformers datasets trl peft
```

3. Train model using LoRA

### Hyperparameters

| Parameter     | Value |
| ------------- | ----- |
| Learning rate | 2e-4  |
| Batch size    | 2     |
| Epochs        | 3     |
| LoRA rank     | 16    |

4. Upload model to S3

```
aws s3 cp model.gguf s3://20596351-cloud-project/model/
```

---

## Deployment on EC2

### Install dependencies

```
sudo apt update
sudo apt install python3-pip -y
pip install llama-cpp-python[server] gradio
```

### Download model

```
aws s3 cp s3://20596351-cloud-project/model/model.gguf .
```

### Run API

```
python3 -m llama_cpp.server --model model.gguf --host 0.0.0.0 --port 8000
```

---

## Web Interface (Gradio)

Run chatbot:

```
python3 app/app.py
```

Access:

```
http://YOUR_EC2_IP:7860
```

---

## Example Interaction

**User:** What is phishing?
**Bot:** Phishing is a cyber attack where attackers trick users into revealing sensitive information such as passwords or credit card details.

---

## Notes

* All AWS resources are prefixed with NetID
* No credentials or keys are included
* EMR cluster was terminated after use

---

## Conclusion

This project demonstrates a full cloud-based ML pipeline combining big data processing, distributed computing, and LLM deployment. The system highlights scalability, cost-efficiency, and real-world applicability in cybersecurity automation.
