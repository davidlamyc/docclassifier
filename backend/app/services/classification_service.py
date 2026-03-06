import json
from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from app.core.config import settings
from app.models.classification import Classification, FieldSchema
from app.models.document import TrainingDocument

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


# async def find_similar_documents(
#     db: AsyncSession,
#     embedding: list[float],
#     top_k: int = 3
# ) -> list[TrainingDocument]:
#     """Find top-k most similar training documents using pgvector cosine similarity."""
#     embedding_str = "[" + ",".join(str(x) for x in embedding) + "]"
#     result = await db.execute(
#         text("""
#             SELECT id, classification_id, filename, raw_text,
#                    1 - (embedding <=> :emb::vector) AS similarity
#             FROM training_documents
#             WHERE embedding IS NOT NULL
#             ORDER BY embedding <=> :emb::vector
#             LIMIT :k
#         """),
#         {"emb": embedding_str, "k": top_k}
#     )
#     rows = result.fetchall()
#     return rows

async def find_similar_documents(
    db: AsyncSession,
    embedding: list[float],
    top_k: int = 3
) -> list:
    embedding_str = "[" + ",".join(str(x) for x in embedding) + "]"
    result = await db.execute(
        text("""
            SELECT id, classification_id, filename, raw_text,
                   1 - (embedding <=> CAST(:emb AS vector)) AS similarity
            FROM training_documents
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> CAST(:emb AS vector)
            LIMIT :k
        """),
        {"emb": embedding_str, "k": top_k}
    )
    return result.fetchall()


async def classify_and_extract(
    db: AsyncSession,
    document_text: str,
    document_embedding: list[float],
) -> dict:
    """
    Core engine: retrieves few-shot examples, builds prompt,
    calls GPT-4o, returns structured classification + extracted fields.
    """
    # 1. Load all classifications with their field schemas
    classifications_result = await db.execute(
        select(Classification).where(Classification.field_schemas != None)
    )
    all_classifications = classifications_result.scalars().all()

    if not all_classifications:
        return {
            "predicted_classification": None,
            "confidence_reasoning": "No classifications have been configured yet.",
            "extracted_fields": {}
        }

    # 2. Find similar training documents for few-shot examples
    similar_docs = await find_similar_documents(db, document_embedding, top_k=settings.SIMILARITY_TOP_K)

    # 3. Build the classifications description block
    classifications_block = []
    field_schemas_map = {}
    for cls in all_classifications:
        schemas = await db.execute(
            select(FieldSchema).where(FieldSchema.classification_id == cls.id)
        )
        fields = schemas.scalars().all()
        field_schemas_map[cls.name] = fields

        field_list = ", ".join(
            f'"{f.field_name}" ({f.field_type}): {f.description or ""}' for f in fields
        ) or "no specific fields"

        classifications_block.append(
            f'- Classification: "{cls.name}"\n'
            f'  Keywords: {", ".join(cls.keywords)}\n'
            f'  Description: {cls.description or "N/A"}\n'
            f'  Fields to extract: {field_list}'
        )

    classifications_text = "\n\n".join(classifications_block)

    # 4. Build few-shot examples block
    few_shot_block = ""
    if similar_docs:
        examples = []
        for row in similar_docs:
            # Get classification name
            cls_result = await db.execute(
                select(Classification).where(Classification.id == row.classification_id)
            )
            cls = cls_result.scalar_one_or_none()
            cls_name = cls.name if cls else "Unknown"
            snippet = row.raw_text[:800].replace("\n", " ")
            examples.append(f'Document snippet: "{snippet}..."\nClassification: {cls_name}')

        few_shot_block = "\n\n".join(examples)

    # 5. Build the full prompt
    system_prompt = """You are a document classification and field extraction engine.
You will be given:
1. A list of possible document classifications with their keywords and fields to extract
2. Example documents and their correct classifications (for reference)
3. A new document to classify and extract fields from

You must respond ONLY with a valid JSON object in this exact format:
{
  "predicted_classification": "<classification name>",
  "confidence_reasoning": "<1-2 sentence explanation of why this classification was chosen>",
  "extracted_fields": {
    "<field_name>": "<extracted value or null if not found>",
    ...
  }
}

Do not include any text outside the JSON object."""

    user_prompt = f"""## Available Classifications

{classifications_text}

## Example Documents (for reference)

{few_shot_block if few_shot_block else "No examples available yet."}

## New Document to Classify

{document_text[:6000]}

Classify this document and extract all relevant fields based on its classification.
Return only the JSON response."""

    # 6. Call GPT-4o
    response = await client.chat.completions.create(
        model=settings.CHAT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    raw_json = response.choices[0].message.content
    result = json.loads(raw_json)

    return {
        "predicted_classification": result.get("predicted_classification"),
        "confidence_reasoning": result.get("confidence_reasoning"),
        "extracted_fields": result.get("extracted_fields", {})
    }
