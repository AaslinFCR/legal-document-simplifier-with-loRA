from app.services.retrieval import Retriever, chunk_text
from app.services.simplifier import extract_entities, simplify_document


def test_extract_entities_finds_legal_details() -> None:
    text = "Petition under Section 13B of the Hindu Marriage Act, 1955. Maintenance is Rs. 25,000 from 12/02/2024."
    entities = extract_entities(text)
    assert "12/02/2024" in entities["dates"]
    assert "Rs. 25,000" in entities["amounts"]
    assert any("Section 13B" in reference for reference in entities["legal_references"])


def test_simplify_document_returns_sections() -> None:
    result = simplify_document("The petitioner seeks custody and maintenance under Section 125 CrPC.")
    assert "Plain-language explanation" in result["simplified_text"]
    assert result["key_points"]
    assert result["warnings"]


def test_retriever_finds_relevant_document() -> None:
    documents = ["Custody depends on child welfare.", "A sale deed transfers property."]
    retriever = Retriever(documents)
    results = retriever.search("child custody welfare")
    assert results
    assert "Custody" in results[0].text


def test_chunk_text_splits_long_text() -> None:
    chunks = chunk_text("Sentence one. " * 80, max_words=20)
    assert len(chunks) > 1
