
def test_get_tasks_list_response_401(anon_client):
    response = anon_client.get("/todo/tasks")
    assert response.status_code == 401
