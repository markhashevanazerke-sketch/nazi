from collections.abc import Callable

from fastapi.testclient import TestClient


def test_lessons_tasks_and_submissions_flow(
    client: TestClient,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    admin_headers = make_auth_headers(
        sub="kc-admin",
        email="admin@demo.kz",
        roles=["admin"],
    )
    teacher1_headers = make_auth_headers(
        sub="kc-teacher-1",
        email="teacher1@demo.kz",
        roles=["teacher"],
    )
    teacher2_headers = make_auth_headers(
        sub="kc-teacher-2",
        email="teacher2@demo.kz",
        roles=["teacher"],
    )
    student_headers = make_auth_headers(
        sub="kc-student",
        email="student@demo.kz",
        roles=["student"],
    )

    # unauthenticated -> 401
    assert client.get("/api/lessons").status_code == 401

    # student cannot create lesson -> 403
    assert (
        client.post(
            "/api/lessons",
            headers=student_headers,
            json={"title": "Сабақ 1", "content": "Мәтін"},
        ).status_code
        == 403
    )

    # invalid lesson -> 422
    assert (
        client.post(
            "/api/lessons",
            headers=teacher1_headers,
            json={"title": "", "content": "Мәтін"},
        ).status_code
        == 422
    )

    # teacher1 creates lesson -> 201
    create_lesson = client.post(
        "/api/lessons",
        headers=teacher1_headers,
        json={"title": "Септіктер", "content": "Атау, ілік, барыс..."},
    )
    assert create_lesson.status_code == 201
    lesson_id = create_lesson.json()["id"]

    # student reads lesson -> 200; missing -> 404
    assert client.get(f"/api/lessons/{lesson_id}", headers=student_headers).status_code == 200
    assert client.get("/api/lessons/99999", headers=student_headers).status_code == 404

    # teacher2 cannot patch lesson -> 403
    assert (
        client.patch(
            f"/api/lessons/{lesson_id}",
            headers=teacher2_headers,
            json={"title": "Бөтен"},
        ).status_code
        == 403
    )

    # partial patch by owner -> 200
    patch_lesson = client.patch(
        f"/api/lessons/{lesson_id}",
        headers=teacher1_headers,
        json={"title": "Қазақ тілі: Септіктер"},
    )
    assert patch_lesson.status_code == 200
    assert patch_lesson.json()["title"] == "Қазақ тілі: Септіктер"
    assert patch_lesson.json()["content"] == "Атау, ілік, барыс..."

    # teacher2 cannot add task to teacher1's lesson -> 403
    assert (
        client.post(
            f"/api/lessons/{lesson_id}/tasks",
            headers=teacher2_headers,
            json={"prompt_text": "Сөйлем жаз", "expected_rule": "Барыс септік"},
        ).status_code
        == 403
    )

    # business rule: prompt_text == expected_rule -> 400
    assert (
        client.post(
            f"/api/lessons/{lesson_id}/tasks",
            headers=teacher1_headers,
            json={"prompt_text": "Ереже", "expected_rule": "Ереже"},
        ).status_code
        == 400
    )

    # teacher1 adds task -> 201
    create_task = client.post(
        f"/api/lessons/{lesson_id}/tasks",
        headers=teacher1_headers,
        json={"prompt_text": "Сөйлем жаз", "expected_rule": "Барыс септік"},
    )
    assert create_task.status_code == 201
    task_id = create_task.json()["id"]

    # teacher2 cannot patch task -> 403
    assert (
        client.patch(
            f"/api/tasks/{task_id}",
            headers=teacher2_headers,
            json={"prompt_text": "Жаңа"},
        ).status_code
        == 403
    )

    # teacher1 patches task -> 200
    assert (
        client.patch(
            f"/api/tasks/{task_id}",
            headers=teacher1_headers,
            json={"prompt_text": "Барыс септігіне мысал жаз"},
        ).status_code
        == 200
    )

    # teacher cannot submit answer -> 403
    assert (
        client.post(
            f"/api/tasks/{task_id}/submissions",
            headers=teacher1_headers,
            json={"answer_text": "Мен мектепке бардым"},
        ).status_code
        == 403
    )

    # student submits answer -> 201 and sees it in /api/submissions/me
    sub_resp = client.post(
        f"/api/tasks/{task_id}/submissions",
        headers=student_headers,
        json={"answer_text": "Мен мектепке бардым"},
    )
    assert sub_resp.status_code == 201
    assert sub_resp.json()["is_correct"] is True

    me_subs = client.get("/api/submissions/me", headers=student_headers)
    assert me_subs.status_code == 200
    assert len(me_subs.json()) == 1

    # teacher1 deletes task -> 204
    assert client.delete(f"/api/tasks/{task_id}", headers=teacher1_headers).status_code == 204

    # admin deletes lesson -> 204
    assert client.delete(f"/api/lessons/{lesson_id}", headers=admin_headers).status_code == 204
