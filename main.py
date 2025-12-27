from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint
from fastapi import FastAPI
from lego_issuer.agent import root_agent
from dotenv import load_dotenv

load_dotenv()

adk_agent = ADKAgent(adk_agent=root_agent, app_name="agents", user_id="user_12345", session_timeout_seconds=3600,
                     use_in_memory_services=True, )


app = FastAPI(title="Lego issuer", description="Lego issuer")

add_adk_fastapi_endpoint(app, adk_agent, path="/")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)