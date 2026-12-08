| Symptom / error | Cause | Fix |
| --- | --- | --- |
| `[no test files]` | The test is in a file that doesn't end in `_test.go` | Rename the file, e.g. `nama_test.go` |
| `dial tcp: lookup 127.0.0: no such host` | The IP in the DSN is missing a number | `127.0.0.1` |
| `reflect: ... unaddressable value` (panic) | Struct passed without a pointer: `db.Create(user)` | `db.Create(&user)` |
| `Duplicate entry '1' for key 'users.PRIMARY'` | A test with a fixed ID was run twice | Delete the data first, or use a different ID |
| Data is still saved even though the transaction failed | Queries inside the transaction use `db`, not `tx` | Change them all to `tx.Create`, `tx.Save`, etc. |
| `Unknown column '9d' in 'field list'` | Typo in a column name in the SQL | Check the column spelling |
| Test PASSes but the database doesn't change | The result came from the `go test` cache | Add `-count=1` |
| `Column 'user_id' cannot be null` on `Replace` | Has one `Replace` sets the old foreign key to `NULL` | `Association(...).Unscoped().Replace(...)` or allow `NULL` |
| Relation contains `""`, `0`, `0001-01-01` | The relation wasn't preloaded | Add `Preload("NamaRelasi")` |
| `id > "5"` doesn't include `"10"` | A `varchar` column is compared as text | Pass a number (`5`) so MySQL compares numerically |
| `Error Code: 1175` in MySQL Workbench on `DELETE FROM tabel` | Safe Updates is on | `SET SQL_SAFE_UPDATES = 0;` … `SET SQL_SAFE_UPDATES = 1;` or `TRUNCATE TABLE` |
| `assert.Equal` fails: `expected: 3, actual: 4` | The expected number was written for different data | Adjust the number to match the data in your own database |
| Can't delete a user because of a foreign key | `wallets` / `addresses` rows still point to that user | Delete from the child tables first, then `users` |

**Order for deleting linked data** (child tables first):

```sql
DELETE FROM user_like_product WHERE user_id = '50';
DELETE FROM addresses WHERE user_id = '50';
DELETE FROM wallets WHERE user_id = '50';
DELETE FROM users WHERE id = '50';
```
