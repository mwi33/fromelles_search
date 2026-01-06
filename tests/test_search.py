import pytest
from fromelles_search.core.search import SearchParams, build_search_query

def test_requires_surname():
    with pytest.raises(ValueError):
        build_search_query(SearchParams(surname=""))

def test_initial_patterns():
    sql, params = build_search_query(SearchParams(surname="Smith", first_initial="J"))
    assert "Smith J%" in params and "SmithJ%" in params
