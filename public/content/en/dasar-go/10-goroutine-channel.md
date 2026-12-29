An API server serves many users **at the same time**. In Go, every request is handled by its own **goroutine**. This page covers how to run jobs at the same time with goroutines, wait for them with `sync.WaitGroup`, send data with **channels**, choose with `select`, and protect shared data with `sync.Mutex`.

## Goroutine: `go` in front of a function call

**What it is for:** running a job without waiting for it to finish: send a confirmation email while replying to the request right away, call three APIs at once, run a worker in the background.

```go
func kirimEmail(ke string) {
	time.Sleep(100 * time.Millisecond)
	fmt.Println("email terkirim ke", ke)
}

func main() {
	go kirimEmail("andi")
	fmt.Println("main selesai")
}
```

Output:

```
main selesai
```

- `go kirimEmail("andi")` runs the function in a new **goroutine** and moves on to the next line right away, without waiting.
- Goroutines are very light: one program can run thousands or even millions of goroutines.
- The email is never printed. As soon as `main` finishes, **the program stops**, including every goroutine that hasn't finished.

So every goroutine needs a way to be waited for. The simplest way is `sync.WaitGroup`.

## `sync.WaitGroup`: wait for all of them to finish

**What it is for:** running several jobs at the same time, then waiting for all of them to finish before moving on, for example sending emails to many users or fetching data from several sources.

```go
func main() {
	mulai := time.Now()
	var wg sync.WaitGroup
	for _, ke := range []string{"andi", "budi", "cici"} {
		wg.Add(1)
		go func() {
			defer wg.Done()
			kirimEmail(ke)
		}()
	}
	wg.Wait()
	fmt.Println("semua selesai, kurang dari 200ms:", time.Since(mulai) < 200*time.Millisecond)
}
```

Output:

```
email terkirim ke budi
email terkirim ke cici
email terkirim ke andi
semua selesai, kurang dari 200ms: true
```

- `wg.Add(1)` adds to the count of "jobs to wait for" **before** the goroutine is created.
- `defer wg.Done()` lowers the count when the goroutine finishes.
- `wg.Wait()` waits until the count is back to 0.
- Three emails that each take 100 ms finish in less than 200 ms, because they run **at the same time**.
- The order they finish in is random, and will be different every run.

Go 1.25 added `wg.Go`, which does `Add(1)`, `go`, and `Done()` all at once:

```go
var wg sync.WaitGroup
for _, ke := range []string{"andi", "budi", "cici"} {
	wg.Go(func() {
		time.Sleep(50 * time.Millisecond)
		fmt.Println("email terkirim ke", ke)
	})
}
wg.Wait()
fmt.Println("semua selesai")
```

Output:

```
email terkirim ke budi
email terkirim ke andi
email terkirim ke cici
semua selesai
```

```anim
{
  "title": "WaitGroup: main waits for three goroutines before moving on",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "a", "label": "andi"},
    {"id": "b", "label": "budi"},
    {"id": "c", "label": "cici"}
  ],
  "edges": [
    {"from": "main", "to": "a", "label": "`wg.Go`"},
    {"from": "main", "to": "b", "label": "`wg.Go`"},
    {"from": "main", "to": "c", "label": "`wg.Go`"},
    {"from": "main", "to": "main", "label": "`wg.Wait()`"},
    {"from": "b", "to": "main", "label": "done", "dashed": true},
    {"from": "a", "to": "main", "label": "done", "dashed": true},
    {"from": "c", "to": "main", "label": "done", "dashed": true},
    {"id": "done", "from": "main", "to": "main", "label": "semua selesai"}
  ],
  "steps": [
    {"nodes": ["a", "b", "c"], "edges": ["main>a", "main>b", "main>c"], "text": "`main` creates three goroutines. The WaitGroup count becomes 3, and all three start working at the same time."},
    {"nodes": ["main"], "edges": ["main>main"], "text": "`wg.Wait()`: `main` stops and waits for the count to get back to 0."},
    {"nodes": ["b"], "edges": ["b>main"], "token": {"edge": "b>main", "label": "-1"}, "text": "The budi goroutine finishes first. The count drops to 2. This order can be different every run."},
    {"nodes": ["a"], "edges": ["a>main"], "token": {"edge": "a>main", "label": "-1"}, "text": "Andi finishes, count 1."},
    {"nodes": ["c"], "edges": ["c>main"], "token": {"edge": "c>main", "label": "-1"}, "text": "Cici finishes, count 0."},
    {"nodes": ["main"], "edges": ["done"], "text": "`wg.Wait()` returns, and `main` prints semua selesai."}
  ]
}
```

## Channel: a pipe for sending data

**What it is for:** a goroutine safely sends its work to another goroutine: a calculation result, a queue of jobs for workers, a "done" signal.

```go
func main() {
	ch := make(chan string)

	go func() {
		fmt.Println("goroutine: menghitung total...")
		time.Sleep(100 * time.Millisecond)
		ch <- "total = 75000"
		fmt.Println("goroutine: sudah terkirim")
	}()

	fmt.Println("main: menunggu hasil")
	hasil := <-ch
	fmt.Println("main: dapat", hasil)
	time.Sleep(10 * time.Millisecond)
}
```

Output:

```
main: menunggu hasil
goroutine: menghitung total...
goroutine: sudah terkirim
main: dapat total = 75000
```

| Write | Meaning |
| --- | --- |
| `ch := make(chan string)` | create a channel that carries `string` |
| `ch <- nilai` | send a value into the channel |
| `v := <-ch` | receive a value from the channel |

A channel made without a size is called **unbuffered**. The sender and the receiver must **meet**: `<-ch` in `main` waits until someone sends, and `ch <-` waits until someone receives. That's why `main` doesn't need a `WaitGroup` here: it waits for the result automatically. The last two lines can swap places, because after the handoff, both goroutines run at the same time.

```anim
{
  "title": "Unbuffered channel: main waits until the goroutine sends",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "g", "label": "goroutine"}
  ],
  "edges": [
    {"from": "main", "to": "g", "label": "`go func()`"},
    {"from": "main", "to": "main", "label": "`<-ch` waits"},
    {"from": "g", "to": "g", "label": "compute 100 ms"},
    {"from": "g", "to": "main", "label": "`ch <- total`"},
    {"id": "got", "from": "main", "to": "main", "label": "got total"}
  ],
  "steps": [
    {"nodes": ["g"], "edges": ["main>g"], "text": "`main` starts the goroutine and moves on right away."},
    {"nodes": ["main"], "edges": ["main>main"], "text": "`hasil := <-ch`: nobody has sent yet, so `main` stops and waits."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "The goroutine computes for 100 ms."},
    {"nodes": ["g", "main"], "edges": ["g>main"], "token": {"edge": "g>main", "label": "75000"}, "text": "`ch <- \"total = 75000\"`: the sender and receiver meet, and the value moves across."},
    {"nodes": ["main"], "edges": ["got"], "text": "`main` moves on and prints main: dapat total = 75000."}
  ]
}
```

### Buffered channel: a queue with a capacity

```go
antrian := make(chan string, 2)
antrian <- "pesanan 1"
antrian <- "pesanan 2"
fmt.Println(len(antrian), cap(antrian))

fmt.Println(<-antrian)
fmt.Println(<-antrian)
```

Output:

```
2 2
pesanan 1
pesanan 2
```

- `make(chan string, 2)` creates a channel with a **buffer** of 2 slots. Sending doesn't wait as long as the buffer isn't full.
- Items come out in the order they went in (a queue, FIFO).
- If the buffer is full, the sender waits; if it's empty, the receiver waits.

### Deadlock

Sending to an unbuffered channel with nobody receiving makes the program hang forever. Go detects it when **all** goroutines are stuck:

```go
ch := make(chan int)
ch <- 1
fmt.Println(<-ch)
```

```
fatal error: all goroutines are asleep - deadlock!

goroutine 1 [chan send]:
```

`ch <- 1` waits for a receiver, but the receiver (`<-ch`) is on the next line in the same goroutine, so it never runs.

### `close` and `range` on a channel

**What it is for:** the sender says "no more data", so the receiver knows when to stop.

```go
ch := make(chan int)
go func() {
	for i := 1; i <= 3; i++ {
		ch <- i * 10
	}
	close(ch)
}()

for v := range ch {
	fmt.Println("terima", v)
}

v, ok := <-ch
fmt.Println(v, ok)
```

Output:

```
terima 10
terima 20
terima 30
0 false
```

- `close(ch)` closes the channel. Only the **sender** closes it.
- `for v := range ch` keeps receiving until the channel is closed.
- Receiving from a closed channel returns the zero value and `ok = false` right away.

## Worker pool

**What it is for:** processing many jobs (resizing images, sending notifications, importing a CSV) with a limited number of goroutines, so the server or database isn't overwhelmed.

```go
func main() {
	jobs := make(chan int)
	results := make(chan int)

	var wg sync.WaitGroup
	for w := 1; w <= 3; w++ {
		wg.Go(func() {
			for id := range jobs {
				results <- id * id
			}
		})
	}

	go func() {
		for id := 1; id <= 5; id++ {
			jobs <- id
		}
		close(jobs)
	}()

	go func() {
		wg.Wait()
		close(results)
	}()

	total := 0
	for r := range results {
		total += r
	}
	fmt.Println("total:", total)
}
```

Output:

```
total: 55
```

```anim
{
  "title": "Worker pool: 5 jobs shared by 3 workers through channels",
  "layout": "flow",
  "nodes": [
    {"id": "prod", "label": "sender", "sub": "sends id 1 to 5"},
    {"id": "jobs", "label": "`jobs`", "sub": "channel"},
    {"id": "w", "label": "3 workers", "sub": "`id * id`"},
    {"id": "res", "label": "`results`", "sub": "channel"},
    {"id": "main", "label": "`main`", "sub": "adds up"}
  ],
  "edges": [
    {"from": "prod", "to": "jobs"},
    {"from": "jobs", "to": "w"},
    {"from": "w", "to": "res"},
    {"from": "res", "to": "main"}
  ],
  "steps": [
    {"nodes": ["w"], "text": "Three workers are started with `wg.Go`. Each one waits at `for id := range jobs`."},
    {"nodes": ["prod", "jobs"], "edges": ["prod>jobs"], "token": {"edge": "prod>jobs", "label": "id"}, "text": "The sender puts ids 1 to 5 into `jobs`, then calls `close(jobs)`."},
    {"nodes": ["jobs", "w"], "edges": ["jobs>w"], "token": {"edge": "jobs>w", "label": "id"}, "text": "Each id is taken by whichever worker is free."},
    {"nodes": ["w", "res"], "edges": ["w>res"], "token": {"edge": "w>res", "label": "id²"}, "text": "The worker sends `id * id` to `results`."},
    {"nodes": ["res", "main"], "edges": ["res>main"], "token": {"edge": "res>main", "label": "id²"}, "text": "`main` adds up the results: 1 + 4 + 9 + 16 + 25."},
    {"nodes": ["main"], "text": "After all workers finish, `wg.Wait()` and then `close(results)` make the loop in `main` stop, and it prints total: 55."}
  ]
}
```

The order that matters:

1. The sender closes `jobs` after all jobs are sent, so the workers stop.
2. `results` is closed after **all workers** finish (`wg.Wait()`), so `main` stops receiving.
3. Closing `results` runs in its own goroutine, because `main` is busy receiving.

## `select`: waiting on several channels at once

**What it is for:** setting a time limit ("wait for the API at most 200 ms"), stopping when a cancel signal arrives, or trying to send without waiting.

```go
func panggilAPI(lama time.Duration) chan string {
	ch := make(chan string, 1)
	go func() {
		time.Sleep(lama)
		ch <- "data dari API"
	}()
	return ch
}

func main() {
	for _, lama := range []time.Duration{50 * time.Millisecond, 300 * time.Millisecond} {
		select {
		case hasil := <-panggilAPI(lama):
			fmt.Println("dapat:", hasil)
		case <-time.After(200 * time.Millisecond):
			fmt.Println("timeout, API terlalu lama")
		}
	}
}
```

Output:

```
dapat: data dari API
timeout, API terlalu lama
```

- `select` waits on several `case`s at once, then runs **the first one that's ready**.
- `time.After(d)` is a channel that sends one value after time `d`.
- The 50 ms API beats the 200 ms limit. The 300 ms API loses, so the timeout `case` runs.
- The channel in `panggilAPI` has a buffer of 1, so a late goroutine can still send and finish, even though nobody is receiving anymore.

```anim
{
  "title": "select with a 300 ms API and a 200 ms time limit: the timer wins",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`select`"},
    {"id": "api", "label": "API", "sub": "300 ms"},
    {"id": "timer", "label": "`time.After`", "sub": "200 ms"}
  ],
  "edges": [
    {"from": "main", "to": "api", "label": "wait"},
    {"from": "main", "to": "timer", "label": "wait"},
    {"from": "timer", "to": "main", "label": "200 ms", "dashed": true},
    {"id": "late", "from": "api", "to": "api", "label": "done at 300 ms"}
  ],
  "steps": [
    {"nodes": ["main", "api", "timer"], "edges": ["main>api", "main>timer"], "text": "`select` waits on two `case`s at once: the API result and `time.After(200ms)`."},
    {"nodes": ["timer"], "edges": ["timer>main"], "token": {"edge": "timer>main", "label": "time"}, "text": "At 200 ms, the timer is ready first."},
    {"nodes": ["main"], "text": "The timeout `case` runs: timeout, API terlalu lama. `select` is done."},
    {"nodes": ["api"], "edges": ["late"], "text": "The API only finishes at 300 ms and sends into its channel's buffer, but nobody is waiting anymore."}
  ]
}
```

### `select` with `default`: don't wait

```go
notif := make(chan string, 1)

for i := 1; i <= 2; i++ {
	select {
	case notif <- fmt.Sprintf("notif %d", i):
		fmt.Println("masuk antrian:", i)
	default:
		fmt.Println("antrian penuh, notif", i, "dibuang")
	}
}

select {
case n := <-notif:
	fmt.Println("diproses:", n)
default:
	fmt.Println("tidak ada notif")
}
```

Output:

```
masuk antrian: 1
antrian penuh, notif 2 dibuang
diproses: notif 1
```

If no `case` is ready, `default` runs right away. It's for "send if you can, otherwise skip it", so the program doesn't get stuck.

On the next page, `select` is used together with `ctx.Done()` to stop when a request is canceled: [Context](#dasar-go--context).

## Data races and `sync.Mutex`

**What it is for:** several goroutines that change the **same** data (a view counter, an in-memory cache, a balance) must take turns, or the result gets corrupted.

```go
func main() {
	views := 0
	var wg sync.WaitGroup
	for range 1000 {
		wg.Go(func() {
			views++
		})
	}
	wg.Wait()
	fmt.Println("views:", views)
}
```

Output from three runs of `go run .`:

```
views: 999
views: 999
views: 993
```

It should be 1000. `views++` is really three steps: read, add, write. Two goroutines can read the same number, then both write the same number, so one addition is lost. This is called a **data race**.

### Detecting it with `-race`

Go has a built-in detector. Run with `-race`:

```bash
go run -race .
```

Part of the output (similar lines removed):

```
==================
WARNING: DATA RACE
Read at 0x00c00011c028 by goroutine 11:
  main.main.func1()
      .../race/main.go:13 +0x2e
...
views: 806
Found 2 data race(s)
exit status 66
```

The detector points to the problem line (`main.go:13`, which is `views++`). Run your tests with `go test -race ./...` regularly, because data races often don't show up when you try once or twice.

### The fix: `sync.Mutex`

```go
type Counter struct {
	mu sync.Mutex
	n  int
}

func (c *Counter) Inc() {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.n++
}

func (c *Counter) Value() int {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.n
}

func main() {
	var c Counter
	var wg sync.WaitGroup
	for range 1000 {
		wg.Go(c.Inc)
	}
	wg.Wait()
	fmt.Println("views:", c.Value())
}
```

Output (also with `go run -race .`, no warnings):

```
views: 1000
```

- `mu.Lock()` locks: only one goroutine may pass. The others wait until `mu.Unlock()`.
- `defer c.mu.Unlock()` makes sure the lock is always released, even if the function returns early.
- The mutex is stored inside the struct together with the data it protects, and the methods use a **pointer receiver**. Copying the struct copies the lock too, and the copy no longer protects the same data.
- Reading (`Value`) is locked too, because reading while another goroutine writes is also a data race.

| Use | When |
| --- | --- |
| channel | moving data or jobs from one goroutine to another |
| `sync.Mutex` | several goroutines read and change one shared piece of data |
| `sync.WaitGroup` | you only need to wait for a group of goroutines to finish |

In Gin, every request already runs in its own goroutine. A map or global variable changed from a handler needs a mutex. The special rules for goroutines inside a Gin handler are in [Gin: Context, Goroutines & Timeouts](#gin--context).

## Summary

| Want to | Write |
| --- | --- |
| run at the same time | `go f()` |
| wait for all | `var wg sync.WaitGroup; wg.Go(f); wg.Wait()` |
| create a channel | `make(chan T)` or `make(chan T, n)` |
| send / receive | `ch <- v` / `v := <-ch` |
| done sending | `close(ch)`, then the receiver uses `for v := range ch` |
| time limit | `select { case v := <-ch: ... case <-time.After(d): ... }` |
| don't wait | `select { case ch <- v: ... default: ... }` |
| protect shared data | `mu.Lock(); defer mu.Unlock()` |
| find data races | `go run -race .`, `go test -race ./...` |
