from setuptools import setup, find_packages

setup(
    name="jamie-common",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.28.0",
    ],
    python_requires=">=3.10",
    author="Jamie",
    description="跨專案共用工具套件（Email、D1、R2）",
)
