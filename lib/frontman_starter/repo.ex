defmodule FrontmanStarter.Repo do
  use AshSqlite.Repo, otp_app: :frontman_starter

  # The SQLite version bundled with exqlite.
  def min_sqlite_version do
    %Version{major: 3, minor: 54, patch: 1}
  end
end
