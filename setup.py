# setup.py
# Setup configuration for the Medical Dashboard project

from setuptools import setup, find_packages

setup(
    name="dashboard-cabinet-medical",
    version="0.1.0",
    description="Tableau de bord décisionnel pour un cabinet médical généraliste",
    author="",
    author_email="",
    packages=find_packages(),
    install_requires=[
        "dash",
        "pandas",
        "plotly",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Healthcare Industry",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)
