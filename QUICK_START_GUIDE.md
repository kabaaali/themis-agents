# Agentic Invoice Processing Platform
## Quick Start Guide

**Platform Status:** ✅ Running  
**URL:** http://localhost:8501  
**Version:** 1.0

> **Note:** Throughout this guide, `<PROJECT_HOME>` represents the directory where you cloned/installed this project.  
> Replace `<PROJECT_HOME>/poc-antigravity` with your actual project path (e.g., `~/projects/poc-antigravity` or `/opt/poc-antigravity`).

---

## � Local Setup & Installation

### Prerequisites

Before starting, ensure you have:
- **Python 3.13.1** or higher installed
- **pip** package manager
- **Terminal/Command Line** access
- **Web browser** (Chrome, Firefox, Safari, or Edge)

### Step 1: Verify Python Installation

```bash
# Check Python version
python3 --version

# Should show: Python 3.13.1 or higher
```

### Step 2: Navigate to Project Directory

```bash
# Open terminal and navigate to the project
cd <PROJECT_HOME>/poc-antigravity
```

### Step 3: Activate Virtual Environment

The project uses a Python virtual environment to manage dependencies.

```bash
# Activate the virtual environment
source .venv/bin/activate

# Your terminal prompt should now show (.venv) at the beginning
```

**Note:** If the virtual environment doesn't exist, create it:
```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate

# Install dependencies
cd agentic_demo
pip install -r requirements.txt
```

### Step 4: Navigate to Application Directory

```bash
# Move to the application folder
cd agentic_demo

# Or if already in poc-antigravity:
# cd <PROJECT_HOME>/poc-antigravity/agentic_demo
```

### Step 5: Start the Application

```bash
# Run Streamlit application
streamlit run app.py --server.port 8501
```

**What you'll see:**
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.68.107:8501
```

### Step 6: Access the Application

1. **Open your web browser**
2. **Navigate to:** http://localhost:8501
3. **You should see** the "🤖 Agentic Invoice Processing Demo" interface

### Step 7: Verify Installation

**Quick Test:**
1. In the sidebar, select **"Mock"** as LLM Provider (no credentials needed)
2. On the main page, select **"Sample Invoice"** radio button
3. Click **"Process Invoice"** button
4. Wait 5-10 seconds
5. You should see results with invoice status, contract status, and risk score

✅ **If you see results, the application is working correctly!**

---

## 🔄 Stopping and Restarting

### To Stop the Application

Press `Ctrl + C` in the terminal where Streamlit is running.

### To Restart the Application

```bash
# Make sure you're in the agentic_demo directory
cd <PROJECT_HOME>/poc-antigravity/agentic_demo

# Activate virtual environment (if not already active)
source ../.venv/bin/activate

# Start Streamlit
streamlit run app.py --server.port 8501
```

### Quick Restart Script

Create a file called `start.sh` in the `agentic_demo` directory:

```bash
#!/bin/bash
cd <PROJECT_HOME>/poc-antigravity/agentic_demo
source ../.venv/bin/activate
streamlit run app.py --server.port 8501
```

Make it executable and run:
```bash
chmod +x start.sh
./start.sh
```

---

## �🚀 Getting Started

### Access the Platform

1. **Open your browser** and navigate to:
   - **Local:** http://localhost:8501
   - **Network:** http://192.168.68.107:8501

2. **Select LLM Provider** (in sidebar):
   - **Mock**: No credentials needed (for testing)
   - **AWS Bedrock**: Enter AWS credentials
   - **OpenAI**: Enter API key
   - **Google Gemini**: Enter API key

### Process Your First Invoice

1. **Choose Input Method:**
   - **Sample Invoice**: Pre-loaded example
   - **Text**: Paste invoice text
   - **Upload File**: PDF or TXT file

2. **Click "Process Invoice"**

3. **View Results:**
   - Quick summary on main page
   - Detailed analysis on **Agent Dashboard** (sidebar)

### Upload a Contract (MSA)

1. **In Sidebar**, expand "Upload Master Service Agreement"

2. **Upload PDF/TXT** contract file

3. **Click "Extract Contract Details"**

4. **Review** extracted data

5. **Click "Add to Contract Database"**

6. **View** stored contracts in "View Stored Contracts" section

---

## 📊 Understanding the Results

### Invoice Status
- **VALID**: All required fields present and correct
- **INVALID**: Missing or incorrect data

### Contract Status
- **COMPLIANT**: Invoice matches contract terms
- **NON_COMPLIANT**: Violates contract rules

### Risk Score
- **0-29 (Low)**: Safe to approve
- **30-59 (Medium)**: Requires review
- **60-100 (High)**: Manual intervention needed

---

## 🎯 Key Features

### 1. Multi-Agent Processing
Six specialized agents work together:
- **Extractor**: Pulls data from invoice
- **Invoice**: Validates structure
- **Contract**: Checks compliance
- **Validator**: Reviews line items
- **Risk**: Calculates risk score
- **Summary**: Generates report

### 2. Contract Knowledge Graph
- Store multiple vendor contracts
- Automatic vendor matching
- Date and amount validation
- Service approval checking

### 3. Real-time Dashboard
- Color-coded agent status
- Processing timeline
- Detailed reports
- Export functionality

---

## 🔧 Configuration

### LLM Provider Setup

#### AWS Bedrock
```
1. Get AWS credentials from IAM
2. Ensure AmazonBedrockFullAccess policy
3. Enter in sidebar:
   - AWS Access Key ID
   - AWS Secret Access Key
   - Region (default: us-east-1)
```

#### OpenAI
```
1. Get API key from platform.openai.com
2. Enter in sidebar
3. Uses GPT-4o model
```

#### Google Gemini
```
1. Get API key from ai.google.dev
2. Enter in sidebar
3. Uses Gemini 2.0 Flash model
```

---

## 📁 File Locations

### Application Files
```
<PROJECT_HOME>/poc-antigravity/agentic_demo/
├── app.py                    # Main application
├── graph.py                  # Agent orchestrator
├── contract_store.py         # Knowledge graph
├── agents/                   # Agent implementations
└── pages/                    # Dashboard pages
```

### Data Files
```
<PROJECT_HOME>/poc-antigravity/
└── contracts.json            # Stored contracts
```

### Documentation
```
<PROJECT_HOME>/poc-antigravity/
├── ARCHITECTURE_DESIGN_ENGINEERING.md  # Full documentation
└── QUICK_START_GUIDE.md               # This guide
```

---

## 🐛 Troubleshooting

### Application Won't Start

**Option 1: Use Quick Start Script**
```bash
cd <PROJECT_HOME>/poc-antigravity/agentic_demo
./start.sh
```

**Option 2: Manual Start**
```bash
# Activate virtual environment
source <PROJECT_HOME>/poc-antigravity/.venv/bin/activate

# Navigate to app directory
cd <PROJECT_HOME>/poc-antigravity/agentic_demo

# Run Streamlit
streamlit run app.py --server.port 8501
```

**If still not working:**
- Verify Python 3.13.1+ is installed: `python3 --version`
- Check virtual environment exists: `ls ../.venv`
- Reinstall dependencies: `pip install -r requirements.txt`
- See **Local Setup & Installation** section above for detailed steps

### Port Already in Use

If you see "Address already in use" error:

```bash
# Find process using port 8501
lsof -ti:8501

# Kill the process (replace PID with actual number)
kill -9 <PID>

# Or use a different port
streamlit run app.py --server.port 8502
```

### LLM Connection Failed
- Verify credentials are correct
- Check internet connection
- Try Mock provider first
- Review error details in expander

### Contract Not Found
- Check vendor name spelling
- Upload contract first
- Review "View Stored Contracts"
- Check contracts.json exists

### Slow Processing
- Switch to Gemini (fastest)
- Check network latency
- Use Mock for testing
- Reduce invoice complexity

---

## 📞 Support Resources

### Documentation
- **Full Architecture Doc**: `ARCHITECTURE_DESIGN_ENGINEERING.md`
- **Design Explanation**: `DESIGN_EXPLANATION.md`
- **Walkthrough**: `WALKTHROUGH.md`

### Code Reference
- **Main App**: `agentic_demo/app.py`
- **Agents**: `agentic_demo/agents/`
- **Models**: `agentic_demo/models.py`

---

## 🎓 Sample Workflow

### Complete Invoice Processing Example

1. **Start Application**
   ```bash
   streamlit run app.py
   ```

2. **Configure LLM** (use Mock for testing)
   - Select "Mock" from dropdown
   - No credentials needed

3. **Upload Contract**
   - Expand "Upload Master Service Agreement"
   - Use sample MSA or upload your own
   - Extract and add to database

4. **Process Invoice**
   - Select "Sample Invoice"
   - Click "Process Invoice"
   - Wait 10-30 seconds

5. **Review Results**
   - Check quick summary
   - Navigate to Agent Dashboard
   - Review detailed reports
   - Download JSON report

---

## 🔐 Security Notes

- **Local Deployment**: No authentication required
- **Credentials**: Stored in environment variables only
- **Data**: Processed in-memory, not logged
- **Contracts**: Stored locally in contracts.json

**For Production:**
- Implement authentication (OAuth/SAML)
- Use HTTPS
- Encrypt contracts.json
- Enable audit logging
- Review LLM provider data policies

---

## 📈 Performance Tips

### Optimize Processing Speed
1. Use **Gemini** for fastest results (1-2 sec/call)
2. Use **Mock** for testing (instant)
3. Keep invoices under 2 pages
4. Pre-load contracts before processing

### Improve Accuracy
1. Use **GPT-4o** for complex invoices
2. Use **Claude 3 Sonnet** for compliance
3. Ensure clear invoice formatting
4. Provide complete contract details

---

## 🚦 Status Indicators

### Agent Dashboard Colors

| Color | Status | Meaning |
|-------|--------|---------|
| 🟢 Green | Success | Agent completed successfully |
| 🟡 Yellow | Warning | Issues found, review needed |
| 🔴 Red | Error | Agent failed or critical issue |

### Processing States

| State | Description |
|-------|-------------|
| **PENDING** | Not yet processed |
| **VALID** | Passed validation |
| **INVALID** | Failed validation |
| **COMPLIANT** | Matches contract |
| **NON_COMPLIANT** | Violates contract |

---

## 📝 Next Steps

### For Developers
1. Review `ARCHITECTURE_DESIGN_ENGINEERING.md`
2. Explore agent implementations in `agents/`
3. Customize prompts for your use case
4. Add new agents to workflow

### For Business Users
1. Upload your vendor contracts
2. Process sample invoices
3. Review risk scoring logic
4. Provide feedback on accuracy

### For DevOps
1. Review deployment section in architecture doc
2. Set up monitoring (Prometheus/Grafana)
3. Configure production LLM provider
4. Implement authentication

---

## 🎯 Key Metrics to Track

- **Processing Time**: Average time per invoice
- **Compliance Rate**: % of compliant invoices
- **Risk Distribution**: Low/Medium/High breakdown
- **Extraction Accuracy**: % of correct extractions
- **Contract Match Rate**: % of successful vendor matches

---

**Last Updated:** November 20, 2025  
**Platform Version:** 1.0  
**Documentation Version:** 1.0
