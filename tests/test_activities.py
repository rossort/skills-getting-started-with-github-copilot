def test_root_redirects_to_activity_page(client):
    # Arrange
    url = "/"

    # Act
    response = client.get(url, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_activity_listing_returns_details_and_participants(client, activity_data):
    # Arrange
    activity_data["Test Activity"]["participants"].append("student@example.com")

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == activity_data
