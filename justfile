kimina-dotend-path := "./kimina.env"
set dotenv-path := "./kimina.env"

model := "openrouter/openai/gpt-5-mini"

serve-kimina engine="podman":
  {{ engine }} run \
    --replace \
    --name kimina \
    --restart unless-stopped \
    --env-file {{ kimina-dotend-path }} \
    -p ${LEAN_SERVER_PORT}:${LEAN_SERVER_PORT} \
    docker.io/projectnumina/kimina-lean-server:2.0.0

eval:
  uv run \
    inspect eval \
    tasks/lean_benchmark.py@prove_lean_theorems \
    --model {{ model }}

eval-hard:
  uv run \
    inspect eval \
    tasks/lean_benchmark.py@prove_lean_theorems_hard \
    --model {{ model }}
