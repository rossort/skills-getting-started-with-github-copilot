def test_student_can_unregister_without_changing_other_signups(client, activity_data):
    # Arrange
    email = "student+club@example.com"
    activity_data["Test Activity"]["participants"].extend(
        [email, "remaining@example.com"]
    )

    # Act
    response = client.delete(
        "/activities/Test Activity/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Test Activity"}
    assert activity_data["Test Activity"]["participants"] == ["remaining@example.com"]
    assert activity_data["Other Activity"]["participants"] == ["other@example.com"]


def test_unregister_unknown_student_does_not_change_participants(client, activity_data):
    # Arrange
    activity_data["Test Activity"]["participants"].append("remaining@example.com")

    # Act
    response = client.delete(
        "/activities/Test Activity/unregister",
        params={"email": "unknown@example.com"},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
    assert activity_data["Test Activity"]["participants"] == ["remaining@example.com"]


def test_unregister_unknown_activity_returns_not_found(client, activity_data):
    # Arrange
    email = "student@example.com"

    # Act
    response = client.delete(
        "/activities/Unknown Activity/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activity_data["Test Activity"]["participants"] == []


def test_unregister_requires_email(client, activity_data):
    # Arrange
    email = "student@example.com"
    activity_data["Test Activity"]["participants"].append(email)

    # Act
    response = client.delete("/activities/Test Activity/unregister")

    # Assert
    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "email"] and error["type"] == "missing"
        for error in response.json()["detail"]
    )
    assert activity_data["Test Activity"]["participants"] == [email]
