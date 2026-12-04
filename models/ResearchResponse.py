from pydantic import BaseModel
from typing import List

# Below is the Reponse Model to an LLM prompt
# We can choose which attribute to be displayed
class ResearchResponse(BaseModel):
    topic: str
    summary: str
    sources: List[str]
    tools_used: List[str]