"""
SSL管理SDK安装配置

现代化的Python包安装脚本，符合最新的Python包管理标准。
"""

import os
import sys
from pathlib import Path
from setuptools import setup, find_packages

# 检查Python版本
if sys.version_info < (3, 8):
    sys.exit("Python 3.8+ is required")

# 项目根目录
HERE = Path(__file__).parent.resolve()


def read_file(filename: str) -> str:
    """读取文件内容"""
    file_path = HERE / filename
    if file_path.exists():
        return file_path.read_text(encoding="utf-8")
    return ""


def read_requirements(filename: str = "requirements.txt") -> list:
    """读取依赖文件"""
    content = read_file(filename)
    return [
        line.strip()
        for line in content.splitlines()
        if line.strip() and not line.startswith("#")
    ]


def get_version() -> str:
    """获取版本信息"""
    version_file = HERE / "src" / "sslmanage" / "__init__.py"
    if version_file.exists():
        content = version_file.read_text(encoding="utf-8")
        for line in content.splitlines():
            if line.startswith("__version__"):
                return line.split("=")[1].strip().strip('"').strip("'")
    return "1.0.0"


# 项目元数据
PACKAGE_NAME = "sslmanage-sdk"
PACKAGE_VERSION = get_version()
PACKAGE_DESCRIPTION = "SSL管理SDK - 提供安全的用户认证和SSL证书管理功能"
AUTHOR = "SSL Manage Team"
AUTHOR_EMAIL = "opensource@dnsjia.com"
PROJECT_URL = "https://github.com/dnsjia/sslmanage-sdk"

# 长描述
LONG_DESCRIPTION = read_file("README.md")
if not LONG_DESCRIPTION:
    LONG_DESCRIPTION = PACKAGE_DESCRIPTION

# 依赖管理
INSTALL_REQUIRES = read_requirements("requirements.txt")
DEV_REQUIRES = read_requirements("requirements-dev.txt")

# 项目分类
CLASSIFIERS = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Topic :: Software Development :: Libraries :: Python Modules",
    "Topic :: Internet :: WWW/HTTP",
    "Topic :: Security",
    "Topic :: System :: Systems Administration",
    "Typing :: Typed",
]

# 关键词
KEYWORDS = [
    "ssl", "certificate", "authentication", "login", "sdk", 
    "api", "security", "https", "client", "crypto"
]

# 项目URL
PROJECT_URLS = {
    "Homepage": PROJECT_URL,
    "Repository": PROJECT_URL,
    "Bug Reports": f"{PROJECT_URL}/issues",
    "Documentation": "https://sslmanage-sdk.readthedocs.io/",
    "Changelog": f"{PROJECT_URL}/blob/main/CHANGELOG.md",
    "Source": PROJECT_URL,
}

# 额外依赖
EXTRAS_REQUIRE = {
    "dev": [
        "pytest>=6.0",
        "pytest-cov>=2.0",
        "pytest-mock>=3.0",
        "pytest-asyncio>=0.18.0",
        "black>=21.0",
        "flake8>=3.8",
        "mypy>=0.800",
        "isort>=5.0",
        "pre-commit>=2.0",
    ],
    "docs": [
        "sphinx>=4.0",
        "sphinx-rtd-theme>=1.0",
        "myst-parser>=0.17.0",
    ],
    "test": [
        "pytest>=6.0",
        "pytest-cov>=2.0",
        "pytest-mock>=3.0",
        "responses>=0.18.0",
    ],
}

# 所有额外依赖
EXTRAS_REQUIRE["all"] = list(set().union(*EXTRAS_REQUIRE.values()))


def main():
    """主安装函数"""
    setup(
        # 基本信息
        name=PACKAGE_NAME,
        version=PACKAGE_VERSION,
        description=PACKAGE_DESCRIPTION,
        long_description=LONG_DESCRIPTION,
        long_description_content_type="text/markdown",
        
        # 作者信息
        author=AUTHOR,
        author_email=AUTHOR_EMAIL,
        maintainer=AUTHOR,
        maintainer_email=AUTHOR_EMAIL,
        
        # 项目信息
        url=PROJECT_URL,
        project_urls=PROJECT_URLS,
        license="MIT",
        
        # 包配置
        package_dir={"": "src"},
        packages=find_packages(where="src"),
        include_package_data=True,
        zip_safe=False,
        
        # 依赖配置
        python_requires=">=3.8",
        install_requires=INSTALL_REQUIRES,
        extras_require=EXTRAS_REQUIRE,
        
        # 分类和关键词
        classifiers=CLASSIFIERS,
        keywords=" ".join(KEYWORDS),
        
        # 入口点（如果需要命令行工具）
        entry_points={
            "console_scripts": [
                # "sslmanage=sslmanage.cli:main",  # 如果有CLI工具
            ],
        },
        
        # 数据文件
        package_data={
            "sslmanage": ["py.typed"],  # 类型标记文件
        },
        
        # 其他选项
        platforms=["any"],
        test_suite="tests",
    )


if __name__ == "__main__":
    main()
