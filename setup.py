from setuptools import setup, find_packages

setup(
    name="agricultural-advisor-bot",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "transformers>=4.35.0",
        "torch>=2.0.0",
        "streamlit",
        "pandas",
        "numpy"
    ]
)
