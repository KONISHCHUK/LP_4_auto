import pytest

from data.login_data import LoginDataProvider
from data.products import PRODUCTS_COUNT


@pytest.mark.live
@pytest.mark.regression
@pytest.mark.parametrize("case", LoginDataProvider.cases())
def test_login_with_user(case, login, settings, pm):
    result = login.login(case.username, settings.password)
    if case.error:
        assert result is login
        assert result.is_error_displayed()
        assert result.get_error_message() == case.error
    else:
        assert result is pm.get_inventory_page()
        images = result.image_sources()
        assert len(images) == PRODUCTS_COUNT
        assert len(set(images)) == (1 if case.broken_images else PRODUCTS_COUNT)
