-- Separate database for backend tests, so they never touch dev data.
CREATE DATABASE debatemeet_test OWNER debatemeet;

-- Constructive read-only role for AI agents and MCP (enforced by Postgres, not prompts).
CREATE ROLE agent_ro LOGIN PASSWORD 'agent_ro_dev';
GRANT CONNECT ON DATABASE debatemeet TO agent_ro;

\connect debatemeet
GRANT USAGE ON SCHEMA public TO agent_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO agent_ro;
ALTER DEFAULT PRIVILEGES FOR ROLE debatemeet IN SCHEMA public
    GRANT SELECT ON TABLES TO agent_ro;
