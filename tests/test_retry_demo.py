import pytest


@pytest.mark.retry_demo
@pytest.mark.flaky(reruns=1)
def test_fails_on_first_attempt(request):
    """Имитация нестабильного теста: первая попытка падает, повторная проходит."""
    assert request.node.execution_count > 1, "первая попытка падает намеренно"
