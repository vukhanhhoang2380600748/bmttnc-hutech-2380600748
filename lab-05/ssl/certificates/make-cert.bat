@echo off
where openssl >nul 2>&1
if %errorlevel%==0 (
    openssl req -new -x509 -newkey rsa:2048 -nodes -keyout server-key.key -out server-cert.crt -days 365 -config server-cert.cnf
) else if exist "C:\Program Files\Git\usr\bin\openssl.exe" (
    "C:\Program Files\Git\usr\bin\openssl.exe" req -new -x509 -newkey rsa:2048 -nodes -keyout server-key.key -out server-cert.crt -days 365 -config server-cert.cnf
) else (
    echo OpenSSL not found. Please install OpenSSL or add it to PATH.
    exit /b 1
)
