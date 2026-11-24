| Route                    | No token | Bad token | Valid non-admin |
|--------------------------|----------|-----------|-----------------|
| GET /admin/server-health | 401      | 401       | 403             |
| POST /sales              | 401      | 401       | 200             |
| GET /profile             | 401      | 401       | 200             |
| PUT /profile             | 401      | 401       | 200             |

GET /admin/server-health
- No token: authentication
- Bad token: authentication
- Valid non-admin: authorization

POST /sales
- No token: authentication
- Bad token: authentication

GET /profile
- No token: authentication
- Bad token: authentication

PUT /profile
- No token: authentication
- Bad token: authorization