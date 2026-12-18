# ORBIT server-to-server stock import

Endpoint: `GET https://YOUR-SUPPLIER-DOMAIN/api/orbit/available-mails/`

Header: `Authorization: Bearer <ORBIT_SYNC_TOKEN>`

Example inside ORBIT backend (never browser JavaScript):

```python
import os
import requests

def fetch_supplier_mail_stock():
    response = requests.get(
        os.environ["SUPPLIER_HUB_API_URL"] + "/api/orbit/available-mails/",
        headers={"Authorization": f"Bearer {os.environ['SUPPLIER_HUB_SYNC_TOKEN']}"},
        timeout=20,
    )
    response.raise_for_status()
    return response.json()["items"]
```

Map each item into ORBIT's existing Mail product and stock/fulfilment model. Use `supplier_reference` as an idempotency key to prevent duplicates. This endpoint is read-only; it does not mark stock sold. Add an authenticated acknowledgement workflow in ORBIT before implementing automatic stock status updates.

Render environment variables in ORBIT:
- `SUPPLIER_HUB_API_URL=https://your-supplier-domain.onrender.com`
- `SUPPLIER_HUB_SYNC_TOKEN=<same value as supplier hub ORBIT_SYNC_TOKEN>`

Security: keep the token server-side, use HTTPS, do not log response bodies (they contain credentials), and encrypt imported credentials in ORBIT too.
