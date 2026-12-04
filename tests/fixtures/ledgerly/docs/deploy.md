# Deploying

Targets are listed in `config/deploy.toml`.

    ./scripts/deploy.sh staging
    ./scripts/deploy.sh production

Deploy from `main` only. Run the migrations before switching traffic.
