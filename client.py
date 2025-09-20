# server.py
from fastapi import FastAPI
from contextlib import asynccontextmanager

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import uvicorn
from agents import trace

# MCP imports
from agents import Agent, Runner
from agents.model_settings import ModelSettings
from agents.mcp import MCPServerStreamableHttp
from src.model.model import NotesList

from src.model.model import NoteQuery

BASE_DIR = Path(__file__).resolve().parent


# Lifespan context
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize MCP server
    app.state.mcp_server = MCPServerStreamableHttp(
        name="Notes MCP Server",
        params={"url": "http://0.0.0.0:8000/mcp/notes", "timeout": 10},
        cache_tools_list=True,
        max_retry_attempts=3,
    )
    await app.state.mcp_server.connect()

    # Initialize Agent
    app.state.agent = Agent(
        model="gpt-5",
        name="Notes Assistant",
        mcp_servers=[app.state.mcp_server],
        model_settings=ModelSettings(tool_choice="required"),
        instructions="You help manage notes using the MCP server tools for CRUD operations.",
        output_type=NotesList,
    )

    yield  # Hand over control to the app


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


# Serve index.html
@app.get("/")
async def index():
    return FileResponse(BASE_DIR / "static" / "index.html")


# MCP notes tool endpoint
@app.post("/tool/notes")
async def notes_tool(nq: NoteQuery):
    with trace("notes mcp"):
        result = await Runner.run(app.state.agent, input=nq.query)
        return result.final_output


if __name__ == "__main__":
    uvicorn.run("client:app", host="localhost", port=3000, reload=True)
