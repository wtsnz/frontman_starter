defmodule FrontmanStarter.MixProject do
  use Mix.Project

  def project do
    [
      app: :frontman_starter,
      version: "0.1.0",
      elixir: "~> 1.20",
      elixirc_paths: elixirc_paths(Mix.env()),
      start_permanent: Mix.env() == :prod,
      aliases: aliases(),
      deps: deps(),
      listeners: [Phoenix.CodeReloader]
    ]
  end

  # Configuration for the OTP application.
  #
  # Type `mix help compile.app` for more information.
  def application do
    [
      mod: {FrontmanStarter.Application, []},
      extra_applications: [:logger, :runtime_tools]
    ]
  end

  def cli do
    [
      preferred_envs: [precommit: :test]
    ]
  end

  # Specifies which paths to compile per environment.
  defp elixirc_paths(:test), do: ["lib", "test/support"]
  defp elixirc_paths(_), do: ["lib"]

  # Specifies your project dependencies.
  #
  # Type `mix help deps` for examples and options.
  defp deps do
    [
      {:phoenix, "~> 1.8.17"},
      {:ash, "~> 3.38"},
      {:ash_authentication, "~> 4.15"},
      {:bcrypt_elixir, "~> 3.3"},
      {:ash_sqlite, "~> 0.3.1"},
      {:simple_sat, "~> 0.1"},
      {:ash_typescript, "~> 0.19.3"},
      {:frontman, github: "wtsnz/frontman", ref: "c2423bc7350c3eed6eebb98ba03798e6252f51d0"},
      {:phoenix_ecto, "~> 4.5"},
      {:ecto_sql, "~> 3.15"},
      {:telemetry_metrics, "~> 1.0"},
      {:telemetry_poller, "~> 1.0"},
      {:jason, "~> 1.2"},
      {:dns_cluster, "~> 0.3.1"},
      {:bandit, "~> 1.15"}
    ]
  end

  # Aliases are shortcuts or tasks specific to the current project.
  # For example, to install project dependencies and perform other setup tasks, run:
  #
  #     $ mix setup
  #
  # See the documentation for `Mix` for more info on aliases.
  defp aliases do
    [
      setup: ["deps.get", "ecto.setup", "ash_typescript.codegen", "cmd --cd frontend npm ci"],
      "docs.list": ["cmd cat docs/README.md"],
      "frontend.build": ["ash_typescript.codegen", "cmd --cd frontend npm run build"],
      # Builds the frontend with the Node pinned in config and copies both into priv for a
      # release. See docs/deployment.md.
      "assets.deploy": ["frontman.package"],
      "ecto.setup": ["ecto.create", "ecto.migrate", "run priv/repo/seeds.exs"],
      "ecto.reset": ["ecto.drop", "ecto.setup"],
      test: ["ecto.create --quiet", "ecto.migrate --quiet", "test"],
      precommit: ["cmd ./scripts/check"]
    ]
  end
end
