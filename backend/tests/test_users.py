from collections.abc import Callable

from fastapi.testclient import TestClient


def test_users_endpoints_require_admin_and_forbid_self_delete(
    client: TestClient,
    make_auth_headers: Callable[..., dict[str, str]],
) -> None:
    admin_headers = make_auth_headers(
        sub="kc-admin",
        email="admin@demo.kz",
        roles=["admin"],
    )
    teacher_headers = make_auth_headers(
        sub="kc-teacher",
        email="teacher@demo.kz",
        roles=["teacher"],
    )
    student_headers = make_auth_headers(
        sub="kc-student",
        email="student@demo.kz",
        roles=["student"],
    )

    # Create users in DB via /api/auth/me
    admin_id = client.get("/api/auth/me", headers=admin_headers).json()["id"]
    student_id = client.get("/api/auth/me", headers=student_headers).json()["id"]

    # teacher & student -> 403
    assert client.get("/api/users", headers=teacher_headers).status_code == 403
    assert client.get("/api/users", headers=student_headers).status_code == 403

    # admin -> 200 list
    list_resp = client.get("/api/users", headers=admin_headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 3

    # admin -> get user 200 / 404
    assert client.get(f"/api/users/{student_id}", headers=admin_headers).status_code == 200
    assert client.get("/api/users/99999", headers=admin_headers).status_code == 404

    # admin cannot delete self -> 400
    assert client.delete(f"/api/users/{admin_id}", headers=admin_headers).status_code == 400

    # admin can delete another user -> 204
    assert client.delete(f"/api/users/{student_id}", headers=admin_headers).status_code == 204
    assert client.get(f"/api/users/{student_id}", headers=admin_headers).status_code == 404
