from app.answer import answer
from app.retriever import search


def test_search_returns_results():
    assert len(search("gear pump price", k=5)) == 5


def test_answer_returns_text():
    assert isinstance(answer("What is the warranty period?"), str)
