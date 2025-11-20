import streamlit as st
import os
import json
from pypdf import PdfReader
from graph import create_graph

st.set_page_config(page_title="Agentic Invoice Demo", layout="wide")

st.title("🤖 Agentic Invoice Processing Demo")
st.markdown("### Powered by LangGraph & Bedrock/OpenAI")

# Sidebar for Configuration
with st.sidebar:
    st.header("Configuration")
    llm_provider = st.selectbox("LLM Provider", ["Mock", "OpenAI", "Bedrock", "Gemini"])
    
    if llm_provider == "OpenAI":
        api_key = st.text_input("OpenAI API Key", type="password")
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
            os.environ["LLM_TYPE"] = "openai"
    elif llm_provider == "Bedrock":
        os.environ["LLM_TYPE"] = "bedrock"
        
        st.info("⚠️ Note: LangChain currently requires AWS IAM credentials (not Bedrock API keys)")
        
        aws_region = st.text_input("AWS Region", value="us-east-1")
        aws_access_key = st.text_input("AWS Access Key ID", type="password")
        aws_secret_key = st.text_input("AWS Secret Access Key", type="password")
        
        os.environ["AWS_REGION"] = aws_region
        if aws_access_key:
            os.environ["AWS_ACCESS_KEY_ID"] = aws_access_key
        if aws_secret_key:
            os.environ["AWS_SECRET_ACCESS_KEY"] = aws_secret_key
        
        with st.expander("How to get AWS credentials"):
            st.markdown("""
            1. Go to AWS Console → IAM → Users
            2. Select your user (or create one)
            3. Go to "Security credentials" tab
            4. Click "Create access key"
            5. Choose "Application running outside AWS"
            6. Copy the Access Key ID and Secret Access Key
            
            **Important**: Ensure your IAM user has the `AmazonBedrockFullAccess` policy attached.
            """)

    elif llm_provider == "Gemini":
        api_key = st.text_input("Gemini API Key", type="password")
        if api_key:
            os.environ["GOOGLE_API_KEY"] = api_key
            os.environ["LLM_TYPE"] = "gemini"
    else:
        os.environ["LLM_TYPE"] = "mock"
        
    st.divider()
    
    # Contract Management Section
    st.header("📄 Contract Management")
    
    with st.expander("Upload Master Service Agreement"):
        msa_file = st.file_uploader("Upload MSA (PDF/TXT)", type=["pdf", "txt"], key="msa_upload")
        
        # Initialize session state
        if 'extracted_contract' not in st.session_state:
            st.session_state.extracted_contract = None
        
        if msa_file is not None:
            # Extract text from uploaded file
            msa_text = ""
            if msa_file.type == "application/pdf":
                try:
                    from pypdf import PdfReader
                    reader = PdfReader(msa_file)
                    for page in reader.pages:
                        msa_text += page.extract_text() + "\n"
                    st.success("PDF text extracted successfully!")
                except Exception as e:
                    st.error(f"Error reading PDF: {e}")
            else:
                msa_text = msa_file.read().decode("utf-8")
            
            # Step 1: Extract contract details
            if msa_text and st.button("Extract Contract Details"):
                with st.spinner("Extracting contract information..."):
                    from agents.msa_extractor import msa_extractor_agent
                    
                    # Extract contract details
                    contract_data = msa_extractor_agent(msa_text)
                    st.session_state.extracted_contract = contract_data
                    st.rerun()
            
            # Step 2: Show extracted data and allow adding to database
            if st.session_state.extracted_contract:
                st.markdown("**Extracted Contract Data:**")
                st.json(st.session_state.extracted_contract)
                
                if st.button("Add to Contract Database"):
                    from contract_store import Contract, get_contract_graph, save_contracts
                    
                    contract = Contract(**st.session_state.extracted_contract)
                    graph = get_contract_graph()
                    graph.add_contract(contract)
                    save_contracts()
                    st.success(f"✅ Contract for '{contract.vendor_name}' added to database!")
                    st.session_state.extracted_contract = None  # Clear after adding
                    st.rerun()
    
    # Show existing contracts
    with st.expander("View Stored Contracts"):
        from contract_store import get_contract_graph
        graph = get_contract_graph()
        contracts = graph.list_contracts()
        
        if contracts:
            for contract in contracts:
                st.markdown(f"**{contract.vendor_name}**")
                st.text(f"Contract ID: {contract.contract_id}")
                st.text(f"Valid: {contract.start_date} to {contract.end_date}")
                try:
                    max_amt = f"${float(contract.max_amount):,.2f}"
                except (ValueError, TypeError):
                    max_amt = str(contract.max_amount)
                st.text(f"Max Amount: {max_amt}")
                st.text(f"Payment Terms: {contract.payment_terms}")
                st.divider()
        else:
            st.info("No contracts stored yet. Upload an MSA to get started!")
    
    # Graph Visualization
    with st.expander("📊 Contract Knowledge Graph"):
        from contract_store import get_contract_graph
        graph = get_contract_graph()
        contracts = graph.list_contracts()
        
        if contracts:
            st.markdown("**Storage Location:**")
            st.code("contracts.json (in project root directory)")
            
            st.markdown("**Graph Structure:**")
            st.markdown("""
            ```
            Contract Graph
            ├── Vendor 1 → Contract → Terms/Limits
            ├── Vendor 2 → Contract → Terms/Limits
            └── Vendor N → Contract → Terms/Limits
            ```
            """)
            
            st.markdown("**Relationships:**")
            for contract in contracts:
                try:
                    max_amt_str = f"${float(contract.max_amount):,.2f}"
                except (ValueError, TypeError):
                    max_amt_str = str(contract.max_amount)
                
                st.markdown(f"""
                - **{contract.vendor_name}**
                  - Contract: `{contract.contract_id}`
                  - Period: `{contract.start_date}` → `{contract.end_date}`
                  - Max Amount: `{max_amt_str}`
                  - Services: `{', '.join(contract.approved_services[:3])}{'...' if len(contract.approved_services) > 3 else ''}`
                """)
            
            # Show raw JSON structure
            with st.expander("View Raw Graph Data"):
                st.json({
                    "total_contracts": len(contracts),
                    "storage_file": "contracts.json",
                    "contracts": [
                        {
                            "vendor": c.vendor_name,
                            "contract_id": c.contract_id,
                            "validity": f"{c.start_date} to {c.end_date}",
                            "max_amount": c.max_amount,
                            "services": c.approved_services
                        } for c in contracts
                    ]
                })
        else:
            st.info("No contracts in graph yet. Upload an MSA to build the knowledge graph!")
    
    st.divider()
    st.markdown("This demo simulates an agentic workflow for invoice processing.")

# Main Input Area
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Input Invoice")
    input_method = st.radio("Input Method", ["Text", "Sample Invoice", "Upload File"])
    
    invoice_text = ""
    if input_method == "Sample Invoice":
        invoice_text = """
        INVOICE #INV-2024-001
        Date: 2024-11-19
        Vendor: Acme Corp
        
        Bill To: Client Inc
        
        Items:
        1. Consulting Services - $1000.00
        2. Software License - $500.00
        
        Total: $1500.00
        """
    elif input_method == "Upload File":
        uploaded_file = st.file_uploader("Choose a PDF or Text file", type=["pdf", "txt"])
        if uploaded_file is not None:
            if uploaded_file.type == "application/pdf":
                try:
                    reader = PdfReader(uploaded_file)
                    for page in reader.pages:
                        invoice_text += page.extract_text() + "\n"
                    st.success("PDF text extracted successfully!")
                except Exception as e:
                    st.error(f"Error reading PDF: {e}")
            else:
                invoice_text = uploaded_file.read().decode("utf-8")
        
    raw_input = st.text_area("Invoice Text", value=invoice_text, height=300)
    
    process_btn = st.button("Process Invoice", type="primary")

# Results Area
with col2:
    st.subheader("Agent Workflow Status")
    
    if process_btn and raw_input:
        status_container = st.container()
        
        # Initialize State
        initial_state = {
            "raw_input": raw_input,
            "extracted_data": {},
            "invoice_status": "PENDING",
            "contract_status": "PENDING",
            "validation_results": [],
            "risk_score": 0.0,
            "final_summary": "",
            "messages": []
        }
        
        # Run Graph
        print(f"Starting processing for input length: {len(raw_input)}")
        app = create_graph()
        
        final_state = initial_state
        
        # Use st.status for a better visual experience
        with st.status("🚀 Starting Agent Workflow...", expanded=True) as status:
            try:
                print("Invoking graph stream...")
                for output in app.stream(initial_state):
                    for node_name, state_update in output.items():
                        print(f"Node completed: {node_name}")
                        
                        # Update the status label to show which agent is working
                        agent_name = node_name.replace("_", " ").title()
                        status.update(label=f"🤖 Agent Active: {agent_name} Agent", state="running")
                        
                        # Update final state
                        final_state.update(state_update)
                        
                        # Show the latest message from this node
                        if "messages" in state_update and state_update["messages"]:
                            latest_msg = state_update["messages"][-1]
                            st.write(f"**{agent_name}**: {latest_msg}")
                            
                status.update(label="✅ Workflow Completed!", state="complete", expanded=False)
                
                # Save results to session state for dashboard page
                st.session_state.last_processing_result = final_state
                
                # Display Results
                st.success("✅ Processing Complete!")
                
                # Link to detailed dashboard
                st.info("👉 **View detailed agent analysis on the [Agent Dashboard](📊_Agent_Dashboard) page** (check sidebar)")
                
                st.markdown("#### Quick Summary")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Invoice Status", final_state.get("invoice_status", "UNKNOWN"))
                
                with col2:
                    st.metric("Contract Status", final_state.get("contract_status", "UNKNOWN"))
                
                with col3:
                    score = final_state.get("risk_score", 0)
                    risk_label = "Low" if score < 30 else "Medium" if score < 60 else "High"
                    st.metric("Risk Level", risk_label, f"{score}/100")
                
                st.markdown("#### Extracted Data")
                st.json(final_state["extracted_data"])
                    
                st.markdown("#### Final Summary")
                st.markdown(final_state["final_summary"])
                
            except Exception as e:
                import traceback
                err_msg = traceback.format_exc()
                print(f"ERROR: {err_msg}")
                status.update(label="❌ Workflow Failed", state="error")
                st.error(f"An error occurred: {str(e)}")
                with st.expander("Error Details"):
                    st.code(err_msg)

