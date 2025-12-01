@echo off
echo ========================================
echo Ez Writer - GitHub Upload Helper
echo ========================================
echo.
echo This script will help you upload your project to GitHub.
echo.
echo BEFORE RUNNING THIS SCRIPT:
echo 1. Create a new repository on GitHub (https://github.com/new)
echo 2. DO NOT initialize with README, .gitignore, or license
echo 3. Copy your repository URL (e.g., https://github.com/username/ez-writer.git)
echo.
echo ========================================
echo.

set /p repo_url="Enter your GitHub repository URL: "

if "%repo_url%"=="" (
    echo.
    echo ERROR: Repository URL cannot be empty!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Step 1: Adding remote repository...
echo ========================================
git remote add origin %repo_url%
if %errorlevel% neq 0 (
    echo.
    echo Note: Remote 'origin' might already exist. Updating...
    git remote set-url origin %repo_url%
)

echo.
echo ========================================
echo Step 2: Verifying remote...
echo ========================================
git remote -v

echo.
echo ========================================
echo Step 3: Pushing to GitHub...
echo ========================================
echo.
echo You will be prompted for your GitHub credentials:
echo - Username: Your GitHub username
echo - Password: Use a Personal Access Token (NOT your password)
echo.
echo If you don't have a token, create one at:
echo https://github.com/settings/tokens
echo (Select 'repo' scope)
echo.
pause

git push -u origin master

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo SUCCESS! Your project is now on GitHub!
    echo ========================================
    echo.
    echo Next steps:
    echo 1. Visit your repository on GitHub
    echo 2. Add a description and topics
    echo 3. Check that all files uploaded correctly
    echo 4. Share your repository URL with others!
    echo.
) else (
    echo.
    echo ========================================
    echo Upload failed. Common issues:
    echo ========================================
    echo 1. Authentication failed - Use Personal Access Token, not password
    echo 2. Repository doesn't exist - Create it on GitHub first
    echo 3. Network issues - Check your internet connection
    echo.
    echo See GITHUB_UPLOAD.md for detailed troubleshooting.
    echo.
)

pause
