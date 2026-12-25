# Python Learning

A personal, browser-based Python course for data engineering. Start with printing and variables, then work through file processing, reliability, optimisation and telecom migration. The static site includes 115 lessons, three coding tasks per lesson, debugging, predictions, quizzes and ten downloadable native projects. See [Curriculum](CURRICULUM.md) and [Inventory](CONTENT_INVENTORY.md).

## Preview or run locally

Open site/index.html to browse. For the full editor install Python 3.11 or newer, then use these commands from this repository. The installer downloads Pyodide 0.27.7 and CodeMirror 5.65.16 once. The server only serves files from site/ on loopback. No pip dependencies.

Linux or WSL

~~~sh
python3 tools/install.py
./start.sh
~~~

Windows Command Prompt

~~~bat
py -3 tools\install.py
start.bat
~~~

Open http://127.0.0.1:5050/ in a modern browser. Stop with Ctrl+C. After installation just run the startup script. The local site works from disk without a CDN. A remotely hosted copy still needs access to the Pages host.

## Publish

Use this directory as the repository root. For the intended GitHub owner, run ./publish.sh from a terminal with GitHub CLI authenticated and permission to create a public repository, publish workflows and administer Pages. The script creates venkeythemonkey/python-learning-venkat and pushes main without force. The Pages workflow validates course data, installs local browser assets and publishes site/. Check Actions for deployment results.

For a fork, choose GitHub Actions in Settings → Pages and run Publish academy. Relative paths allow a project subdirectory.

## Study

Choose Continue Learning. In practice, data is supplied as a Python value. Run uses the custom input. Check tests runs all cases against expected stdout in a disposable worker. Ctrl+Enter runs and Ctrl+Shift+Enter submits. A worker is not a security boundary for hostile code. Only run programs you trust. Native projects include independent local validators. Download them from Projects and follow each README.

Progress stays in IndexedDB in the same browser profile and origin. Use one tab. Export JSON from Settings regularly and before switching computers or addresses. Do not commit backups or private notes. GitHub Pages project sites under the same domain share a browser origin. Use a dedicated browser profile if you host other untrusted projects there.

## Development

Edit content/lessons/NN.txt. Each seven-line block has lesson metadata, interview choices, concept quiz, three exercises and one debugging diagnosis. Fields use a tilde separator. The first answer is correct before shuffling. Exercise inputs are semicolon-separated Python literals. Only build trusted authoring files because the compiler executes reference programs.

~~~sh
python3 tools/build.py
python3 tools/projects.py
python3 tools/validate.py
python3 -m unittest discover -s tests
python3 -m unittest discover -s content/native
~~~

Review expected output diffs before committing. See [Test report](TEST_REPORT.md) for limitations.
