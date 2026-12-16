def test_new_student_can_sign_up_without_changing_other_activities(client, activity_data):
    # Arrange
    email = "student@example.com"

    # Act
    response = client.post(
        "/activities/Test Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Test Activity"}
    assert activity_data["Test Activity"]["participants"] == [email]
    assert activity_data["Other Activity"]["participants"] == ["other@example.com"]


def test_duplicate_signup_is_rejected_without_adding_student(client, activity_data):
    # Arrange
    email = "student@example.com"
    activity_data["Test Activity"]["participants"].append(email)

    # Act
    response = client.post(
        "/activities/Test Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is already signed up for this activity"
    }
    assert activity_data["Test Activity"]["participants"] == [email]


def test_signup_unknown_activity_returns_not_found(client, activity_data):
    # Arrange
    email = "student@example.com"

    # Act
    response = client.post(
        "/activities/Unknown Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activity_data["Test Activity"]["participants"] == []


def test_signup_requires_email(client, activity_data):
    # Arrange
    url = "/activities/Test Activity/signup"

    # Act
    response = client.post(url)

    # Assert
    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "email"] and error["type"] == "missing"
        for error in response.json()["detail"]
    )
    assert activity_data["Test Activity"]["participants"] == []


def test_student_can_sign_up_again_after_unregistering(client, activity_data):
    # Arrange
    email = "student@example.com"
    params = {"email": email}
    signup_url = "/activities/Test Activity/signup"
    unregister_url = "/activities/Test Activity/unregister"

    # Act
    initial_signup = client.post(signup_url, params=params)
    unregister = client.delete(unregister_url, params=params)
    second_signup = client.post(signup_url, params=params)

    # Assert
    assert initial_signup.status_code == 200
    assert unregister.status_code == 200
    assert second_signup.status_code == 200
    assert second_signup.json() == {"message": f"Signed up {email} for Test Activity"}
    assert activity_data["Test Activity"]["participants"] == [email]
