  
### Production-Ready RAG Implementation using Amazon Bedrock Knowledge Bases

> Ask natural language questions about your private company documents and get accurate, citation-backed answers — powered by Amazon Bedrock RAG architecture.

---

## 📋 Table of Contents
- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [AWS Configuration](#aws-configuration)
- [Deployment on EC2](#deployment-on-ec2)
- [Usage](#usage)

---

## Overview

This project implements a **production-ready RAG (Retrieval-Augmented Generation)** system that enables employees to query proprietary enterprise documents using natural language. Built on **Amazon Bedrock Knowledge Bases**, it combines semantic vector search with LLM generation to deliver accurate, grounded answers without hallucinations.

**Domain:** Enterprise Knowledge Management  
**Cloud:** AWS (Bedrock, S3, EC2, IAM)  
**UI:** Streamlit  
**Architecture:** RAG (Retrieval-Augmented Generation)

---

## Problem Statement

| Problem | Traditional Search | LLM Only | RAG Solution |
|---|---|---|---|
| Semantic understanding | ❌ Keyword only | ✅ Yes | ✅ Yes |
| Private document access | ✅ Yes | ❌ No | ✅ Yes |
| Hallucination risk | ❌ N/A | ❌ High | ✅ Grounded |
| Citation / source tracing | ✅ Yes | ❌ No | ✅ Yes |

---

## Architecture

```
User Question
     │
     ▼
┌─────────────────────┐
│   Streamlit UI       │  Natural language input
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Amazon Bedrock      │  RetrieveAndGenerate API
│  Knowledge Base      │
└────────┬────────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌───────┐ ┌──────────────┐
│  S3   │ │ Vector Store  │  Semantic search over
│  Docs │ │ (Embeddings)  │  chunked document index
└───────┘ └──────────────┘
         │
         ▼
┌─────────────────────┐
│  LLM (Bedrock)       │  Answer generation
│  Claude / Titan      │  grounded in retrieved chunks
└─────────────────────┘
         │
         ▼
  Answer + Citations
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| AI / RAG Engine | Amazon Bedrock Knowledge Bases |
| Document Storage | Amazon S3 |
| Vector Embeddings | Amazon Titan Embeddings |
| LLM | Amazon Bedrock (Claude / Titan) |
| Web UI | Streamlit |
| Backend | Python 3.11 |
| Cloud Deployment | AWS EC2 (Ubuntu 24.04) |
| Auth & Security | AWS IAM Roles |
| Secrets | Environment Variables / IAM (no hardcoded keys) |

---

## Features

- 🔍 **Semantic Search** — finds relevant content even without exact keyword matches
- 📄 **Citation-Backed Answers** — every response references its source document and chunk
- 🔒 **Private Data** — documents never leave your AWS environment
- 🤖 **Managed RAG Pipeline** — Bedrock handles chunking, embedding, and indexing automatically
- 🏛️ **IAM Authentication** — role-based access, zero hardcoded credentials
- 💬 **Conversational UI** — Streamlit chat interface with session history
- ☁️ **Production Deployment** — EC2 with background process management

---

## Project Structure

```
enterprise-kb-qa/
├── app.py                        # Streamlit entry point
├── config.yaml                   # App configuration
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
├── src/
│   ├── bedrock/
│   │   └── bedrock_handler.py    # Bedrock Knowledge Base API calls
│   ├── ui/
│   │   └── chat_interface.py     # Streamlit UI rendering
│   └── utils/
│       ├── config.py             # Config loading
│       └── logger.py             # Centralized logging
├── documents/                    # Sample/test documents (non-sensitive)
├── tests/
│   └── test_rag.py               # Unit tests
└── deploy/
    └── setup_ec2.sh              # EC2 deployment script
```

---

## Setup & Installation

### Prerequisites
- Python 3.11+
- AWS Account with Bedrock access enabled
- AWS CLI configured

### Local Setup

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/enterprise-kb-qa.git
cd enterprise-kb-qa

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your AWS settings

# 5. Run the app
streamlit run app.py
```

---

## AWS Configuration

### Step 1: Enable Amazon Bedrock
- Go to AWS Console → Amazon Bedrock → Model Access
- Enable access for your chosen model (Claude / Titan)

### Step 2: Create S3 Bucket & Upload Documents
```bash
aws s3 mb s3://your-company-knowledge-base
aws s3 cp documents/ s3://your-company-knowledge-base/ --recursive
```

### Step 3: Create Bedrock Knowledge Base
- AWS Console → Amazon Bedrock → Knowledge Bases → Create
- Select S3 bucket as data source
- Choose embedding model (Amazon Titan Embeddings recommended)
- Note the **Knowledge Base ID** — add to `.env`

### Step 4: IAM Role Setup
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:RetrieveAndGenerate",
        "bedrock:Retrieve",
        "bedrock:InvokeModel"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:ListBucket"],
      "Resource": "arn:aws:s3:::your-company-knowledge-base/*"
    }
  ]
}
```

### Environment Variables (.env)
```
AWS_REGION=us-east-1
BEDROCK_KNOWLEDGE_BASE_ID=your_kb_id_here
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

---

## Deployment on EC2

```bash
# 1. Launch EC2 instance (Ubuntu 24.04, t3.small)
# 2. Attach IAM role with Bedrock + S3 permissions
# 3. SSH into instance
ssh -i your-key.pem ubuntu@YOUR_EC2_IP

# 4. Upload project
scp -i your-key.pem -r ./enterprise-kb-qa ubuntu@YOUR_EC2_IP:~/

# 5. Install dependencies
cd ~/enterprise-kb-qa
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 6. Run with nohup (stays alive after disconnect)
mkdir -p logs
nohup python -m streamlit run app.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  > logs/app.log 2>&1 &

# 7. Access at:
# http://YOUR_EC2_PUBLIC_IP:8501
```

**Security Group:** Open port 8501 (Streamlit) and port 22 (SSH) inbound.

---

## Usage

1. Open `http://YOUR_EC2_IP:8501` in your browser
2. Type a natural language question about your company documents
3. The system retrieves relevant chunks from your Knowledge Base
4. The LLM generates a grounded answer with source citations
5. View the cited source documents in the response

**Example queries:**
- *"What is our refund policy for enterprise customers?"*
- *"Summarize the Q3 2024 performance review guidelines"*
- *"What are the steps for onboarding a new vendor?"*

---

## How RAG Works in This System

```
1. INDEXING (done once when KB is created)
   Documents → Chunking → Embedding → Vector Store

2. RETRIEVAL (every query)
   User Question → Embedding → Similarity Search → Top-K Chunks

3. GENERATION (every query)
   Question + Retrieved Chunks → LLM → Grounded Answer + Citations
```

---

