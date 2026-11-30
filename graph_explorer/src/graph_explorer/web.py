from flask import Blueprint, render_template


web = Blueprint(
    "graph_explorer",
    __name__,
    template_folder="templates",
    static_folder="static",
)


@web.get("/")
def index() -> str:
    return render_template("index.html")
