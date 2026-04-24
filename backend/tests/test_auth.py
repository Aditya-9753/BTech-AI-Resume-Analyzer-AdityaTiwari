import pytest
from unittest.mock import AsyncMock, patch
from services.auth_service import register_user, authenticate_user, get_user_by_email
from schemas.user_schema import UserCreate, UserLogin
from config.database import db


@pytest.mark.asyncio
async def test_register_user_success():
    """Test successful user registration."""
    user_data = UserCreate(
        email="test@example.com",
        password="TestPassword123!",
        full_name="Test User"
    )

    with patch.object(db.users, 'find_one', return_value=None) as mock_find, \
         patch.object(db.users, 'insert_one', return_value=AsyncMock(inserted_id="507f1f77bcf86cd799439011")) as mock_insert:

        result = await register_user(user_data)

        assert result['email'] == user_data.email
        assert result['full_name'] == user_data.full_name
        assert 'hashed_password' not in result  # Should not return password
        mock_find.assert_called_once_with({'email': user_data.email})
        mock_insert.assert_called_once()


@pytest.mark.asyncio
async def test_register_user_duplicate_email():
    """Test registration with existing email."""
    user_data = UserCreate(
        email="existing@example.com",
        password="TestPassword123!",
        full_name="Test User"
    )

    with patch.object(db.users, 'find_one', return_value={'email': user_data.email}):
        with pytest.raises(ValueError, match="Email already registered"):
            await register_user(user_data)


@pytest.mark.asyncio
async def test_authenticate_user_success():
    """Test successful user authentication."""
    user_data = UserLogin(
        email="test@example.com",
        password="TestPassword123!"
    )

    mock_user = {
        '_id': "507f1f77bcf86cd799439011",
        'email': user_data.email,
        'hashed_password': "$2b$12$example.hash.here",
        'is_admin': False
    }

    with patch.object(db.users, 'find_one', return_value=mock_user), \
         patch('backend.services.auth_service.verify_password', return_value=True), \
         patch('backend.services.auth_service.create_access_token', return_value="mock.jwt.token") as mock_token:

        token = await authenticate_user(user_data)

        assert token == "mock.jwt.token"
        mock_token.assert_called_once()


@pytest.mark.asyncio
async def test_authenticate_user_invalid_email():
    """Test authentication with non-existent email."""
    user_data = UserLogin(
        email="nonexistent@example.com",
        password="TestPassword123!"
    )

    with patch.object(db.users, 'find_one', return_value=None):
        token = await authenticate_user(user_data)
        assert token is None


@pytest.mark.asyncio
async def test_authenticate_user_invalid_password():
    """Test authentication with wrong password."""
    user_data = UserLogin(
        email="test@example.com",
        password="WrongPassword123!"
    )

    mock_user = {
        '_id': "507f1f77bcf86cd799439011",
        'email': user_data.email,
        'hashed_password': "$2b$12$example.hash.here"
    }

    with patch.object(db.users, 'find_one', return_value=mock_user), \
         patch('backend.services.auth_service.verify_password', return_value=False):

        token = await authenticate_user(user_data)
        assert token is None


@pytest.mark.asyncio
async def test_get_user_by_email_found():
    """Test getting user by email when user exists."""
    email = "test@example.com"
    mock_user = {
        '_id': "507f1f77bcf86cd799439011",
        'email': email,
        'full_name': "Test User",
        'hashed_password': "$2b$12$example.hash.here",
        'is_admin': False
    }

    with patch.object(db.users, 'find_one', return_value=mock_user):
        user = await get_user_by_email(email)

        assert user is not None
        assert user.email == email
        assert user.full_name == "Test User"
        assert user.id == "507f1f77bcf86cd799439011"


@pytest.mark.asyncio
async def test_get_user_by_email_not_found():
    """Test getting user by email when user doesn't exist."""
    email = "nonexistent@example.com"

    with patch.object(db.users, 'find_one', return_value=None):
        user = await get_user_by_email(email)
        assert user is None


@pytest.mark.asyncio
async def test_user_create_validation():
    """Test UserCreate schema validation."""
    # Valid user
    user = UserCreate(
        email="valid@example.com",
        password="ValidPass123!",
        full_name="Valid User"
    )
    assert user.email == "valid@example.com"

    # Invalid email
    with pytest.raises(ValueError):
        UserCreate(email="invalid-email", password="ValidPass123!")

    # Password too short
    with pytest.raises(ValueError):
        UserCreate(email="test@example.com", password="short")

    # Password without uppercase
    with pytest.raises(ValueError):
        UserCreate(email="test@example.com", password="lowercaseonly123!")

    # Password without lowercase
    with pytest.raises(ValueError):
        UserCreate(email="test@example.com", password="UPPERCASEONLY123!")

    # Password without digit
    with pytest.raises(ValueError):
        UserCreate(email="test@example.com", password="NoDigits!")


@pytest.mark.asyncio
async def test_user_login_validation():
    """Test UserLogin schema validation."""
    # Valid login
    login = UserLogin(email="test@example.com", password="password123")
    assert login.email == "test@example.com"

    # Invalid email
    with pytest.raises(ValueError):
        UserLogin(email="invalid-email", password="password123")