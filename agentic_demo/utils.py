import os
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_aws import ChatBedrock
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage

class MockLLM(BaseChatModel):
    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        return AIMessage(content="Mock response")
    
    @property
    def _llm_type(self):
        return "mock"

def get_llm() -> BaseChatModel:
    llm_type = os.getenv("LLM_TYPE", "mock").lower()
    
    if llm_type == "openai":
        return ChatOpenAI(model="gpt-4o")
    elif llm_type == "bedrock":
        return ChatBedrock(
            model_id="anthropic.claude-3-sonnet-20240229-v1:0",
            region_name=os.getenv("AWS_REGION", "us-east-1")
        )
    elif llm_type == "gemini":
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            max_retries=1,
            request_timeout=30,
            transport="rest"
        )
    else:
        # Return a mock LLM or a simple echo for testing if no keys
        return MockLLM()
