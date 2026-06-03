# type: ignore
DEVICE_DEPENDENCIES = ["torch", "numpy", "transformers"]

ai_py_lib(
    sources=["src/**/*.py", "cli/**/*.py", "neuron/**/*.py"],
    dependencies_map={
      "common": [],
      "cpu": DEVICE_DEPENDENCIES,
      "cuda": DEVICE_DEPENDENCIES,
    },
    extra_dependencies=[
        "ai/core/triton:lib",
    ]
)

ai_py_app(
    "cli/run_cli.py",
    dependencies_map={
        "cpu": [":lib@parametrize=cpu"],
        "cuda": [":lib@parametrize=cuda"],
        "neuron": [":lib@parametrize=neuron"],
    },
)


def create_docker_image(name, parametrize=None, tag=None):
    docker_image(
        name=name,
        dependencies=[
            f":app-srcs@{parametrize}",
            f":app-deps@{parametrize}",
        ],
        repository="ai-sentiment",
        image_tags=[tag],
        skip_push=True,
        build_platform=["linux/amd64"],
        instructions="""
FROM --platform=linux/amd64 python:3.10-slim-bookworm as deps
COPY {pex_deps} /binary.pex
RUN PEX_TOOLS=1 python /binary.pex venv --scope=deps --collisions-ok --compile /opt/app

FROM --platform=linux/amd64 python:3.10-slim-bookworm as srcs
COPY {pex_srcs} /binary.pex
RUN PEX_TOOLS=1 python /binary.pex venv --scope=srcs --compile /opt/app

FROM --platform=linux/amd64 python:3.10-slim-bookworm
COPY --from=deps /opt/app /opt/app
COPY --from=srcs /opt/app /opt/app
EXPOSE 3000
CMD ["/opt/app/pex", "run_app_parser"]
""".format(
            pex_deps=f"ai.sentiment/app-deps@{parametrize}.pex",
            pex_srcs=f"ai.sentiment/app-srcs@{parametrize}.pex",
        ).split("\n"),
    )


create_docker_image("sentiment-cpu", parametrize="parametrize=cpu", tag="latest")
