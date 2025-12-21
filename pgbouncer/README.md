# PgBouncer Setup

## Configuration Files

- `pgbouncer/pgbouncer.ini` - Main configuration
- `pgbouncer/userlist.txt` - User authentication (gitignored)
- `pgbouncer/Dockerfile` - Container setup

## Generating Password Hash

Before running Docker, generate the password hash for `userlist.txt`:

```bash
# Using psql (if PostgreSQL is installed locally)
psql -c "SELECT 'postgres', encode(digest('postgres', 'md5'), 'hex')"

# Or use Python
python -c "import hashlib; print('\"postgres\" \"md5' + hashlib.md5(b'postgrespostgres').hexdigest() + '\"')"
```

Replace the content in `pgbouncer/userlist.txt` with the output.

## Running with Docker

```bash
# Build and start with PgBouncer
docker-compose up --build

# Check PgBouncer is working
docker-compose exec pgbouncer psql -h localhost -p 6432 -U postgres -d multitenant_db -c "SELECT 1"
```

## Connection Pooling Benefits

- **Reduced connection overhead**: Reuses database connections
- **Better performance under load**: 25 pooled connections handle 1000+ clients
- **Transaction pooling**: Each transaction gets a connection from the pool
- **Configurable limits**: Adjust pool  sizes based on workload

## Monitoring

```bash
# Connect to PgBouncer admin console
docker-compose exec pgbouncer psql -h localhost -p 6432 -U postgres -d pgbouncer

# Show pools
SHOW POOLS;

# Show stats
SHOW STATS;

# Show clients
SHOW CLIENTS;
```
