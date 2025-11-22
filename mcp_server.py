from doctest import debug_script

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "plan1.md": "The plan doesn't outline the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}


@mcp.tool(
    name="read_doc", description="Read the given document and return its contents"
)
def read_doc(doc_id: str = Field(description="The ID of the document to read")):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found")
    return docs[doc_id]


@mcp.tool(name="edit_doc", description="Edit the given document")
def edit_doc(
    doc_id: str = Field(description="The ID of the document to edit"),
    content: str = Field(description="The new content of the document"),
):
    if doc_id not in docs.keys():
        raise ValueError(f"Document with ID '{doc_id}' not found")
    docs[doc_id] = content


@mcp.tool(name="write_doc", description="Write a new document")
def write_doc(
    doc_id: str = Field(description="The ID of the document to write"),
    content: str = Field(description="The content of the document"),
):
    if doc_id in docs.keys():
        raise ValueError(f"Document with ID '{doc_id}' already exists")
    docs[doc_id] = content


@mcp.resource("docs://documents", mime_type="application/json")
def list_docs() -> list[str]:
    return list(docs.keys())


@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs.keys():
        raise ValueError(f"Document with ID '{doc_id}' not found")
    return docs[doc_id]


@mcp.prompt(name="format", description="Format the given document in markdown format")
def format_doc(
    doc_id: str = Field(description="The ID of the document to format"),
) -> list[base.Message]:
    if doc_id not in docs.keys():
        raise ValueError(f"Document with ID '{doc_id}' not found")
    prompt = f"Format the document with ID {doc_id} in markdown format, use the edit_document tool to edit the document"
    return [base.Message(role="user", content=prompt)]


@mcp.prompt(name="summarize", description="Summarize the given document")
def summarize_doc(
    doc_id: str = Field(description="The ID of the document to summarize"),
) -> list[base.Message]:
    if doc_id not in docs.keys():
        raise ValueError(f"Document with ID '{doc_id}' not found")
    prompt = f"Summarize the document with ID {doc_id}"
    return [base.Message(role="user", content=prompt)]


if __name__ == "__main__":
    mcp.run(transport="stdio")
