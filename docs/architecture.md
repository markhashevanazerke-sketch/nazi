# Жүйе архитектурасы

**Жоба:** Қадам — қазақ тілін үйренуге арналған курс платформасы  
**Архитектуралық стиль:** Бір әзірлеушіге арналған қатаң монолит (микросервистер, хабарлама брокерлері және Kubernetes қолданылмайды).

## Компоненттер схемасы

```mermaid
flowchart LR
    Browser["Браузер (Пайдаланушы)"] -->|"HTTPS / UI"| Frontend["Frontend (Next.js)"]
    Browser -->|"OIDC кіру"| Keycloak["Keycloak (Аутентификация және рөлдер)"]
    Frontend -->|"REST API + JWT"| Backend["Backend (FastAPI монолит)"]
    Backend -->|"JWT тексеру (JWKS)"| Keycloak
    Backend -->|"SQL (SQLAlchemy 2)"| DB["PostgreSQL (users, lessons, tasks, submissions)"]
    Backend -->|"HTTP /api/generate (US-3)"| Ollama["Ollama (Жергілікті LLM)"]
```

## Компоненттер кестесі

| Компонент | Технология | Міндеті (MVP) | Байланысты Story / Кестелер |
| :--- | :--- | :--- | :--- |
| **Браузер** | Веб-браузер | Оқушы (`student`) мен оқытушының (`teacher`) интерфейспен жұмысы | `US-1` – `US-4` |
| **Frontend** | Next.js | Сабақтарды, тапсырмаларды, жауап жіберу формасын және AI кері байланысын көрсету | `US-1` – `US-4` |
| **Backend** | FastAPI | Бизнес-логика, рөлдік қолжетімділікті тексеру, REST API (`/api/lessons`, `/api/tasks`, `/api/submissions`) | `US-1` – `US-4` |
| **Дерекқор** | PostgreSQL | Жүйе деректерін сақтау: `users`, `lessons`, `tasks`, `submissions` | `US-1` – `US-4` |
| **Аутентификация** | Keycloak | OIDC кіру/тіркелу, `student` және `teacher` рөлдерін басқару, JWT-токендерді беру | `users` (`US-1` – `US-4`) |
| **AI-компонент** | Ollama | `POST /api/submissions` кезінде оқушы жауабын тексеріп, қазақ тіліндегі қателер бойынша `ai_feedback` қалыптастыру | `US-3` (`submissions`) |
