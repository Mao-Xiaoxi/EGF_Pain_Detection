# D:\code\python\ECG_Pain_Detection\setup.py

"""
项目安装配置
执行: pip install -e .
"""

from setuptools import setup, find_packages

setup(
    # 项目名称
    name="ecg-pain-detection",
    
    # 版本号
    version="0.1.0",
    
    # 描述
    description="多模态疼痛识别系统",
    long_description=open("../README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    
    # 作者
    author="Zhang Hao",
    author_email="maoxiaoxi137@gmail.com",
    
    # 自动发现所有包
    # 这会找到 backend/app, backend/config, backend/tests 等
    packages=find_packages(where="backend"),
    package_dir={"": "backend"},  # 告诉setuptools包在backend目录下
    
    # 包含其他文件
    include_package_data=True,
    
    # 安装依赖
    install_requires=[
        # 基础依赖
        "flask>=2.0.0",
        "flask-cors>=3.0.0",
        "flask-sqlalchemy>=3.0.0",
        
        # YOLO相关
        "ultralytics>=8.0.0",
        "opencv-python>=4.8.0",
        "numpy>=1.24.0",
        "pillow>=9.0.0",
        
        # 工具
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "requests>=2.28.0",
    ],
    
    # 开发环境依赖
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "isort>=5.0.0",
            "flake8>=6.0.0",
            "pre-commit>=3.0.0",
        ],
        "test": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ]
    },
    
    # Python版本要求
    python_requires=">=3.12",
    
    # 项目URL
    url="https://github.com/your-repo/ECG_Pain_Detection",
    
    # 分类
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)