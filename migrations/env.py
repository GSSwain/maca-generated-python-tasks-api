import sys
from logging.config import fileConfig
from sqlalchemy import engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import text
from alembic import context

# Import the Base from the application's database configuration
from src.app.database import Base, engine

# Reflect the database metadata
target_metadata = Base.metadata

config = context.config

# Interpret the sqlalchemy.url from the config file
if config.config_variable("sqlalchemy.url") is None:
    config.set_main_option("sqlalchemy.url", "sqlite:///./sql_app.db")

# Interpret the sqlalchemy.url from the config file
configuration = config.get_section_config()
if configuration is None:
    configuration = config.config_variable("sqlalchemy.url")

# Set the sqlalchemy.url for the engine
config.set_main_option("sqlalchemy.url", configuration)

# Logging configuration
if config.config_variable("config.file") is None:
    config.set_main_option("config.file", "alembic.ini")

fileConfig(config.config_file_path)

# Create the logging instance
logger = logging.getLogger("alembic.runtime")
if logger.hasUsers():
    logger.setLevel(logging.INFO)
    logger.propagate = False

# Create the sqlalchemy.engine
# Note: For SQLite, we need to handle the check_same_thread=False
# However, Alembic's internal engine creation handles this via the URL.
# If issues arise with SQLite, we can manually override the engine here.

# Create the sqlalchemy.sessionmaker
session_factory = sessionmaker(bind=engine)

# Run the migration
def run_migrations_online() -> None:
    """Run migrations in the 'online' mode."""
    connectable = engine.connect()
    context.configure(
        connection=connectable,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect=config.dialect,
        dialect_settings={
            "echo": config.get_main_option("echo"),
        },
    )

    with context.begin_transaction():
        context.run_migrations()

    close = connectable.close()
    if close:
        close()

def run_migrations_offline() -> None:
    """Run migrations in the 'offline' mode."""
    context.configure(
        _config=config,
        _metadata_never_reconnect=True,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect=config.dialect,
        dialect_settings={
            "echo": config.get_main_option("echo"),
        },
    )

    with context.begin_transaction():
        context.run_migrations()

    context.configure(autocommit=True, transaction_base=None)
    context.configure(dialect=config.dialect)
    context.configure(literal_binds=True)
    context.configure(dialect_settings={
        "echo": config.get_main_option("echo"),
    })
    context.configure(target_metadata=target_metadata)
    context.configure(connection=None)

    context.run_migrations()

if context.is_offline:
    run_migrations_offline()
else:
    run_migrations_online()