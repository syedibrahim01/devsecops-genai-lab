# Placeholder for setup.py
from setuptools import setup, find_packages

setup(
    name="ai-devsecops",
    version="0.1.0",
    description="AI Enhanced DevSecOps Pipeline Integration",
    author="DevSecOps Team",
    author_email="devsecops@example.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "anthropic>=0.5.0",  # For Claude API
        "google-generativeai>=0.3.0",  # For Gemini API
        "requests>=2.28.0",
        "pyyaml>=6.0",
        "lxml>=4.9.0",
        "jinja2>=3.1.2",
        "python-jenkins>=1.7.0",
        "pytest>=7.0.0",
        "pytest-cov>=4.0.0",
        "markdown>=3.4.0",
        "pandas>=1.5.0",
        "xmltodict>=0.13.0",
        "python-dotenv>=1.0.0",
    ],
    python_requires=">=3.8",
    include_package_data=True,
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Build Tools",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)
