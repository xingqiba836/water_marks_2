# GitHub 发布指南

本指南将帮助您将水印工具项目发布到GitHub并创建包含可执行文件的release。

## 步骤1：在GitHub上创建新仓库

1. 登录您的GitHub账号
2. 点击右上角的"+"图标，选择"New repository"
3. 填写以下信息：
   - Repository name: 例如 "watermark-tool"
   - Description: 简单描述您的项目
   - Public/Private: 选择公开(Public)以便其他人可以访问
   - 不要勾选"Initialize this repository with a README"（因为我们已经有README文件）
4. 点击"Create repository"

## 步骤2：将本地项目上传到GitHub

打开命令提示符(cmd)或PowerShell，导航到项目目录，然后执行以下命令：

```bash
# 进入项目目录
cd e:\PythonProject\work2\watermark_app

# 初始化Git仓库
git init

# 添加所有文件（注意：我们会使用.gitignore排除不需要的文件）
git add .

# 提交更改
git commit -m "Initial commit"

# 连接到GitHub仓库
git remote add origin https://github.com/您的用户名/您的仓库名.git

# 推送代码到GitHub
git push -u origin master
```

## 步骤3：创建.gitignore文件

在推送前，建议创建`.gitignore`文件来排除不必要的文件：

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
env3/

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# PyInstaller
build/
dist/
*.spec

# IDE
.vscode/
.idea/
*.suo
*.ntvs*
*.njsproj
*.sln
*.sw?

# Windows
Thumbs.db
.DS_Store

# Environment variables
.env
.env.local
.env.development.local
.env.test.local
.env.production.local
```

## 步骤4：创建Release

1. 登录GitHub，进入您的仓库
2. 点击"Releases"标签页
3. 点击"Draft a new release"
4. 填写以下信息：
   - Tag version: 例如 "v1.0.0"
   - Release title: 例如 "水印工具 v1.0.0 发布"
   - Description: 描述版本更新内容
5. 滚动到"Attach binaries by dropping them here or selecting them."区域
6. 点击上传文件按钮，选择之前生成的`水印工具.exe`文件（位于`dist`目录下）
7. 如果是首次发布，可以勾选"Set as the latest release"
8. 点击"Publish release"

## 步骤5：验证发布

发布完成后，您可以：

1. 检查Release页面，确认可执行文件已成功上传
2. 尝试从页面下载文件，确保一切正常工作
3. 分享您的GitHub仓库链接给他人，让他们可以通过Release页面下载和使用您的应用

## 后续更新

当您对应用进行更新后，可以按照以下步骤更新GitHub仓库和Release：

1. 提交新的代码更改：
   ```bash
   git add .
   git commit -m "Update: 描述您的更改"
   git push origin master
   ```

2. 创建新的Release（按照步骤4，但使用新的版本号如"v1.0.1"）

## 注意事项

- 上传大文件时，可能需要较长时间，请耐心等待
- 如果遇到上传限制，可以考虑使用Git LFS (Large File Storage)扩展
- 建议在README中添加下载链接，指向您的Release页面