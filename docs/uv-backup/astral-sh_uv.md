Skip to content
You signed in with another tab or window. Reload to refresh your session. You signed out in another tab or window. Reload to refresh your session. You switched accounts on another tab or window. Reload to refresh your session. Dismiss alert
{{ message }}
astral-sh  / **uv ** Public
  * Notifications  You must be signed in to change notification settings
  * Fork 1.3k
  * Star  45.7k


An extremely fast Python package and project manager, written in Rust. 
docs.astral.sh/uv
### License
Apache-2.0, MIT licenses found 
### Licenses found
Apache-2.0
LICENSE-APACHE
MIT
LICENSE-MIT
45.7k stars  1.3k forks  Branches Tags Activity
Star 
Notifications  You must be signed in to change notification settings
# astral-sh/uv
main
BranchesTags
Go to file
Code
## Folders and files
Name| Name| Last commit message| Last commit date  
---|---|---|---  
## Latest commit
## History
6,143 Commits  
.cargo| .cargo  
.config| .config  
.github| .github  
assets| assets  
changelogs| changelogs  
crates| crates  
docs| docs  
ecosystem| ecosystem  
python/uv| python/uv  
scripts| scripts  
.editorconfig| .editorconfig  
.gitattributes| .gitattributes  
.gitignore| .gitignore  
.ignore| .ignore  
.pre-commit-config.yaml| .pre-commit-config.yaml  
.prettierignore| .prettierignore  
.python-versions| .python-versions  
BENCHMARKS.md| BENCHMARKS.md  
CHANGELOG.md| CHANGELOG.md  
CONTRIBUTING.md| CONTRIBUTING.md  
Cargo.lock| Cargo.lock  
Cargo.toml| Cargo.toml  
Dockerfile| Dockerfile  
LICENSE-APACHE| LICENSE-APACHE  
LICENSE-MIT| LICENSE-MIT  
PIP_COMPATIBILITY.md| PIP_COMPATIBILITY.md  
README.md| README.md  
SECURITY.md| SECURITY.md  
STYLE.md| STYLE.md  
_typos.toml| _typos.toml  
clippy.toml| clippy.toml  
mkdocs.insiders.yml| mkdocs.insiders.yml  
mkdocs.public.yml| mkdocs.public.yml  
mkdocs.template.yml| mkdocs.template.yml  
pyproject.toml| pyproject.toml  
ruff.toml| ruff.toml  
rust-toolchain.toml| rust-toolchain.toml  
uv.schema.json| uv.schema.json  
View all files  
## Repository files navigation
# uv
![uv](https://camo.githubusercontent.com/4ab8b0cb96c66d58f1763826bbaa0002c7e4aea0c91721bdda3395b986fe30f2/68747470733a2f2f696d672e736869656c64732e696f2f656e64706f696e743f75726c3d68747470733a2f2f7261772e67697468756275736572636f6e74656e742e636f6d2f61737472616c2d73682f75762f6d61696e2f6173736574732f62616467652f76302e6a736f6e) ![image](https://camo.githubusercontent.com/b0eea4d25a5890b47b2f2bf1b2df4aada1224faebcd385bdfa4bfc55b8bd7f28/68747470733a2f2f696d672e736869656c64732e696f2f707970692f762f75762e737667) ![image](https://camo.githubusercontent.com/6c7941c7ddde591b22606e4d7dbb43d8174ee4f4d8f36963e3faab029cf48774/68747470733a2f2f696d672e736869656c64732e696f2f707970692f6c2f75762e737667) ![image](https://camo.githubusercontent.com/45d408d7cd940a0928809df92d5dfc0b4e2efee9b19d27702c7889d2064681b7/68747470733a2f2f696d672e736869656c64732e696f2f707970692f707976657273696f6e732f75762e737667) ![Actions status](https://github.com/astral-sh/uv/actions/workflows/ci.yml/badge.svg) ![Discord](https://camo.githubusercontent.com/647359c14a78a007576a41e446f1956e89ed1a91f673dfe19b848eebd94f502d/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f446973636f72642d2532333538363546322e7376673f6c6f676f3d646973636f7264266c6f676f436f6c6f723d7768697465)
An extremely fast Python package and project manager, written in Rust.
![Shows a bar chart with benchmark results.](https://github.com/astral-sh/uv/assets/1309177/629e59c0-9c6e-4013-9ad4-adb2bcf5080d)
_InstallingTrio's dependencies with a warm cache._
## Highlights
  * 🚀 A single tool to replace `pip`, `pip-tools`, `pipx`, `poetry`, `pyenv`, `twine`, `virtualenv`, and more.
  * ⚡️ 10-100x faster than `pip`.
  * 🗂️ Provides comprehensive project management, with a universal lockfile.
  * ❇️ Runs scripts, with support for inline dependency metadata.
  * 🐍 Installs and manages Python versions.
  * 🛠️ Runs and installs tools published as Python packages.
  * 🔩 Includes a pip-compatible interface for a performance boost with a familiar CLI.
  * 🏢 Supports Cargo-style workspaces for scalable projects.
  * 💾 Disk-space efficient, with a global cache for dependency deduplication.
  * ⏬ Installable without Rust or Python via `curl` or `pip`.
  * 🖥️ Supports macOS, Linux, and Windows.


uv is backed by Astral, the creators of Ruff.
## Installation
Install uv with our standalone installers:
```
# On macOS and Linux.
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```
# On Windows.
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Or, from PyPI:
```
# With pip.
pip install uv
```

```
# Or pipx.
pipx install uv
```

If installed via the standalone installer, uv can update itself to the latest version:
```
uv self update
```

See the installation documentation for details and alternative installation methods.
## Documentation
uv's documentation is available at docs.astral.sh/uv.
Additionally, the command line reference documentation can be viewed with `uv help`.
## Features
### Projects
uv manages project dependencies and environments, with support for lockfiles, workspaces, and more, similar to `rye` or `poetry`:
```
$ uv init example
Initialized project `example` at `/home/user/example`
$ cd example
$ uv add ruff
Creating virtual environment at: .venv
Resolved 2 packages in 170ms
  Built example @ file:///home/user/example
Prepared 2 packages in 627ms
Installed 2 packages in 1ms
 + example==0.1.0 (from file:///home/user/example)
 + ruff==0.5.0
$ uv run ruff check
All checks passed!
$ uv lock
Resolved 2 packages in 0.33ms
$ uv sync
Resolved 2 packages in 0.70ms
Audited 1 package in 0.02ms
```

See the project documentation to get started.
uv also supports building and publishing projects, even if they're not managed with uv. See the publish guide to learn more.
### Scripts
uv manages dependencies and environments for single-file scripts.
Create a new script and add inline metadata declaring its dependencies:
```
$ echo 'import requests; print(requests.get("https://astral.sh"))' > example.py
$ uv add --script example.py requests
Updated `example.py`
```

Then, run the script in an isolated virtual environment:
```
$ uv run example.py
Reading inline script metadata from: example.py
Installed 5 packages in 12ms
<Response [200]>
```

See the scripts documentation to get started.
### Tools
uv executes and installs command-line tools provided by Python packages, similar to `pipx`.
Run a tool in an ephemeral environment using `uvx` (an alias for `uv tool run`):
```
$ uvx pycowsay 'hello world!'
Resolved 1 package in 167ms
Installed 1 package in 9ms
 + pycowsay==0.0.0.2
 """
 ------------
< hello world! >
 ------------
  \  ^__^
  \ (oo)\_______
    (__)\    )\/\
      ||----w |
      ||   ||
```

Install a tool with `uv tool install`:
```
$ uv tool install ruff
Resolved 1 package in 6ms
Installed 1 package in 2ms
 + ruff==0.5.0
Installed 1 executable: ruff
$ ruff --version
ruff 0.5.0
```

See the tools documentation to get started.
### Python versions
uv installs Python and allows quickly switching between versions.
Install multiple Python versions:
```
$ uv python install 3.10 3.11 3.12
Searching for Python versions matching: Python 3.10
Searching for Python versions matching: Python 3.11
Searching for Python versions matching: Python 3.12
Installed 3 versions in 3.42s
 + cpython-3.10.14-macos-aarch64-none
 + cpython-3.11.9-macos-aarch64-none
 + cpython-3.12.4-macos-aarch64-none
```

Download Python versions as needed:
```
$ uv venv --python 3.12.0
Using Python 3.12.0
Creating virtual environment at: .venv
Activate with: source .venv/bin/activate
$ uv run --python pypy@3.8 -- python --version
Python 3.8.16 (a9dbdca6fc3286b0addd2240f11d97d8e8de187a, Dec 29 2022, 11:45:30)
[PyPy 7.3.11 with GCC Apple LLVM 13.1.6 (clang-1316.0.21.2.5)] on darwin
Type "help", "copyright", "credits" or "license" for more information.
>>>>
```

Use a specific Python version in the current directory:
```
$ uv python pin 3.11
Pinned `.python-version` to `3.11`
```

See the Python installation documentation to get started.
### The pip interface
uv provides a drop-in replacement for common `pip`, `pip-tools`, and `virtualenv` commands.
uv extends their interfaces with advanced features, such as dependency version overrides, platform-independent resolutions, reproducible resolutions, alternative resolution strategies, and more.
Migrate to uv without changing your existing workflows — and experience a 10-100x speedup — with the `uv pip` interface.
Compile requirements into a platform-independent requirements file:
```
$ uv pip compile docs/requirements.in \
  --universal \
  --output-file docs/requirements.txt
Resolved 43 packages in 12ms
```

Create a virtual environment:
```
$ uv venv
Using Python 3.12.3
Creating virtual environment at: .venv
Activate with: source .venv/bin/activate
```

Install the locked requirements:
```
$ uv pip sync docs/requirements.txt
Resolved 43 packages in 11ms
Installed 43 packages in 208ms
 + babel==2.15.0
 + black==24.4.2
 + certifi==2024.7.4
 ...
```

See the pip interface documentation to get started.
## Platform support
See uv's platform support document.
## Versioning policy
See uv's versioning policy document.
## Contributing
We are passionate about supporting contributors of all levels of experience and would love to see you get involved in the project. See the contributing guide to get started.
## Acknowledgements
uv's dependency resolver uses PubGrub under the hood. We're grateful to the PubGrub maintainers, especially Jacob Finkelman, for their support.
uv's Git implementation is based on Cargo.
Some of uv's optimizations are inspired by the great work we've seen in pnpm, Orogene, and Bun. We've also learned a lot from Nathaniel J. Smith's Posy and adapted its trampoline for Windows support.
## License
uv is licensed under either of
  * Apache License, Version 2.0, (LICENSE-APACHE or https://www.apache.org/licenses/LICENSE-2.0)
  * MIT license (LICENSE-MIT or https://opensource.org/licenses/MIT)


at your option.
Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in uv by you, as defined in the Apache-2.0 license, shall be dually licensed as above, without any additional terms or conditions.
![Made by Astral](https://raw.githubusercontent.com/astral-sh/uv/main/assets/svg/Astral.svg)
## About
An extremely fast Python package and project manager, written in Rust. 
docs.astral.sh/uv
### Topics
python  resolver  packaging  uv 
### Resources
Readme 
### License
Apache-2.0, MIT licenses found 
### Licenses found
Apache-2.0
LICENSE-APACHE
MIT
LICENSE-MIT
### Security policy
Security policy 
Activity
Custom properties
### Stars
**45.7k** stars
### Watchers
**87** watching
### Forks
**1.3k** forks
Report repository 
##  Releases 164
0.6.9 Latest 
Mar 20, 2025
+ 163 releases
##  Packages 0
##  Contributors 342
+ 328 contributors
## Languages
  * Rust 98.1%
  * Python 1.7%
  * Shell 0.1%
  * Mustache 0.1%
  * Batchfile 0.0%
  * Nushell 0.0%


You can’t perform that action at this time. 
