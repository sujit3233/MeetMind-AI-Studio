CREATE TABLE IF NOT EXISTS usage_events (id TEXT PRIMARY KEY, day TEXT NOT NULL, client TEXT NOT NULL, cost INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS usage_day_client ON usage_events(day,client);
