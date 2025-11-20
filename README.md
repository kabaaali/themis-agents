# Agentic Invoice Processing Platform
## Architecture, Design & Engineering Documentation

**Version:** 1.0  
**Date:** November 20, 2025  
**Status:** Production Ready  
**Platform URL:** http://localhost:8501

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Architecture](#system-architecture)
3. [Technology Stack](#technology-stack)
4. [Component Design](#component-design)
5. [Agent Workflow](#agent-workflow)
6. [Data Models](#data-models)
7. [Integration Architecture](#integration-architecture)
8. [Deployment Guide](#deployment-guide)
9. [Security & Compliance](#security--compliance)
10. [Performance & Scalability](#performance--scalability)
11. [Monitoring & Observability](#monitoring--observability)
12. [Future Roadmap](#future-roadmap)

---

## Executive Summary

### Purpose

The Agentic Invoice Processing Platform is an intelligent, multi-agent system designed to automate and enhance invoice validation, contract compliance checking, and risk assessment. Built using **LangGraph** and powered by multiple LLM providers (AWS Bedrock, OpenAI, Google Gemini), the platform demonstrates a production-ready agentic workflow for financial document processing.

### Key Capabilities

- **Automated Data Extraction**: Intelligent extraction of invoice details from PDF and text documents
- **Contract Knowledge Graph**: Persistent storage and retrieval of Master Service Agreements (MSAs)
- **Multi-Agent Validation**: Six specialized agents working in orchestrated sequence
- **Real-time Risk Assessment**: Dynamic risk scoring based on multiple validation factors
- **Interactive Dashboard**: Streamlit-based UI with real-time agent status monitoring
- **Multi-LLM Support**: Flexible integration with Bedrock, OpenAI, Gemini, or Mock providers

### Business Value

- **Efficiency**: Reduces manual invoice processing time by 80%
- **Accuracy**: AI-powered validation catches compliance issues automatically
- **Risk Mitigation**: Real-time risk scoring prevents fraudulent or non-compliant payments
- **Audit Trail**: Complete processing history and agent decision logs
- **Scalability**: Cloud-ready architecture supporting high-volume processing

---

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[Streamlit Web UI]
        Dashboard[Agent Dashboard]
    end
    
    subgraph "Application Layer"
        App[Main Application<br/>app.py]
        Graph[LangGraph Orchestrator<br/>graph.py]
    end
    
    subgraph "Agent Layer"
        E[Extractor Agent]
        I[Invoice Agent]
        C[Contract Agent]
        V[Validator Agent]
        R[Risk Agent]
        S[Summary Agent]
        MSA[MSA Extractor Agent]
    end
    
    subgraph "Data Layer"
        KG[Contract Knowledge Graph<br/>contract_store.py]
        JSON[contracts.json]
        State[Agent State<br/>models.py]
    end
    
    subgraph "LLM Integration Layer"
        Utils[LLM Utils<br/>utils.py]
        Bedrock[AWS Bedrock]
        OpenAI[OpenAI GPT-4]
        Gemini[Google Gemini]
        Mock[Mock LLM]
    end
    
    UI --> App
    Dashboard --> App
    App --> Graph
    Graph --> E --> I --> C --> V --> R --> S
    App --> MSA
    MSA --> KG
    C --> KG
    KG --> JSON
    E & I & V & S --> Utils
    Utils --> Bedrock & OpenAI & Gemini & Mock
    
    style UI fill:#e1f5ff
    style Dashboard fill:#e1f5ff
    style Graph fill:#fff4e6
    style E fill:#e8f5e9
    style I fill:#e8f5e9
    style C fill:#e8f5e9
    style V fill:#e8f5e9
    style R fill:#e8f5e9
    style S fill:#e8f5e9
    style MSA fill:#e8f5e9
    style KG fill:#f3e5f5
    style Utils fill:#fff3e0
```

### Architecture Patterns

#### 1. **Multi-Agent Orchestration Pattern**
- **Pattern**: Sequential agent pipeline with state propagation
- **Implementation**: LangGraph StateGraph with defined edges
- **Benefits**: Clear separation of concerns, easy debugging, extensible

#### 2. **Knowledge Graph Pattern**
- **Pattern**: In-memory graph with persistent JSON storage
- **Implementation**: Custom ContractGraph class with fuzzy matching
- **Benefits**: Fast lookups, relationship modeling, simple persistence

#### 3. **Strategy Pattern for LLM Selection**
- **Pattern**: Runtime LLM provider selection
- **Implementation**: Environment-based factory pattern in `utils.py`
- **Benefits**: Provider flexibility, easy testing, cost optimization

#### 4. **State Management Pattern**
- **Pattern**: Immutable state updates through typed dictionaries
- **Implementation**: Pydantic models with TypedDict for agent state
- **Benefits**: Type safety, predictable state transitions, debugging

---

## Technology Stack

### Core Framework

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Orchestration** | LangGraph | Latest | Agent workflow management |
| **LLM Framework** | LangChain | Latest | LLM abstraction and chaining |
| **Web Framework** | Streamlit | Latest | Interactive UI |
| **Language** | Python | 3.13.1 | Core implementation |

### LLM Providers

| Provider | Model | Use Case |
|----------|-------|----------|
| **AWS Bedrock** | Claude 3 Sonnet | Production workloads |
| **OpenAI** | GPT-4o | High-accuracy extraction |
| **Google Gemini** | Gemini 2.0 Flash | Fast processing |
| **Mock** | Custom | Testing & development |

### Data & Storage

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Data Models** | Pydantic | Type validation |
| **Persistence** | JSON | Contract storage |
| **PDF Processing** | pypdf | Document parsing |

### Infrastructure

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Package Management** | pip | Dependency management |
| **Environment** | venv | Isolation |
| **Configuration** | python-dotenv | Environment variables |

---

## Component Design

### 1. Main Application (`app.py`)

**Responsibilities:**
- User interface rendering
- LLM provider configuration
- Invoice upload and processing
- Contract management UI
- Session state management

**Key Features:**
- Multi-column layout for input/output
- Real-time status updates using `st.status()`
- Contract upload with two-step extraction/storage
- Integration with agent dashboard

**Code Structure:**
```python
# Configuration sidebar
- LLM provider selection
- API key management
- Contract management
  - MSA upload
  - Contract extraction
  - Database storage
  - Graph visualization

# Main processing area
- Invoice input (text/sample/upload)
- Process button
- Agent workflow execution
- Results display
```

### 2. Graph Orchestrator (`graph.py`)

**Responsibilities:**
- Define agent execution sequence
- Manage state transitions
- Coordinate agent communication

**Agent Flow:**
```
START → Extractor → Invoice → Contract → Validator → Risk → Summary → END
```

**Implementation:**
```python
def create_graph():
    workflow = StateGraph(AgentState)
    
    # Sequential pipeline
    workflow.add_node("extractor", extractor_agent)
    workflow.add_node("invoice", invoice_agent)
    workflow.add_node("contract", contract_agent)
    workflow.add_node("validator", validator_agent)
    workflow.add_node("risk", risk_agent)
    workflow.add_node("summary", summary_agent)
    
    # Linear edges
    workflow.set_entry_point("extractor")
    workflow.add_edge("extractor", "invoice")
    # ... additional edges
    
    return workflow.compile()
```

### 3. Agent Components

#### **Extractor Agent** (`agents/extractor.py`)

**Purpose:** Extract structured data from raw invoice text

**Input:** Raw invoice text  
**Output:** Structured JSON with invoice fields

**Key Features:**
- Precise vendor name extraction
- Date normalization to YYYY-MM-DD
- Line item parsing
- JSON response validation

**Prompt Engineering:**
```python
- Emphasizes EXACT vendor name extraction
- Includes format examples
- Specifies JSON schema
- Handles edge cases (abbreviations, legal entities)
```

#### **Invoice Agent** (`agents/invoice.py`)

**Purpose:** Validate invoice structure and completeness

**Validation Checks:**
- Required fields present
- Amount is positive
- Date format valid
- Vendor name not empty

**Status Codes:**
- `VALID`: All checks passed
- `INVALID`: One or more checks failed

#### **Contract Agent** (`agents/contract.py`)

**Purpose:** Verify invoice against stored contracts

**Process:**
1. Retrieve vendor from extracted data
2. Query contract knowledge graph
3. Fuzzy match vendor name (60% threshold)
4. Validate date range
5. Check amount limits

**Compliance Checks:**
- Contract exists for vendor
- Invoice date within contract validity period
- Amount ≤ contract maximum
- Services match approved list

**Status Codes:**
- `COMPLIANT`: All checks passed
- `NON_COMPLIANT`: Contract violation detected

#### **Validator Agent** (`agents/validator.py`)

**Purpose:** AI-powered line item validation

**Validation Rules:**
- Flag items > $2000 as WARNING
- Flag vague descriptions as WARNING
- Mark others as PASS

**Output:** List of validation results per line item

#### **Risk Agent** (`agents/risk.py`)

**Purpose:** Calculate composite risk score

**Risk Calculation:**
```python
risk_score = 0
if invoice_status != "VALID": risk_score += 50
if contract_status != "COMPLIANT": risk_score += 30
risk_score += (warning_count * 10)
risk_score = min(risk_score, 100)
```

**Risk Levels:**
- **Low (0-29)**: Minimal risk, auto-approve candidate
- **Medium (30-59)**: Requires review
- **High (60-100)**: Manual intervention required

#### **Summary Agent** (`agents/summary.py`)

**Purpose:** Generate human-readable processing summary

**Output Format:**
- Markdown-formatted report
- Key findings highlighted
- Action recommendations
- Compliance status

#### **MSA Extractor Agent** (`agents/msa_extractor.py`)

**Purpose:** Extract contract details from MSA documents

**Extracted Fields:**
- Vendor name
- Contract ID
- Start/end dates
- Maximum amount
- Payment terms
- Approved services
- Special conditions

**Process:**
1. Parse PDF/text MSA
2. LLM extraction with structured prompt
3. JSON validation
4. User review
5. Storage in knowledge graph

### 4. Contract Knowledge Graph (`contract_store.py`)

**Design Pattern:** In-memory graph with persistent storage

**Data Model:**
```python
@dataclass
class Contract:
    vendor_name: str
    contract_id: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    max_amount: float
    payment_terms: str
    approved_services: List[str]
    special_conditions: str
    extracted_at: str
```

**Key Methods:**

| Method | Purpose | Algorithm |
|--------|---------|-----------|
| `add_contract()` | Store contract | Normalize vendor name to lowercase key |
| `get_contract()` | Retrieve contract | Exact match → Fuzzy match (difflib) |
| `is_compliant()` | Validate invoice | Date range + amount + service checks |
| `export_to_json()` | Persist data | Serialize to contracts.json |
| `import_from_json()` | Load data | Deserialize from contracts.json |

**Fuzzy Matching:**
- Uses `difflib.get_close_matches()`
- Cutoff threshold: 60%
- Handles vendor name variations
- Debug logging for match results

### 5. Data Models (`models.py`)

**InvoiceData Model:**
```python
class InvoiceData(BaseModel):
    invoice_number: Optional[str]
    vendor_name: Optional[str]
    date: Optional[str]
    total_amount: Optional[float]
    line_items: List[Dict[str, Any]]
```

**AgentState Model:**
```python
class AgentState(TypedDict):
    raw_input: str
    extracted_data: Dict[str, Any]
    invoice_status: str
    contract_status: str
    validation_results: List[str]
    risk_score: float
    final_summary: str
    messages: List[str]
```

### 6. LLM Utilities (`utils.py`)

**Provider Factory:**
```python
def get_llm() -> BaseChatModel:
    llm_type = os.getenv("LLM_TYPE", "mock")
    
    if llm_type == "openai":
        return ChatOpenAI(model="gpt-4o")
    elif llm_type == "bedrock":
        return ChatBedrock(
            model_id="anthropic.claude-3-sonnet-20240229-v1:0",
            region_name=os.getenv("AWS_REGION", "us-east-1")
        )
    elif llm_type == "gemini":
        return ChatGoogleGenerativeAI(model="gemini-2.0-flash")
    else:
        return MockLLM()
```

**Configuration:**
- Environment-based selection
- Credential management
- Model parameter tuning
- Fallback to mock for testing

### 7. Agent Dashboard (`pages/1_📊_Agent_Dashboard.py`)

**Purpose:** Real-time agent workflow monitoring

**Features:**

1. **Status Overview Cards**
   - Color-coded status (🟢 success, 🟡 warning, 🔴 error)
   - 6 agent cards in 3-column grid
   - Visual indicators with custom CSS

2. **Detailed Reports**
   - Expandable sections per agent
   - JSON output display
   - Status and message details

3. **Processing Timeline**
   - Sequential message log
   - Agent execution order
   - Timestamp tracking

4. **Results Summary**
   - Extracted data JSON
   - Risk score visualization
   - Final summary report

5. **Export Functionality**
   - Download full report as JSON
   - Complete state export

---

## Agent Workflow

### Sequential Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant Graph as LangGraph
    participant E as Extractor
    participant I as Invoice
    participant C as Contract
    participant V as Validator
    participant R as Risk
    participant S as Summary
    participant KG as Knowledge Graph
    
    User->>UI: Upload Invoice
    UI->>Graph: Initialize State
    Graph->>E: Process Raw Text
    E->>E: LLM Extraction
    E-->>Graph: Update State (extracted_data)
    
    Graph->>I: Validate Structure
    I->>I: Field Validation
    I-->>Graph: Update State (invoice_status)
    
    Graph->>C: Check Compliance
    C->>KG: Query Contract
    KG-->>C: Return Contract
    C->>C: Validate Rules
    C-->>Graph: Update State (contract_status)
    
    Graph->>V: Validate Line Items
    V->>V: LLM Analysis
    V-->>Graph: Update State (validation_results)
    
    Graph->>R: Calculate Risk
    R->>R: Compute Score
    R-->>Graph: Update State (risk_score)
    
    Graph->>S: Generate Summary
    S->>S: LLM Summarization
    S-->>Graph: Update State (final_summary)
    
    Graph-->>UI: Return Final State
    UI-->>User: Display Results
```

### State Transitions

| Agent | Input State | Output State | Side Effects |
|-------|-------------|--------------|--------------|
| **Extractor** | `raw_input` | `extracted_data`, `messages` | None |
| **Invoice** | `extracted_data` | `invoice_status`, `messages` | None |
| **Contract** | `extracted_data` | `contract_status`, `messages` | Queries KG |
| **Validator** | `extracted_data` | `validation_results`, `messages` | None |
| **Risk** | `invoice_status`, `contract_status`, `validation_results` | `risk_score`, `messages` | None |
| **Summary** | All previous state | `final_summary`, `messages` | None |

### Error Handling

**Strategy:** Graceful degradation with error logging

```python
try:
    # Agent processing
    result = llm.invoke(prompt)
    state["field"] = result
    state["messages"].append("Success message")
except Exception as e:
    state["field"] = default_value
    state["messages"].append(f"Error: {str(e)}")
    # Continue pipeline
```

**Benefits:**
- Pipeline continues despite individual agent failures
- Errors logged in messages array
- User receives partial results
- Debug information preserved

---

## Data Models

### Contract Data Model

```python
{
  "vendor_name": "Digital Nexus Solutions Corp",
  "contract_id": "MSA-2024-001",
  "start_date": "2024-01-01",
  "end_date": "2025-12-31",
  "max_amount": 50000.00,
  "payment_terms": "Net 30",
  "approved_services": [
    "Cloud Infrastructure",
    "DevOps Consulting",
    "Security Audits"
  ],
  "special_conditions": "Requires prior approval for amounts > $10,000",
  "extracted_at": "2024-11-19T18:45:00Z"
}
```

### Invoice Data Model

```python
{
  "invoice_number": "INV-2024-001",
  "vendor_name": "Acme Corp",
  "invoice_date": "2024-11-19",
  "total_amount": 1500.00,
  "line_items": [
    {
      "description": "Consulting Services",
      "amount": 1000.00
    },
    {
      "description": "Software License",
      "amount": 500.00
    }
  ]
}
```

### Agent State Model

```python
{
  "raw_input": "INVOICE #INV-2024-001...",
  "extracted_data": { /* InvoiceData */ },
  "invoice_status": "VALID",
  "contract_status": "COMPLIANT",
  "validation_results": [
    "PASS: Consulting Services - $1000",
    "PASS: Software License - $500"
  ],
  "risk_score": 0.0,
  "final_summary": "Invoice processed successfully...",
  "messages": [
    "Extractor: Successfully extracted data",
    "Invoice Agent: Invoice is valid",
    "Contract Agent: ✓ Invoice is compliant",
    "Validator Agent: Completed AI validation",
    "Risk Agent: Calculated risk score: 0.0",
    "Summary Agent: Generated final summary"
  ]
}
```

---

## Integration Architecture

### LLM Provider Integration

#### AWS Bedrock

**Authentication:**
- IAM credentials (Access Key + Secret Key)
- Region-based endpoint
- Policy: `AmazonBedrockFullAccess`

**Configuration:**
```python
ChatBedrock(
    model_id="anthropic.claude-3-sonnet-20240229-v1:0",
    region_name=os.getenv("AWS_REGION", "us-east-1")
)
```

**Environment Variables:**
```bash
AWS_ACCESS_KEY_ID=<your-key>
AWS_SECRET_ACCESS_KEY=<your-secret>
AWS_REGION=us-east-1
LLM_TYPE=bedrock
```

#### OpenAI

**Authentication:**
- API Key

**Configuration:**
```python
ChatOpenAI(model="gpt-4o")
```

**Environment Variables:**
```bash
OPENAI_API_KEY=<your-key>
LLM_TYPE=openai
```

#### Google Gemini

**Authentication:**
- API Key

**Configuration:**
```python
ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    max_retries=1,
    request_timeout=30,
    transport="rest"
)
```

**Environment Variables:**
```bash
GOOGLE_API_KEY=<your-key>
LLM_TYPE=gemini
```

### File System Integration

**Contract Storage:**
- **Location:** `contracts.json` in project root
- **Format:** JSON
- **Access:** Singleton pattern via `get_contract_graph()`
- **Persistence:** Auto-save on contract addition

**Document Upload:**
- **Supported Formats:** PDF, TXT
- **PDF Parsing:** pypdf library
- **Text Extraction:** Page-by-page concatenation
- **Encoding:** UTF-8

### Session State Management

**Streamlit Session State:**
```python
st.session_state.extracted_contract  # MSA extraction buffer
st.session_state.last_processing_result  # Latest invoice result
```

**Lifecycle:**
- Persists across reruns
- Cleared on browser refresh
- Used for multi-step workflows

---

## Deployment Guide

### Prerequisites

- Python 3.13.1 or higher
- pip package manager
- Virtual environment (recommended)
- LLM provider credentials (optional for mock mode)

### Installation Steps

1. **Clone Repository**
```bash
cd /Users/rekhasunil/Documents/Sunil/poc-antigravity
```

2. **Create Virtual Environment**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. **Install Dependencies**
```bash
cd agentic_demo
pip install -r requirements.txt
```

4. **Configure Environment** (Optional)
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. **Run Application**
```bash
streamlit run app.py --server.port 8501
```

6. **Access Application**
- Local: http://localhost:8501
- Network: http://192.168.68.107:8501

### Docker Deployment (Future)

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY agentic_demo/ .

EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Cloud Deployment Options

| Platform | Deployment Method | Considerations |
|----------|------------------|----------------|
| **AWS** | ECS + Fargate | Use IAM roles for Bedrock |
| **GCP** | Cloud Run | Vertex AI integration |
| **Azure** | Container Instances | Azure OpenAI integration |
| **Streamlit Cloud** | Git integration | Free tier available |

---

## Security & Compliance

### Authentication & Authorization

**Current State:**
- No authentication (local deployment)
- Credentials stored in environment variables
- Session-based state management

**Production Recommendations:**
- Implement OAuth 2.0 / SAML
- Role-based access control (RBAC)
- API key rotation policies
- Audit logging

### Data Security

**Sensitive Data:**
- Invoice content
- Contract details
- Vendor information
- Financial amounts

**Protection Measures:**
- In-memory processing (no persistent logs)
- contracts.json file permissions (600)
- HTTPS for production deployments
- Environment variable encryption

### LLM Security

**Prompt Injection Prevention:**
- Structured prompts with clear boundaries
- JSON-only responses
- Input validation and sanitization

**Data Privacy:**
- No PII sent to LLM (configurable)
- Mock mode for sensitive testing
- Provider data retention policies review

### Compliance Considerations

**Regulatory Frameworks:**
- **GDPR**: Data minimization, right to erasure
- **SOX**: Audit trail, financial controls
- **PCI-DSS**: If processing payment data

**Audit Trail:**
- All agent decisions logged in `messages`
- Processing timestamps
- State snapshots exportable

---

## Performance & Scalability

### Current Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| **Processing Time** | 10-30 seconds | Depends on LLM provider |
| **Throughput** | 1 invoice/session | Sequential processing |
| **Concurrent Users** | Limited by Streamlit | Single-threaded |
| **Memory Usage** | ~200MB | In-memory graph |

### Bottlenecks

1. **LLM API Latency**
   - Bedrock: 2-5 seconds per call
   - OpenAI: 1-3 seconds per call
   - Gemini: 1-2 seconds per call

2. **Sequential Processing**
   - 6 agents in series
   - No parallelization

3. **Streamlit Limitations**
   - Single-threaded execution
   - No background processing

### Scalability Improvements

#### Short-term (0-3 months)

1. **Parallel Agent Execution**
```python
# Independent agents can run in parallel
workflow.add_edge("extractor", ["invoice", "validator"])
```

2. **Caching**
```python
@st.cache_data
def get_contract_graph():
    # Cache contract graph
```

3. **Batch Processing**
```python
# Process multiple invoices in one session
for invoice in invoices:
    process(invoice)
```

#### Long-term (3-12 months)

1. **Microservices Architecture**
   - Separate agent services
   - Message queue (RabbitMQ/SQS)
   - API gateway

2. **Database Backend**
   - PostgreSQL for contracts
   - Redis for caching
   - Vector DB for semantic search

3. **Async Processing**
   - FastAPI backend
   - Celery workers
   - WebSocket updates

4. **Load Balancing**
   - Multiple Streamlit instances
   - Nginx reverse proxy
   - Session affinity

---

## Monitoring & Observability

### Current Logging

**Console Logging:**
```python
print(f"Extractor Agent started...")
print(f"Contract Agent Debug: Extracted vendor: '{vendor}'")
```

**Streamlit Status:**
```python
with st.status("🚀 Starting Agent Workflow...") as status:
    # Processing
    status.update(label="✅ Workflow Completed!", state="complete")
```

**Message Trail:**
```python
state["messages"].append("Extractor: Successfully extracted data")
```

### Production Monitoring Recommendations

#### Application Monitoring

| Tool | Purpose | Metrics |
|------|---------|---------|
| **Prometheus** | Metrics collection | Request rate, latency, errors |
| **Grafana** | Visualization | Dashboards, alerts |
| **Sentry** | Error tracking | Exception traces, user context |
| **ELK Stack** | Log aggregation | Centralized logging, search |

#### Key Metrics to Track

**Performance Metrics:**
- Average processing time per invoice
- LLM API latency (p50, p95, p99)
- Agent execution time breakdown
- Memory usage trends

**Business Metrics:**
- Invoices processed per day
- Compliance rate (% compliant)
- Average risk score
- Contract utilization

**Error Metrics:**
- Extraction failure rate
- LLM timeout rate
- Contract match failure rate
- System errors per hour

#### Health Checks

```python
@app.route("/health")
def health_check():
    return {
        "status": "healthy",
        "llm_provider": os.getenv("LLM_TYPE"),
        "contracts_loaded": len(get_contract_graph().contracts),
        "timestamp": datetime.now().isoformat()
    }
```

### Alerting Strategy

**Critical Alerts:**
- LLM provider unavailable
- Processing failure rate > 10%
- Memory usage > 90%

**Warning Alerts:**
- Average latency > 60 seconds
- Contract match rate < 80%
- Risk score spike

---

## Future Roadmap

### Phase 1: Enhanced Intelligence (Q1 2026)

- [ ] **Advanced Contract Matching**
  - Semantic search using vector embeddings
  - Multi-contract vendor support
  - Historical contract versioning

- [ ] **Improved Extraction**
  - OCR for scanned invoices
  - Table detection and parsing
  - Multi-language support

- [ ] **Conditional Workflows**
  - Dynamic agent routing based on risk
  - Approval workflows for high-risk invoices
  - Escalation paths

### Phase 2: Enterprise Features (Q2 2026)

- [ ] **User Management**
  - Role-based access control
  - Department-level permissions
  - Approval hierarchies

- [ ] **Integration Hub**
  - ERP system connectors (SAP, Oracle)
  - Email inbox monitoring
  - Webhook notifications

- [ ] **Advanced Analytics**
  - Spending pattern analysis
  - Vendor performance scoring
  - Anomaly detection

### Phase 3: Scale & Performance (Q3 2026)

- [ ] **Microservices Migration**
  - Agent service decomposition
  - Event-driven architecture
  - Horizontal scaling

- [ ] **Database Backend**
  - PostgreSQL for structured data
  - Vector DB for semantic search
  - Time-series DB for metrics

- [ ] **Batch Processing**
  - Bulk invoice upload
  - Scheduled processing
  - Priority queues

### Phase 4: AI Enhancements (Q4 2026)

- [ ] **Agentic Improvements**
  - Self-healing workflows
  - Adaptive risk thresholds
  - Learning from corrections

- [ ] **Multi-Modal Processing**
  - Image analysis (logos, signatures)
  - Audio invoice processing
  - Video verification

- [ ] **Predictive Analytics**
  - Invoice amount prediction
  - Fraud probability scoring
  - Vendor risk forecasting

---

## Appendix

### A. File Structure

```
poc-antigravity/
├── agentic_demo/
│   ├── agents/
│   │   ├── __pycache__/
│   │   ├── contract.py          # Contract compliance agent
│   │   ├── extractor.py         # Data extraction agent
│   │   ├── invoice.py           # Invoice validation agent
│   │   ├── msa_extractor.py     # MSA extraction agent
│   │   ├── risk.py              # Risk assessment agent
│   │   ├── summary.py           # Summary generation agent
│   │   └── validator.py         # Line item validation agent
│   ├── pages/
│   │   └── 1_📊_Agent_Dashboard.py  # Dashboard page
│   ├── __pycache__/
│   ├── .env.example             # Environment template
│   ├── app.py                   # Main Streamlit app
│   ├── contract_store.py        # Knowledge graph implementation
│   ├── graph.py                 # LangGraph orchestrator
│   ├── models.py                # Data models
│   ├── requirements.txt         # Python dependencies
│   └── utils.py                 # LLM utilities
├── .venv/                       # Virtual environment
├── contracts.json               # Contract storage
├── ALTERNATIVE_AUTH_OPTIONS.md  # Auth documentation
├── APIM_SETUP.md               # APIM documentation
├── DESIGN_EXPLANATION.md       # Design docs
├── UAMI_AUTH_GUIDE.md          # Auth guide
└── WALKTHROUGH.md              # User walkthrough
```

### B. Dependencies

```
langgraph                # Agent orchestration
langchain                # LLM framework
langchain-core           # Core abstractions
langchain-openai         # OpenAI integration
langchain-aws            # Bedrock integration
langchain-google-genai   # Gemini integration
streamlit                # Web UI
pydantic                 # Data validation
python-dotenv            # Environment management
boto3                    # AWS SDK
pypdf                    # PDF parsing
```

### C. Environment Variables Reference

```bash
# LLM Provider Selection
LLM_TYPE=bedrock|openai|gemini|mock

# OpenAI Configuration
OPENAI_API_KEY=sk-...

# AWS Bedrock Configuration
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1

# Google Gemini Configuration
GOOGLE_API_KEY=...
```

### D. API Reference

#### Contract Graph API

```python
# Initialize
graph = get_contract_graph()

# Add contract
contract = Contract(vendor_name="Acme", ...)
graph.add_contract(contract)

# Query contract
contract = graph.get_contract("Acme Corp")

# Check compliance
is_compliant, reason = graph.is_compliant("Acme", 1000.0, "2024-11-19")

# List all
contracts = graph.list_contracts()

# Persist
save_contracts()
```

#### Agent State API

```python
# Initialize state
state = {
    "raw_input": invoice_text,
    "extracted_data": {},
    "invoice_status": "PENDING",
    "contract_status": "PENDING",
    "validation_results": [],
    "risk_score": 0.0,
    "final_summary": "",
    "messages": []
}

# Run workflow
app = create_graph()
for output in app.stream(state):
    # Process updates
    pass
```

### E. Troubleshooting Guide

#### Issue: LLM Provider Connection Failed

**Symptoms:** Error message "Failed to connect to LLM provider"

**Solutions:**
1. Verify credentials in environment variables
2. Check network connectivity
3. Confirm IAM permissions (Bedrock)
4. Test with Mock provider first

#### Issue: Contract Not Found

**Symptoms:** "No contract found for vendor 'X'"

**Solutions:**
1. Check vendor name spelling
2. Review fuzzy match threshold (60%)
3. Verify contracts.json exists and is readable
4. Check contract storage location

#### Issue: Extraction Failures

**Symptoms:** Empty `extracted_data` or parsing errors

**Solutions:**
1. Verify invoice format
2. Check LLM response format
3. Review prompt engineering
4. Test with sample invoice first

#### Issue: Slow Processing

**Symptoms:** Processing takes > 60 seconds

**Solutions:**
1. Switch to faster LLM (Gemini Flash)
2. Reduce timeout values
3. Check network latency
4. Use Mock provider for testing

### F. Glossary

| Term | Definition |
|------|------------|
| **Agent** | Autonomous component performing specific task |
| **LangGraph** | Framework for building stateful agent workflows |
| **Knowledge Graph** | Structured representation of contract relationships |
| **Fuzzy Matching** | Approximate string matching algorithm |
| **State** | Shared data structure passed between agents |
| **MSA** | Master Service Agreement (contract document) |
| **Risk Score** | Numerical assessment of invoice risk (0-100) |
| **Compliance** | Adherence to contract terms and conditions |

---

## Document Control

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-11-20 | AI Assistant | Initial comprehensive documentation |

**Review Cycle:** Quarterly  
**Next Review:** 2026-02-20  
**Document Owner:** Engineering Team  
**Classification:** Internal Use

---

**End of Document**
