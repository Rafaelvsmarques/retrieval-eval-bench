from typing import Annotated
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from metrics import Case, evaluate

app=FastAPI(title="Retrieval Eval Bench",version="1.0.0")
Identifier=Annotated[str,StringConstraints(strip_whitespace=True,min_length=1,max_length=100)]
class CaseInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    query_id:Identifier
    relevant:list[Identifier]=Field(min_length=1,max_length=100)
    baseline:list[Identifier]=Field(max_length=100)
    candidate:list[Identifier]=Field(max_length=100)
    citations:list[Identifier]=Field(default_factory=list,max_length=100)
class EvalInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    k:int=Field(ge=1,le=100,strict=True)
    cases:list[CaseInput]=Field(min_length=1,max_length=250)

@app.get("/",include_in_schema=False)
def index():
    return FileResponse(Path(__file__).parent/"web"/"index.html")

@app.post("/api/evaluate")
def run_evaluation(payload:EvalInput):
    cases=[Case(c.query_id,tuple(c.relevant),tuple(c.baseline),tuple(c.candidate),tuple(c.citations)) for c in payload.cases]
    try:
        return evaluate(cases,payload.k)
    except ValueError as error:
        raise HTTPException(422,str(error)) from error
