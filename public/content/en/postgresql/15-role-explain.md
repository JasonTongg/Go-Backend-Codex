This chapter covers two things that differ quite a lot from MySQL:

1. **Access security**: who may get into the database, from where, and what they may do. PostgreSQL manages users as **roles**, controls who may connect through the `pg_hba.conf` file, and needs privileges at the schema and sequence level that MySQL doesn't have.
2. **`EXPLAIN`**: how to see the way PostgreSQL runs a query, so you can tell why it is slow.

## Roles

In PostgreSQL, **users and groups are both called roles**. There is only one difference: a user is a role that has the `LOGIN` privilege (it may log in). A role without `LOGIN` is used as a "group", i.e. a bundle of privileges that can be given to many users at once.

Analogy: the `readonly` role is like a "report staff" job title at an office. The job title itself can't log in. But anyone who is given that title automatically gets all of its access rights.

```sql
CREATE ROLE app LOGIN PASSWORD 'strong-password';   -- create user app, allowed to log in
CREATE USER app PASSWORD 'strong-password';         -- same as the line above (LOGIN is automatic)
CREATE ROLE readonly NOLOGIN;                        -- a "group" role that collects privileges

ALTER ROLE app PASSWORD 'new-password';              -- change the password
ALTER ROLE app VALID UNTIL '2027-01-01';             -- the password stops working after this date
ALTER ROLE app CONNECTION LIMIT 20;                  -- at most 20 connections at the same time
DROP ROLE app;                                       -- delete the role

\du                                                  -- psql: list roles
SELECT rolname, rolsuper, rolcanlogin FROM pg_roles; -- all roles: superuser? can log in?
SELECT current_user;                                 -- the role you are using right now
```

**Different from MySQL:** in MySQL, a user is tied to a host, e.g. `'app'@'%'` and `'app'@'localhost'` can be two different users. In PostgreSQL, a role is **not** tied to a host. The "where may it connect from" setting lives in the `pg_hba.conf` file instead.

## `pg_hba.conf`: who may connect from where

**The problem it solves:** even if the username and password are right, we may not want everyone from every IP address to be able to try connecting. `pg_hba.conf` is the "guest list" at the database's front door: who, to which database, from which address, and with which way of checking.

Analogy: it is like a building security guard holding a list. "Staff of office A from the 3rd floor may come in with a card. Visitors from outside are turned away."

The file is in the data folder, for example:

- Windows: `C:\Program Files\PostgreSQL\18\data\pg_hba.conf`
- Debian/Ubuntu: `/etc/postgresql/18/main/pg_hba.conf` (there, config files are kept apart from the data folder)

To find the exact location, run `SHOW hba_file;`.

Each line is one rule. Rules are read **from top to bottom**, and **the first rule that matches** is used. The rules below it are not looked at.

```text
# TYPE   DATABASE   USER     ADDRESS          METHOD
local    all        all                       scram-sha-256   # same machine: password required
host     all        all      127.0.0.1/32     scram-sha-256   # localhost IPv4: password required
host     all        all      ::1/128          scram-sha-256   # localhost IPv6: password required
host     belajar    app      10.0.0.0/24      scram-sha-256   # app from the internal network
host     all        all      0.0.0.0/0        reject          # everything else: rejected
```

How to read the example above, line by line:

1. Connections through the local socket (on the same machine): all databases, all users, with a password.
2. TCP connections from `127.0.0.1` (localhost IPv4): with a password.
3. TCP connections from `::1` (localhost IPv6): with a password.
4. User `app` to database `belajar` from the `10.0.0.0/24` network (addresses `10.0.0.0` to `10.0.0.255`): with a password.
5. Every other connection from anywhere: **reject**.

| Column | Contents |
| --- | --- |
| TYPE | `local` (unix socket, connections from the same machine), `host` (TCP, over the network), `hostssl` (TCP, SSL required) |
| DATABASE / USER | a name, `all`, or several separated by commas |
| ADDRESS | an IP range in CIDR format (`127.0.0.1/32` = one address, `0.0.0.0/0` = every address) |
| METHOD | `scram-sha-256` (password, recommended), `md5` (legacy), `trust` (**no password**, never on a server), `reject` (refuse), `peer` (OS user on Linux) |

To allow access to PostgreSQL from outside the machine (for example from a Docker container or WSL), **two** things must be set:

1. `postgresql.conf`: `listen_addresses = '*'`. The default is only `localhost`, so PostgreSQL doesn't even "listen" for outside connections. This change needs a **restart**.
2. `pg_hba.conf`: add a `host` line for the client address. A **reload** is enough (no restart): `SELECT pg_reload_conf();`.

When the rule is missing, the usual error is:

```text
no pg_hba.conf entry for host "172.17.0.2", user "app", database "belajar"
```

It means: "no line on the guest list matches this combination of address, user, and database".

## Privileges

In MySQL, `GRANT SELECT ON db.* TO user` is usually enough. PostgreSQL has **several layers of doors**, and a user needs a key for each layer:

| Order | Privilege | On | Like |
| --- | --- | --- | --- |
| 1 | `CONNECT` | the database | the building door |
| 2 | `USAGE` | the schema | the floor door |
| 3 | `SELECT`, `INSERT`, ... | tables and sequences | the room door |

If one layer is missing, the user is still refused even when the other layers are granted. For example, having `SELECT` on a table but no `USAGE` on its schema: still `permission denied`.

```sql
-- application user: CRUD in the public schema
GRANT CONNECT ON DATABASE belajar TO app;                  -- may connect to the belajar database
GRANT USAGE ON SCHEMA public TO app;                       -- may enter the public schema
-- may read, add, change, and delete data in every table that exists now
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app;      -- needed for SERIAL columns
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO app;    -- may call every function

-- tables created LATER also get privileges automatically
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app;   -- for new tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO app;                 -- for new sequences

-- a read-only role, then grant it to a user
GRANT USAGE ON SCHEMA public TO readonly;                  -- the readonly role may enter the schema
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly;   -- and may only read the tables
GRANT readonly TO report_user;                             -- report_user gets all readonly privileges

-- specific columns
GRANT SELECT (id, name, price) ON products TO report_user;  -- may read only these 3 columns

REVOKE DELETE ON ALL TABLES IN SCHEMA public FROM app;      -- take away app's delete privilege
\dp products                                        -- psql: show table privileges
```

Things that are often missed when moving from MySQL:

- **`GRANT ... ON ALL TABLES` only applies to tables that exist at that moment.** New tables created later by migrations are **not included**. To make new tables get privileges automatically, set `ALTER DEFAULT PRIVILEGES`. Note: default privileges only apply to objects created by the role that ran the command (or the role named with `FOR ROLE`). So if migrations run as the `migrator` role, `ALTER DEFAULT PRIVILEGES` must also be run by `migrator` (or use `FOR ROLE migrator`).
- **`SERIAL` columns need privileges on their sequence.** `SERIAL` takes the next number from a sequence (a counter for running numbers). If the user has no privilege on that sequence, the insert fails with `permission denied for sequence products_id_seq`. Identity columns (`GENERATED ... AS IDENTITY`) don't need this.
- **Since PostgreSQL 15, ordinary users can't create tables in the `public` schema**, unless granted `GRANT CREATE ON SCHEMA public`.
- **The object owner always has every privilege** on that object. Make it a habit for tables to be owned by the migration role, not the application role. That way, if the application is hacked, the attacker can't `DROP TABLE`.

### Row Level Security (bonus, fine to skip for now)

**Row Level Security (RLS)** limits **which rows** each user may see. For example, user 5 may only see their own orders, even if the query is `SELECT * FROM orders` with no `WHERE`. PostgreSQL adds the filter from the policy automatically.

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;   -- turn on per-row restrictions for orders
-- policy: a user only sees orders with their own user_id
CREATE POLICY orders_owner ON orders
    USING (user_id = current_setting('app.user_id', true)::bigint);  -- true: NULL if never set, instead of an error
-- the application runs: SET app.user_id = '5'; then SELECT * FROM orders only sees user 5's orders
-- note: the table owner and superusers bypass the policy unless ALTER TABLE orders FORCE ROW LEVEL SECURITY
```

## `EXPLAIN`

**What it is for:** when a query is slow, we need to know **how** PostgreSQL runs it. Does it read the whole table? Does it use an index? `EXPLAIN` shows PostgreSQL's "work plan" for a query.

Different from MySQL: MySQL's `EXPLAIN` shows a **table**. PostgreSQL's `EXPLAIN` shows a **plan tree**: nested steps, marked by indentation. How to read it: start from the **most deeply indented** part, because that step runs first, and its result moves up to the step above it.

```sql
EXPLAIN SELECT * FROM products WHERE name = 'Mouse Wireless';  -- show the plan, the query does not run
```

The result is PostgreSQL's plan for that query:

```text
Seq Scan on products  (cost=0.00..1.07 rows=1 width=72)
  Filter: (name = 'Mouse Wireless'::text)
```

`Seq Scan` means PostgreSQL reads the `products` table from the first row to the last, checking `name` on every row. Like looking for a name in a phone book by reading every page one by one.

After `CREATE INDEX idx_products_name ON products (name);` and once the table is large enough:

```text
Index Scan using idx_products_name on products  (cost=0.29..8.30 rows=1 width=72)
  Index Cond: (name = 'Mouse Wireless'::text)
```

Now PostgreSQL uses the index, like opening the phone book straight at the letter "M".

| Part | Meaning |
| --- | --- |
| `cost=0.29..8.30` | estimated cost: to the first row .. to completion (relative units, not milliseconds) |
| `rows=1` | estimated number of rows |
| `width=72` | estimated row size (bytes) |
| `Filter:` | condition checked after the row is read |
| `Index Cond:` | condition looked up through the index |

The `cost` number has no time unit. It is for **comparing**: a plan with a lower cost is expected to be faster.

### `EXPLAIN ANALYZE`

Plain `EXPLAIN` only shows **estimates**. `EXPLAIN ANALYZE` actually runs the query and shows **real numbers** (real time and real row counts). `BUFFERS` adds how many data pages were read.

```sql
-- really run the query, show the time, row counts, and pages read
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM payments WHERE merchant_id = 1 AND status = 'success';
```

A sample result, with both estimated and actual numbers:

```text
Index Scan using idx_payments_merchant_status on payments
    (cost=0.42..12.50 rows=10 width=96) (actual time=0.020..0.045 rows=12 loops=1)
  Index Cond: ((merchant_id = 1) AND (status = 'success'::text))
  Buffers: shared hit=5
Planning Time: 0.110 ms
Execution Time: 0.070 ms
```

How to read it:

- `actual time=0.020..0.045`: real time (milliseconds) to the first row and to completion.
- `rows=12` in the `actual` part: the real number of rows. Compare it with the estimate `rows=10`.
- `Buffers: shared hit=5`: 5 data pages were read, all already in memory (`hit`).
- `Execution Time`: the total time to run the query.

Things to watch:

- **`ANALYZE` really runs the query.** For `UPDATE`/`DELETE`, the data really changes. So wrap it in `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` to undo the changes.
- **Compare estimated `rows` with actual `rows`.** If they differ a lot (e.g. estimated 10, actually 100,000), the table statistics are probably stale, and PostgreSQL may choose the wrong plan. Run `ANALYZE table_name;` to refresh them.
- **In PostgreSQL 18**, `EXPLAIN ANALYZE` includes `BUFFERS` automatically, and the format differs slightly (for example `rows=12.00`).

### Common node types

Each step in the plan tree is called a **node**. This table explains the nodes you see most often:

| Node | Meaning |
| --- | --- |
| `Seq Scan` | reads the whole table (equivalent to MySQL's `type = ALL`). Normal for small tables, or when most rows are actually needed |
| `Index Scan` | looks up through the index, then reads the rows from the table |
| `Index Only Scan` | every needed column is in the index (covering), so the table hardly needs to be read. The table is read only for pages not yet marked all-visible (`Heap Fetches`) |
| `Bitmap Index Scan` + `Bitmap Heap Scan` | first collects a list of row locations from the index, then reads the table in order. Used for medium-to-large results, or when combining several indexes |
| `Nested Loop` | join: for each row on the left, look for its match on the right. Fast when the left side is small and the right side is indexed |
| `Hash Join` | join: builds a hash table (a kind of quick lookup list) from one side, then matches the other side against it. Good for large data without an index |
| `Merge Join` | join of two inputs that are already sorted, like merging two name lists that are both in alphabetical order |
| `Sort` | sorting. If you see `Sort Method: external merge Disk`, it means `work_mem` memory was not enough and sorting used the disk, slow |
| `HashAggregate` / `GroupAggregate` | `GROUP BY` |
| `Limit` | `LIMIT` |

**A Seq Scan is not always a problem.** The PostgreSQL optimizer can choose a `Seq Scan` even when an index exists, if the statistics say it is cheaper. For example, if a query takes 90% of the table, reading the whole table really is faster than going back and forth through an index. What to watch for is a `Seq Scan` on a **large table** that returns a **small** number of `rows`. That is a sign a suitable index is missing or not being used.

## Statistics and maintenance

PostgreSQL chooses a plan based on **statistics**, i.e. a summary of the table's contents (how many rows, which values are common). Stale statistics can make PostgreSQL choose a bad plan. The commands below refresh statistics, clean up dead row versions (see MVCC in chapter 12), and find indexes that are never used:

```sql
ANALYZE payments;                  -- update statistics for the optimizer (autovacuum also does this)
VACUUM (ANALYZE) payments;         -- clean up dead row versions + statistics
-- tables with the most dead rows, and when they were last vacuumed
SELECT relname, n_live_tup, n_dead_tup, last_autovacuum
FROM pg_stat_user_tables ORDER BY n_dead_tup DESC;

-- indexes that have never been used
SELECT relname, indexrelname, idx_scan
FROM pg_stat_user_indexes WHERE idx_scan = 0;
```

An index with `idx_scan = 0` has never been used since the statistics were last reset. Such an index only slows down `INSERT`/`UPDATE` and takes up space, so it may be worth removing.

## Finding slow queries

There are three main tools:

- The **`pg_stat_statements`** extension: collects statistics for all queries (total time, average, number of calls). The query below shows the 10 queries that use the most time in total.

```sql
-- the 10 queries with the highest total time, with their average
SELECT query, calls, round(mean_exec_time::numeric, 2) AS avg_ms, round(total_exec_time::numeric) AS total_ms
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;
```

- `log_min_duration_statement = 1000` in `postgresql.conf`: writes to the log every query that takes more than 1 second (equivalent to MySQL's slow query log).
- `SELECT * FROM pg_stat_activity WHERE state <> 'idle';`: see the queries running right now.

The things that stop an index from being used are the same as in MySQL:

- a function on the column (e.g. `WHERE lower(email) = ...`),
- a leading wildcard (`LIKE '%word'`),
- mismatched data types,
- the leftmost column of a composite index not used in `WHERE` (although PostgreSQL 18 can *skip scan* when that leftmost column has only a few distinct values).

The difference is that PostgreSQL has a fix for two of them: a function on the column can be handled with an **expression index**, and `LIKE '%word%'` can be handled with a **trigram index** (chapter 7, Constraints, Indexes & Full-Text Search).
