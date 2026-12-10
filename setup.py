from setuptools import setup, find_packages

setup(
    name='pydatview',
    version='0.5',
    description='GUI to display tabulated data from files or pandas dataframes',
    url='https://github.com/SimonHH/pyDatView/',
    author='Emmanuel Branlard',
    author_email='lastname@gmail.com',
    license='MIT',
    packages=find_packages(include=['pydatview', 'pydatview.*']),
    package_data={'pydatview.io.wetb': ['LICENSE.txt', 'AUTHORS.rst']},
    zip_safe=False
)

