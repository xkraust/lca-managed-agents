from managed_deepagents import define_sandbox


sandbox = define_sandbox(
    docker_image="python:3.12-slim",
    default_timeout=600,
    idle_ttl_seconds=600,
)
