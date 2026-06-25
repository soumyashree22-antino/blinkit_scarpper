import pytest
from scrapper_ai import client
import pytest_asyncio

@pytest.mark.asyncio
async def test_client_smoke():
    """
    Real network smoke test to ensure we can hit Blinkit.
    This asserts 200 OK and presence of product snippets.
    """
    # Fetch just the first page to save time
    pages = await client.fetch_pages()
    
    # Assert we got at least one page
    assert len(pages) > 0
    
    first_page = pages[0]
    snippets = first_page.get("response", {}).get("snippets", [])
    
    assert len(snippets) > 0
    
    # Make sure at least some snippets are product_card_snippet_type_2
    has_product = any(s.get("widget_type") == "product_card_snippet_type_2" for s in snippets)
    assert has_product, "No product cards found in the response."
