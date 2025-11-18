# Push to GitHub - Quick Guide

## After creating the repository on GitHub.com:

1. **Add the remote repository:**
   ```bash
   cd /Users/isaacndubuisi/Documents/code/school/trading_app
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   ```
   Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub username and repository name.

2. **Push to GitHub:**
   ```bash
   git branch -M main
   git push -u origin main
   ```

## Alternative: Using SSH (if you have SSH keys set up)

```bash
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## If you need to authenticate:

- GitHub may prompt for username/password
- For HTTPS, use a Personal Access Token (not password)
- Create token at: https://github.com/settings/tokens
- Or use GitHub CLI: `gh auth login`

## Verify upload:

Visit your repository URL to confirm all files are uploaded:
`https://github.com/YOUR_USERNAME/YOUR_REPO_NAME`

