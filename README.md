# GraphVisualizer

Graph visualization project based on the [original course specification](https://github.com/DanijelRadakovic/sok/blob/master/00-specifkacija-projekta/README.md).
The shared API implements the graph model. The platform supports graph search,
filtering, and discovery of installed plugins. The Flask application provides an
initial web interface. Workspaces and the CLI are still pending.

## Team 18

Team members: Vladimir Petrović, Nikola Petrović, Igor Panić, Danilo Torbica.

## Structure

- `api/`: shared graph model and plugin contracts; Python package `graph_api`.
- `platform/`: core library `graph_platform`, with separate Flask integration
  in `web.py`. Web routes, HTML templates, and static content are located here.
  The core package does not import Flask; Flask is an optional platform dependency.
- `graph_explorer/`: Flask application that registers the platform's Blueprint.
- `data_source_plugin-1/`, `data_source_plugin-2/`, `simple_visualizer/`, and
  `block_visualizer/`: placeholder packages without implementations, each with its own
  `pyproject.toml` and `src/<package_name>/__init__.py`. Each depends on the API
  and is installed through `requirements.txt`.
  Rename the data source plugins once the data sources are selected.
  Plugin parameters will be documented once the plugins are implemented.

## Writing plugins

Plugin contracts are defined in `graph_api`.

A data source builds a `Graph` from `Node` and `Edge` objects. Both inherit
from `GraphElement`, which provides a non-empty `id` that cannot be changed
and `attributes`. Attribute names must be `str`. Values must be `int`, `str`,
`float`, or `date` and keep their type. Other types, including `bool`, `None`,
and `datetime`, raise `TypeError` when they are added, either in the
constructor or later through `attributes`.

- Data source: subclass `DataSourcePlugin` and define `identifier`, `name`,
  `parameters` and `build_graph`.
- Simple visualizer: subclass `NodeVisualizerPlugin` and define `identifier`,
  `name` and `render_node`. Override `config` or `edge_label` if needed.
- Custom visualizer: subclass `VisualizerPlugin` and define `identifier`,
  `name` and `render` to control the whole HTML output.

Register the plugin class as a Python entry point in the plugin package's
`pyproject.toml`. Use `graph_visualizer.data_sources` for data sources and
`graph_visualizer.visualizers` for both kinds of visualizer. For example, a
package that provides both could declare:

```toml
[project.entry-points."graph_visualizer.data_sources"]
example_source = "my_plugin.sources:ExampleSource"

[project.entry-points."graph_visualizer.visualizers"]
example_visualizer = "my_plugin.visualizers:ExampleVisualizer"
```

Each entry point uses `module:ClassName` and must refer to a plugin class that
can be instantiated without arguments. Install the package into the same Python
environment as the platform so discovery can read its entry point metadata.
Reinstall the package after adding or changing entry points, including for an
editable install. Discovery logs and skips entries that fail to load or
instantiate or point to the wrong kind of class.

## Installation on Windows (PowerShell)

Python 3.10 or newer is required. After cloning, run all commands
from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Pip is upgraded because older versions do not support editable installation from `pyproject.toml`.
Components are installed in editable mode (`-e`), so Python code changes do not
require reinstallation. Rerun the pip installation command after changing dependencies.

## Running the application

```powershell
.\.venv\Scripts\python.exe -m flask --app graph_explorer run
```

Open http://127.0.0.1:5000. To enable automatic reloading during development:

```powershell
.\.venv\Scripts\python.exe -m flask --app graph_explorer run --debug
```

In VS Code, select `.venv\Scripts\python.exe` using `Python: Select Interpreter`.

## Development and type checking

Each team member creates their own `.venv`; the virtual environment is not
committed to Git. Install the development dependencies from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

The shared `pyrightconfig.json` enables strict checking for all components and
tests, targeting the minimum supported Python version (3.10). It also provides
the source paths for local packages. The VS Code settings enable strict Pylance
checking; install the Python and Pylance extensions and select your local interpreter.

Use precise type annotations for function parameters, return values, and model
attributes. Avoid `Any` and suppressions that bypass type errors. Annotations do
not replace runtime input validation.

Run both checks before merging a pull request:

```powershell
.\.venv\Scripts\python.exe -m pyright
.\.venv\Scripts\python.exe -m unittest discover -s api\tests -v
.\.venv\Scripts\python.exe -m unittest discover -s platform\tests -v
.\.venv\Scripts\python.exe -m unittest discover -s graph_explorer\tests -v
```

Static type checking does not replace tests or change Python's runtime behavior.
