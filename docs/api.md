# API спецификациясы

**Жоба:** Қадам (`qadam`) — қазақ тілін үйренуге арналған курс платформасы  
**Аутентификация:** Барлық қорғалған эндпоинттар Keycloak Bearer JWT-токені арқылы тексеріледі (`Authorization: Bearer <token>`, audience `qadam-api`).

## Рөлдер матрицасы (9–10-сабақтар)

| Метод | Путь | Жалпы / Аноним | `student` | `teacher` | `admin` | Таблица |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | `200` | `200` | `200` | `200` | — |
| `GET` | `/api/auth/me` | `401` | `200` | `200` | `200` | `users` |
| `GET` | `/api/users` | `401` | `403` | `403` | `200` | `users` |
| `GET` | `/api/users/{id}` | `401` | `403` | `403` | `200` / `404` | `users` |
| `DELETE` | `/api/users/{id}` | `401` | `403` | `403` | `204` (өзі → `400`) | `users` |
| `GET` | `/api/lessons` | `401` | `200` | `200` | `200` | `lessons` |
| `POST` | `/api/lessons` | `401` | `403` | `201` | `201` | `lessons` |
| `GET` | `/api/lessons/{id}` | `401` | `200` / `404` | `200` / `404` | `200` / `404` | `lessons` |
| `PATCH` | `/api/lessons/{id}` | `401` | `403` | `200` (бөтен → `403`) | `200` | `lessons` |
| `DELETE` | `/api/lessons/{id}` | `401` | `403` | `204` (бөтен → `403`) | `204` | `lessons` |
| `POST` | `/api/lessons/{id}/tasks` | `401` | `403` | `201` (бөтен сабақ → `403`) | `201` | `tasks` |
| `PATCH` | `/api/tasks/{id}` | `401` | `403` | `200` (бөтен сабақ → `403`) | `200` | `tasks` |
| `DELETE` | `/api/tasks/{id}` | `401` | `403` | `204` (бөтен сабақ → `403`) | `204` | `tasks` |
| `POST` | `/api/tasks/{id}/submissions` | `401` | `201` | `403` | `403` | `submissions` |
| `GET` | `/api/submissions/me` | `401` | `200` | `403` | `403` | `submissions` |

## Сәйкестік кестесі (`Story → Endpoint → Таблица`)

| Story | Endpoint | Таблица |
| :--- | :--- | :--- |
| `US-1` | `POST /api/lessons`, `POST /api/lessons/{id}/tasks` | `lessons`, `tasks` |
| `US-2` | `GET /api/lessons`, `GET /api/lessons/{id}` | `lessons` |
| `US-3` | `POST /api/tasks/{id}/submissions` | `submissions` |
| `US-4` | `GET /api/submissions/me` | `submissions` |

## HTTP жауап кодтары

| Код | Мағынасы | Қолданылу жағдайы |
| :--- | :--- | :--- |
| `200` | `OK` | `GET` немесе `PATCH` сұранысы сәтті орындалды |
| `201` | `Created` | `POST` арқылы жаңа жазба сәтті құрылды |
| `204` | `No Content` | `DELETE` сұранысы денесіз сәтті орындалды |
| `400` | `Bad Request` | Бизнес-ереже бұзылды (`BadRequestError`) |
| `401` | `Unauthorized` | Keycloak JWT-токені жоқ немесе жарамсыз (`AuthError`) |
| `403` | `Forbidden` | Рөл немесе меншік құқығы жеткіліксіз (`ForbiddenError`) |
| `404` | `Not Found` | Сұралған нысан табылмады (`NotFoundError`) |
| `409` | `Conflict` | Ресурс қақтығысы (`ConflictError`) |
| `422` | `Unprocessable Entity` | Pydantic валидация қатесі |
| `503` | `Service Unavailable` | Keycloak JWKS сервисі қолжетімсіз (`ServiceUnavailableError`) |
