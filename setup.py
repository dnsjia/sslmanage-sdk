"""
SSL管理SDK安装配置
"""

from setuptools import setup, find_packages
import os

# 读取README文件
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, "r", encoding="utf-8") as fh:
            return fh.read()
    return "SSL管理SDK - 提供安全的用户认证和SSL证书管理功能"

# 读取requirements
def read_requirements():
    req_path = os.path.join(os.path.dirname(__file__), "requirements.txt")
    if os.path.exists(req_path):
        with open(req_path, "r", encoding="utf-8") as fh:
            return [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    return ["requests>=2.25.0", "urllib3>=1.26.0"]

# 读取版本信息
def get_version():
    version_file = os.path.join("src", "sslmanage", "__init__.py")
    with open(version_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("__version__"):
                return line.split("=")[1].strip().strip('"').strip("'")
    return "1.0.0"

setup(
    name="sslmanage-sdk",
    version=get_version(),
    author="SSL Manage Team",
    author_email="opensource@dnsjia.com",
    description="SSL管理SDK - 提供安全的用户认证和SSL证书管理功能",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/dnsjia/sslmanage-sdk",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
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
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "pytest-mock>=3.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
            "isort>=5.0",
        ],
        "docs": [
            "sphinx>=4.0",
            "sphinx-rtd-theme>=1.0",
        ],
    },
    keywords="ssl, certificate, authentication, login, sdk, api, security, https",
    project_urls={
        "Bug Reports": "https://github.com/dnsjia/sslmanage-sdk/issues",
        "Source": "https://github.com/dnsjia/sslmanage-sdk",
        "Documentation": "https://sslmanage-sdk.readthedocs.io/",
        "Changelog": "https://github.com/dnsjia/sslmanage-sdk/blob/main/CHANGELOG.md",
    },
    include_package_data=True,
    zip_safe=False,
)
