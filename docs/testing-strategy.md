# Testing Strategy

## 1. Purpose

The purpose of this testing strategy is to ensure that the microservices application works correctly, individual components perform as expected, and services communicate reliably.

Testing is performed throughout development to identify defects early and improve application reliability.

## 2. Testing Types

### 2.1 Unit Testing (Planned)

Unit testing verifies individual functions and components independently.

Planned areas include:
- Password hashing and verification.
- Input validation.
- Authentication token generation and validation.

Tool: pytest

### 2.2 Integration Testing

Integration testing verifies that different application components work together correctly.

Current User Service integration coverage includes:
- API endpoints interacting with the database.
- User registration storing user information.
- Login retrieving user information and generating authentication tokens.
- Authenticated profile retrieval and updates.
- Database persistence across separate database sessions.
- Invalid requests and unauthorized access handling.

Tool: pytest and FastAPI TestClient.

### 2.3 End-to-End Testing

End-to-end testing verifies complete application workflows from beginning to end.

Planned example:
1. Register a new user.
2. Log in using the registered credentials.
3. Select a product.
4. Place an order.
5. Verify that the expected information is returned.

Tool: pytest and HTTPX.

Full application end-to-end testing remains pending until the required microservices are available and integrated.

## 3. Existing User Service Tests

The User Service currently contains 13 automated test functions.

| Test Function | Purpose |
|---|---|
| test_health | Verifies service health |
| test_register_and_duplicate | Verifies successful registration and duplicate email handling |
| test_login_and_me | Verifies authentication and profile access |
| test_wrong_password | Verifies incorrect credentials are rejected |
| test_bad_token | Verifies invalid authentication tokens are rejected |
| test_get_user_by_id | Verifies existing and missing user handling |
| test_metrics_exposed | Verifies Prometheus metrics are exposed |
| test_update_user_profile | Verifies authenticated profile updates |
| test_register_invalid_email | Verifies invalid email addresses are rejected |
| test_register_short_password | Verifies minimum password length validation |
| test_register_empty_name | Verifies empty names are rejected |
| test_unauthorized_profile_access | Verifies protected profile access requires authentication |
| test_user_persists_across_database_sessions | Verifies user data remains available across separate database sessions |

### Test Results

The complete User Service test suite was executed successfully.

- Total tests: 13
- Passed: 13
- Failed: 0
- Execution time: Approximately 2.74 seconds

The tests use a temporary SQLite database to avoid modifying application data.

## 4. Test Environment

- Programming language: Python
- Application framework: FastAPI
- Testing framework: pytest
- API testing: FastAPI TestClient
- Test database: SQLite
- Application database: PostgreSQL is supported through SQLAlchemy.
- Authentication: JWT

A test-only JWT secret must be configured before running the tests. It must not be reused as a production secret.

### Running the Tests

From the repository root, activate the Python virtual environment:

```bash
source .venv/bin/activate


cd services/user-service
```

Configure a temporary test-only JWT secret:

```bash
export JWT_SECRET="test-only-secret-key-for-pytest-123456789"
```

Run the test suite:

```bash
pytest -v
```

## 5. Continuous Integration

GitHub Actions is used to automate testing whenever changes are pushed to the repository or a pull request is created.

The existing workflow:
1. Checks out the repository.
2. Sets up Python.
3. Installs application and development dependencies.
4. Executes automated tests.
5. Reports whether the tests passed or failed.

Further CI/CD improvements include automated Docker image builds, image publishing and Kubernetes deployment.

## 6. Future Testing Improvements

As additional microservices are developed, the testing strategy will be expanded to include:
- Tests for each additional service.
- Cross-service integration testing between User, Product and Order Services.
- Complete application workflow testing.
- Service communication validation.
- Automated test execution through GitHub Actions.
- Testing application behavior in the Kubernetes environment.

These activities remain pending until the additional services and integration components are available.

## 7. Conclusion

This testing strategy establishes a foundation for validating the reliability and functionality of the microservices application.

The User Service currently has 13 passing automated tests covering API behavior, authentication, input validation and database persistence.

Further integration and end-to-end testing will be performed as the remaining microservices become available. Automated testing and continuous integration will help identify issues early and support consistent project delivery.
