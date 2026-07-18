# Health Check

Manual check:
```bash
curl -s -o /dev/null -w "%{http_code}" http://<host>:5000/
```
Expect `200`. No automated healthcheck currently defined.
