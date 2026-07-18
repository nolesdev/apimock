from setuptools import setup, find_packages

setup(
    name='apimock',
    version='0.1.0',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'Flask',
        'PyYAML',
    ],
    entry_points={
        'console_scripts': [
            'apimock=apimock.cli:main',
        ],
    },
)
