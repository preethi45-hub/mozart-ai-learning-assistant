
import os
import json
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_PATH)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        f"GEMINI_API_KEY not found. Check: {ENV_PATH}"
    )

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


# ==========================================
# DETECT WORKFLOW QUESTIONS
# ==========================================

def is_workflow_question(question):

    keywords = [
        "workflow",
        "flowchart",
        "process",
        "stages",
        "steps",
        "step by step",
        "how does",
        "how do",
        "how it works",
        "process flow",
        "end to end"
    ]

    question = question.lower()

    return any(word in question for word in keywords)


# ==========================================
# SAFE TEXT FOR MERMAID
# ==========================================

def clean_mermaid_label(value):

    value = str(value or "").strip()

    value = (
        value.replace("&", "and")
             .replace('"', "'")
             .replace("|", "/")
             .replace("<", "")
             .replace(">", "")
             .replace("{", "(")
             .replace("}", ")")
             .replace("[", "(")
             .replace("]", ")")
             .replace("\n", " ")
             .replace("\r", " ")
    )

    return value


# ==========================================
# GENERATE WORKFLOW DATA
# ==========================================

def generate_workflow(context, question):

    prompt = f"""
You are a workflow extraction engine for Mozart AI.

Read the supplied document context and extract
the documented workflow into structured JSON.

IMPORTANT:
The document does NOT need to contain a visual flowchart.
Extract workflow stages from written descriptions.

Use ONLY documented information.
Never invent stages, roles, actions or transitions.

Return ONLY valid JSON.

Required structure:

{{
    "nodes": [
        {{
            "id": "A",
            "label": "Stage name",
            "role": "Responsible role",
            "type": "process"
        }}
    ],
    "edges": [
        {{
            "from": "A",
            "to": "B",
            "label": "Next"
        }}
    ]
}}

Allowed node types:
- start
- process
- decision
- pending
- underwriting
- outcome

Rules:

1. Give every node a unique ID using letters.
2. Keep node labels short and readable.
3. Include documented decision branches.
4. Include documented return paths.
5. Include the actual documented responsibilities.
6. Follow the correct workflow sequence.
7. Include a start and ending stage only when supported.
8. Do not add unsupported outcomes.
9. Connect every transition using valid node IDs.
10. Include STP and NSTP branches when documented.
11. Include underwriting decisions when documented.
12. Include pendency return paths when documented.
13. Do not invent a workflow to fill missing information.
14. Return an empty nodes array if context is insufficient.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    raw = (response.text or "").strip()

    # Remove JSON code fences
    raw = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        raw,
        flags=re.IGNORECASE
    ).strip()

    try:

        data = json.loads(raw)

        if not isinstance(data, dict):
            return None

        nodes = data.get("nodes")
        edges = data.get("edges")

        if not isinstance(nodes, list):
            return None

        if not isinstance(edges, list):
            return None

        return data

    except (json.JSONDecodeError, TypeError):

        print("Workflow JSON could not be parsed.")

        return None


# ==========================================
# CONVERT WORKFLOW JSON TO MERMAID
# ==========================================

def generate_mermaid(workflow):

    if not workflow:
        return ""

    nodes = workflow.get("nodes", [])
    edges = workflow.get("edges", [])

    if not nodes or not edges:
        return ""

    valid_types = {
        "start",
        "process",
        "decision",
        "pending",
        "underwriting",
        "outcome"
    }

    # Validate node IDs
    valid_ids = set()

    for node in nodes:

        if not isinstance(node, dict):
            continue

        node_id = str(node.get("id", "")).strip()

        if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", node_id):
            valid_ids.add(node_id)

    if not valid_ids:
        return ""

    lines = ["flowchart TD"]

    # --------------------------------------
    # CREATE WORKFLOW NODES
    # --------------------------------------

    for node in nodes:

        if not isinstance(node, dict):
            continue

        node_id = str(node.get("id", "")).strip()

        if node_id not in valid_ids:
            continue

        label = clean_mermaid_label(
            node.get("label", "Stage")
        )

        role = clean_mermaid_label(
            node.get("role", "")
        )

        node_type = node.get("type", "process")

        if node_type not in valid_types:
            node_type = "process"

        if role:
            label = f"{label} - {role}"

        # Decision node
        if node_type == "decision":

            lines.append(
                f'    {node_id}{{{{"{label}"}}}}'
            )

        # Start and outcome nodes
        elif node_type in ["start", "outcome"]:

            lines.append(
                f'    {node_id}(["{label}"])'
            )

        # Normal process nodes
        else:

            lines.append(
                f'    {node_id}["{label}"]'
            )

    # --------------------------------------
    # CREATE WORKFLOW CONNECTIONS
    # --------------------------------------

    for edge in edges:

        if not isinstance(edge, dict):
            continue

        source = str(edge.get("from", "")).strip()
        target = str(edge.get("to", "")).strip()

        if source not in valid_ids:
            continue

        if target not in valid_ids:
            continue

        label = clean_mermaid_label(
            edge.get("label", "")
        )

        if label:

            # Quoted edge labels support parentheses
            lines.append(
                f'    {source} -->|"{label}"| {target}'
            )

        else:

            lines.append(
                f"    {source} --> {target}"
            )

    # --------------------------------------
    # PROFESSIONAL COLOUR STYLING
    # --------------------------------------

    lines.extend([

        "",

        "    classDef start fill:#17365D,stroke:#17365D,color:#FFFFFF,stroke-width:2px",

        "    classDef process fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px",

        "    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:2px",

        "    classDef pending fill:#FFEDD5,stroke:#EA580C,color:#9A3412,stroke-width:2px",

        "    classDef underwriting fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95,stroke-width:2px",

        "    classDef outcome fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:2px"

    ])

    # Apply colours to nodes
    for node in nodes:

        if not isinstance(node, dict):
            continue

        node_id = str(node.get("id", "")).strip()

        node_type = node.get("type", "process")

        if (
            node_id in valid_ids
            and node_type in valid_types
        ):

            lines.append(
                f"    class {node_id} {node_type}"
            )

    return "\n".join(lines)


# ==========================================
# GENERATE NORMAL EXPLANATION
# ==========================================

def generate_explanation(question, context):

    prompt = f"""
You are Mozart AI, a professional learning assistant
for new interns learning the Mozart platform.

Explain the answer using ONLY the supplied document context.

RULES:

- Use beginner-friendly language.
- Never invent product features or processes.
- Explain technical terms simply.
- Use clear headings and numbered lists.
- Do not display document names or page numbers.
- Do not include a Sources section.
- For workflow questions, explain documented stages
  and responsibilities clearly.
- Do not write Mermaid code in this section.
- If information is missing, clearly acknowledge it.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

ANSWER:
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return (
        response.text
        or "I couldn't generate an explanation."
    )


# ==========================================
# MAIN ANSWER FUNCTION
# ==========================================

def generate_answer(question, context):

    # Generate the beginner-friendly explanation
    explanation = generate_explanation(
        question,
        context
    )

    # Normal questions do not need a diagram
    if not is_workflow_question(question):

        return explanation

    # Extract workflow structure
    workflow = generate_workflow(
        context,
        question
    )

    # Convert structured data to Mermaid
    mermaid_code = generate_mermaid(
        workflow
    )

    # Handle insufficient workflow information
    if not mermaid_code:

        return (
            explanation
            + "\n\n### Visual Workflow\n\n"
            + "The available document context does not contain "
              "enough structured workflow information to "
              "generate a reliable diagram."
        )

    # Final answer with visual workflow
    final_answer = (
        explanation
        + "\n\n### Visual Workflow\n\n"
        + "```mermaid\n"
        + mermaid_code
        + "\n```"
    )

    return final_answer
