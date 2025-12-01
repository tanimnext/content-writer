# GitHub Upload Guide

This guide will help you upload your Ez Writer project to GitHub.

## Prerequisites

- Git installed on your computer
- A GitHub account (create one at https://github.com)

## Step 1: Create a GitHub Repository

1. **Go to GitHub**: https://github.com
2. **Sign in** to your account
3. **Click the "+" icon** in the top right corner
4. **Select "New repository"**
5. **Fill in the details**:
   - Repository name: `ez-writer` (or your preferred name)
   - Description: `AI-powered article generator with WordPress integration`
   - Visibility: Choose **Public** or **Private**
   - **DO NOT** initialize with README (we already have one)
   - **DO NOT** add .gitignore (we already have one)
   - **DO NOT** choose a license (we already have one)
6. **Click "Create repository"**

## Step 2: Link Your Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these:

```bash
# Navigate to your project directory
cd "d:\Content Writing Automation"

# Add the remote repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/ez-writer.git

# Verify the remote was added
git remote -v
```

## Step 3: Push Your Code to GitHub

```bash
# Push your code to GitHub
git push -u origin master
```

If prompted for credentials:
- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (not your GitHub password)

### Creating a Personal Access Token

If you don't have a token:

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Give it a name: "Ez Writer Upload"
4. Select scopes: Check **repo** (all sub-options)
5. Click "Generate token"
6. **Copy the token** (you won't see it again!)
7. Use this token as your password when pushing

## Step 4: Verify Upload

1. Go to your GitHub repository page
2. You should see all your files
3. Check that:
   - README.md displays properly
   - All documentation files are present
   - `.gitignore` is working (no `app_config.json` or `posts_history.json`)

## Step 5: Configure Repository Settings (Optional)

### Add Topics
1. Go to your repository page
2. Click the gear icon next to "About"
3. Add topics: `python`, `flask`, `ai`, `wordpress`, `content-generation`, `gemini`, `openai`

### Set Up GitHub Pages (Optional)
If you want to host documentation:
1. Go to Settings → Pages
2. Source: Deploy from a branch
3. Branch: master, folder: /docs (if you create a docs folder)

### Enable Issues and Discussions
1. Go to Settings → General
2. Features section:
   - ✅ Issues
   - ✅ Discussions (optional)

## Step 6: Update README with Correct URLs

After uploading, update the clone URL in README.md:

```bash
# Edit README.md and replace the clone URL
git add README.md
git commit -m "Update repository URL in README"
git push
```

## Common Issues and Solutions

### Authentication Failed
**Problem**: Git asks for username/password but rejects them

**Solution**: Use a Personal Access Token instead of your password
- Create token at: https://github.com/settings/tokens
- Use token as password when prompted

### Remote Already Exists
**Problem**: `fatal: remote origin already exists`

**Solution**: Remove and re-add the remote
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/ez-writer.git
```

### Push Rejected
**Problem**: `Updates were rejected because the remote contains work that you do not have locally`

**Solution**: This shouldn't happen with a new repository. If it does:
```bash
git pull origin master --allow-unrelated-histories
git push -u origin master
```

### Large Files Warning
**Problem**: Git warns about large files

**Solution**: The `pyembd-3139` folder is excluded in `.gitignore`. If you see this warning:
```bash
# Make sure .gitignore is working
git rm -r --cached pyembd-3139
git commit -m "Remove embedded Python from tracking"
git push
```

## Next Steps After Upload

### 1. Add Repository Description
On your GitHub repository page, add a description and website URL.

### 2. Create a Release
1. Go to Releases → Create a new release
2. Tag version: `v1.0.0`
3. Release title: `Ez Writer v1.0.0 - Initial Release`
4. Description: Copy from README or CLAUDE.MD
5. Publish release

### 3. Add Badges to README
Update README.md with actual repository URLs for badges.

### 4. Enable Branch Protection (Optional)
For collaborative projects:
1. Settings → Branches
2. Add rule for `master` branch
3. Require pull request reviews before merging

### 5. Set Up GitHub Actions
The CI workflow is already configured! It will run automatically on:
- Every push to master/main/develop
- Every pull request

Check the "Actions" tab to see workflow runs.

## Keeping Your Repository Updated

After making changes to your code:

```bash
# Check what changed
git status

# Add all changes
git add .

# Commit with a descriptive message
git commit -m "Your descriptive commit message"

# Push to GitHub
git push
```

## Security Reminders

✅ **DO**:
- Keep API keys in `app_config.json` (already in .gitignore)
- Use environment variables for sensitive data
- Review commits before pushing

❌ **DON'T**:
- Commit `app_config.json` with real API keys
- Share your Personal Access Token
- Commit `posts_history.json` with private data

## Collaboration

To allow others to contribute:

1. **Add Collaborators**:
   - Settings → Collaborators
   - Add by GitHub username

2. **Accept Pull Requests**:
   - Review code changes
   - Test locally
   - Merge if approved

3. **Manage Issues**:
   - Use labels (bug, enhancement, documentation)
   - Assign to team members
   - Link to pull requests

## Resources

- [GitHub Docs](https://docs.github.com)
- [Git Cheat Sheet](https://education.github.com/git-cheat-sheet-education.pdf)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

---

**Congratulations!** 🎉 Your Ez Writer project is now on GitHub!

For questions or issues, refer to:
- [README.md](README.md) - User documentation
- [CLAUDE.MD](CLAUDE.MD) - Technical documentation
- [CONTRIBUTING.md](CONTRIBUTING.md) - Contribution guidelines
