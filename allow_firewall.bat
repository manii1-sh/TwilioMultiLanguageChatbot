@echo off
echo ========================================
echo Adding Firewall Rules for Backend
echo ========================================
echo.

REM Add rule for port 8080
netsh advfirewall firewall add rule name="Echo Backend Port 8080" dir=in action=allow protocol=TCP localport=8080

REM Add rule for Python executable
netsh advfirewall firewall add rule name="Python Backend Server" dir=in action=allow program="%SystemRoot%\System32\python.exe" enable=yes

REM Add rule for Python in user directory (if installed via Microsoft Store or user install)
for /f "tokens=*" %%i in ('where python 2^>nul') do (
    echo Adding rule for: %%i
    netsh advfirewall firewall add rule name="Python Backend (%%i)" dir=in action=allow program="%%i" enable=yes
)

echo.
echo ========================================
echo Firewall rules added successfully!
echo Port 8080 and Python are now allowed
echo ========================================
echo.
echo Please restart your backend server now
pause
