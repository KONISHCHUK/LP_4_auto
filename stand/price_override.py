import base64
from contextlib import contextmanager

import simplejson


@contextmanager
def catalog_price(driver, url, name, price):
    """Подмена одного ответа локального каталога только для текущей вкладки."""
    devtools, connection = driver.start_devtools()
    fetch = devtools.fetch
    pattern = fetch.RequestPattern(
        url_pattern=url + "api/products", request_stage=fetch.RequestStage.RESPONSE
    )

    def change_response(event):
        body, encoded = connection.execute(fetch.get_response_body(event.request_id))
        products = simplejson.loads(base64.b64decode(body) if encoded else body, use_decimal=True)
        products[name] = price
        payload = simplejson.dumps(products, use_decimal=True).encode()
        connection.execute(
            fetch.fulfill_request(
                event.request_id,
                response_code=200,
                response_headers=[fetch.HeaderEntry("Content-Type", "application/json")],
                body=base64.b64encode(payload).decode(),
            )
        )

    callback = connection.add_callback(fetch.RequestPaused, change_response)
    connection.execute(fetch.enable(patterns=[pattern]))
    try:
        yield
    finally:
        connection.execute(fetch.disable())
        connection.remove_callback(fetch.RequestPaused, callback)
