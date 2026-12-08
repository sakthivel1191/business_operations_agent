
from tools.search_knowledge_base import search_knowledge_base

def test_search_knowledge_base():

    result = search_knowledge_base("casual leaves")

    assert result["success"] is True
    assert len(result["results"]) > 0
