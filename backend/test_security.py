from app.security import (
    hash_password,
    verify_password,
    generate_session_token,
    hash_token,
)


password = "example-test-password"

hashed = hash_password(password)

print("Хеш пароля:", hashed)
print("Правильный пароль:", verify_password(password, hashed))
print("Неправильный пароль:", verify_password("wrong", hashed))

print("Повторный хеш:", hash_password(password))

token = generate_session_token()
token_hash = hash_token(token)

print("Длина токена:", len(token))
print("Длина хеша токена:", len(token_hash))
print("Совпадение хешей:", hash_token(token) == token_hash)