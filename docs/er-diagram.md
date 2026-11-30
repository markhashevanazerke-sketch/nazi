# Деректер моделі (ER-диаграмма)

**Жоба:** Қадам — қазақ тілін үйренуге арналған курс платформасы  
**Ескерту:** Барлық кестелер тек **Must (M)** хикаяларынан (`US-1` – `US-4`) алынған. Аутентификация Keycloak арқылы орындалады, сондықтан `users` кестесінде `password` немесе хэш сақталмайды.

## Кестелер тізімі

1. **`users`** — жүйе пайдаланушылары (`student`, `teacher`).
   - `id` (PK)
   - `keycloak_sub` (string, unique) — Keycloak пайдаланушы идентификаторы
   - `email` (string, unique)
   - `full_name` (string)
   - `role` (string) — `student` немесе `teacher`
   - `created_at` (timestamp)

2. **`lessons`** — оқу сабақтары (`US-1`, `US-2`).
   - `id` (PK)
   - `user_id` (FK → `users.id`) — сабақты жасаған оқытушы
   - `title` (string)
   - `content` (text)
   - `created_at` (timestamp)

3. **`tasks`** — сабақ ішіндегі тапсырмалар (`US-1`, `US-2`, `US-3`).
   - `id` (PK)
   - `lesson_id` (FK → `lessons.id`)
   - `prompt_text` (text) — тапсырма мәтіні
   - `expected_rule` (text) — тексерілетін грамматикалық ереже
   - `created_at` (timestamp)

4. **`submissions`** — оқушылардың тапсырмаға жіберген жауаптары мен AI кері байланысы (`US-3`, `US-4`).
   - `id` (PK)
   - `task_id` (FK → `tasks.id`)
   - `user_id` (FK → `users.id`) — жауап жіберген оқушы
   - `answer_text` (text)
   - `ai_feedback` (text) — Ollama қайтарған түсіндірме
   - `is_correct` (boolean)
   - `created_at` (timestamp)

## Mermaid ER-диаграмма

```mermaid
erDiagram
    users ||--o{ lessons : "creates"
    users ||--o{ submissions : "submits"
    lessons ||--o{ tasks : "contains"
    tasks ||--o{ submissions : "receives"

    users {
        int id PK
        string keycloak_sub UK
        string email UK
        string full_name
        string role
        timestamp created_at
    }

    lessons {
        int id PK
        int user_id FK
        string title
        text content
        timestamp created_at
    }

    tasks {
        int id PK
        int lesson_id FK
        text prompt_text
        text expected_rule
        timestamp created_at
    }

    submissions {
        int id PK
        int task_id FK
        int user_id FK
        text answer_text
        text ai_feedback
        boolean is_correct
        timestamp created_at
    }
```
