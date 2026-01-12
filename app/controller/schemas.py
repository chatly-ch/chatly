import uuid
from enum import Enum
from typing import Optional, Literal, Dict, Any, List
from pydantic import BaseModel, Field


class AgentMode(str, Enum):
    REACT = "react"
    PLAN = "plan"
    OPEN_DEEP_RESEARCH = "open_deep_research"


class QueryRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None
    mode: AgentMode = AgentMode.REACT
    type: Literal["feedback"] = None




class Document(BaseModel):
    """Document including document content, document metadata."""

    content: str = Field(default="", description="document text content")

    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="metadata fields",
    )
    chunks: List["Chunk"] = Field(
        default_factory=list,
        description="list of chunks",
    )

    def set_content(self, content: str) -> None:
        """Set document content."""
        self.content = content

    def get_content(self) -> str:
        """Get document content."""
        return self.content

    @classmethod
    def langchain2doc(cls, document):
        """Transform Langchain to Document format."""
        metadata = document.metadata or {}
        return cls(content=document.page_content, metadata=metadata)

    @classmethod
    def doc2langchain(cls, chunk):
        """Transform Document to Langchain format."""
        from langchain.schema import Document as LCDocument

        return LCDocument(page_content=chunk.content, metadata=chunk.metadata)

class Chunk(Document):
    """The chunk document schema.

    Document Chunk including chunk content, chunk metadata, chunk summary, chunk
    relations.
    """

    chunk_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()), description="unique id for the chunk"
    )
    chunk_name: str = Field(default="", description="chunk name")
    content: str = Field(default="", description="chunk text content")

    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="metadata fields",
    )
    score: float = Field(default=0.0, description="chunk text similarity score")
    summary: str = Field(default="", description="chunk text summary")
    separator: str = Field(
        default="\n",
        description="Separator between metadata fields when converting to string.",
    )
    retriever: Optional[str] = Field(default=None, description="retriever name")
    embedding: Optional[List[float]] = Field(
        default=None, description="chunk embedding"
    )



