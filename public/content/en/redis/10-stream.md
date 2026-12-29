A Stream is a message log that is **persisted** in Redis. Producers add messages, then consumers in a consumer group read them and share the work.

**Used for:** job queues (sending email, processing orders) and event logs that must not be lost.

Run them in this order:

1. `TestPublishStream`: the producer adds messages.
2. `TestCreateConsumerGroup`: create the group and consumers (only once).
3. `TestGetStream`: a consumer reads messages.

**Step 1: publish messages**

```go
for i := 0; i < 10; i++ {
	client.XAdd(ctx, &redis.XAddArgs{
		Stream: "members",
		Values: map[string]interface{}{
			"name":    "Eko",
			"address": "Indonesia",
		},
	})
}
```

**Step 2: create the consumer group**

```go
// "0" = start from the first message, "$" = new messages only
client.XGroupCreate(ctx, "members", "group-1", "0")
client.XGroupCreateConsumer(ctx, "members", "group-1", "consumer-1")
client.XGroupCreateConsumer(ctx, "members", "group-1", "consumer-2")
```

**Step 3: read messages**

```go
result := client.XReadGroup(ctx, &redis.XReadGroupArgs{
	Group:    "group-1",
	Consumer: "consumer-1",
	Streams:  []string{"members", ">"}, // ">" = messages not yet delivered to anyone
	Count:    2,                         // at most 2 messages
	Block:    time.Second * 5,           // wait up to 5 seconds if empty
}).Val()

for _, stream := range result {               // per stream
	for _, message := range stream.Messages {  // per message
		fmt.Println(message.Values)            // map[address:Indonesia name:Eko]
	}
}
```

Important notes:

- Within one group, each message is delivered to only **one** consumer. Different groups each receive a copy of every message.
- Redis remembers which messages have already been delivered. The next run gets messages 3–4, then 5–6, and so on.
- `XGroupCreate` fails with `BUSYGROUP` if the group already exists.
- In a real application, call `XAck` after a message has been processed. Without it, the message stays pending.
- Reset the stream: `redis-cli DEL members`.

## XAdd: IDs and length limits

```go
id, err := client.XAdd(ctx, &redis.XAddArgs{
	Stream: "orders",
	ID:     "*",  // may be left empty, Redis generates the ID
	MaxLen: 1000, // keep at most the 1000 newest messages
	Approx: true, // approximate trimming (~), cheaper
	Values: map[string]interface{}{"order": "1"},
}).Result()
// id = "1733…-0" (time in milliseconds, then a sequence number)
```

| Field | Contents |
| --- | --- |
| `Stream` | the stream key |
| `ID` | empty or `"*"` = automatic |
| `Values` | the message body, usually `map[string]interface{}` |
| `MaxLen` | drop the oldest messages when there are more than N |
| `Approx` | `true` = the count may stay slightly above `MaxLen`, but it is cheaper |

Example result: a stream holding 5 messages, then an `XAdd` with `MaxLen: 3` (no `Approx`) → `XLen` becomes 3.

## Reading a stream's contents

```go
client.XLen(ctx, "orders").Val() // int64(3), number of messages

// all messages, oldest to newest ("-" = the very first, "+" = the very last)
msgs := client.XRange(ctx, "orders", "-", "+").Val()
for _, m := range msgs {
	fmt.Println(m.ID, m.Values) // 1733…-0 map[order:4]
}

client.XRangeN(ctx, "orders", "-", "+", 2).Val()             // the first 2 messages
client.XRevRangeN(ctx, "orders", "+", "-", 1).Val()[0].Values // map[order:6], the newest message
```

`XRange` and `XRevRange` only read. Messages are not removed and not marked as read. `XRevRange` takes its arguments the other way round: `"+"` first, then `"-"`.

## XRead: reading without a consumer group

Use it when every reader must receive **all** messages.

```go
// from the start, at most 2 messages
res := client.XRead(ctx, &redis.XReadArgs{
	Streams: []string{"orders", "0"},
	Count:   2,
}).Val()
res[0].Stream             // "orders"
len(res[0].Messages)      // 2
res[0].Messages[0].Values // map[order:4]

// wait for NEW messages only, at most 2 seconds
res, err := client.XRead(ctx, &redis.XReadArgs{
	Streams: []string{"orders", "$"},
	Block:   2 * time.Second,
}).Result()
// an XAdd within 2 seconds → res[0].Messages[0].Values = map[order:7]
// no new message → err = redis.Nil
```

| ID in `Streams` | Meaning |
| --- | --- |
| `"0"` | from the first message |
| `"$"` | only messages that arrive after this call |
| a message ID, e.g. `"1733…-0"` | messages after that ID |

Redis does not remember where an `XRead` left off. Keep the ID of the last message you received and pass it on the next call.

## XAck and pending messages

After `XReadGroup`, a message stays **pending** until the consumer calls `XAck`.

```go
res := client.XReadGroup(ctx, &redis.XReadGroupArgs{
	Group:    "group-1",
	Consumer: "consumer-1",
	Streams:  []string{"orders", ">"},
	Count:    2,
}).Val()

p := client.XPending(ctx, "orders", "group-1").Val()
p.Count     // 2, total pending in the group
p.Consumers // map[consumer-1:2], pending per consumer

m := res[0].Messages[0]
// ... process the message ...
client.XAck(ctx, "orders", "group-1", m.ID).Val() // 1 = acknowledged
client.XAck(ctx, "orders", "group-1", m.ID).Val() // 0 = already acknowledged

client.XPending(ctx, "orders", "group-1").Val().Count // 1

// details per message
list := client.XPendingExt(ctx, &redis.XPendingExtArgs{
	Stream: "orders",
	Group:  "group-1",
	Start:  "-",
	End:    "+",
	Count:  10,
}).Val()
for _, x := range list {
	fmt.Println(x.ID, x.Consumer, x.Idle, x.RetryCount) // 1733…-1 consumer-1 153ms 1
}
```

| `XPendingExt` field | Meaning |
| --- | --- |
| `ID` | the message ID |
| `Consumer` | the consumer holding the message |
| `Idle` | time since the message was last delivered |
| `RetryCount` | how many times the message has been delivered |

## Taking over stuck messages

If a consumer dies before `XAck`, its messages stay pending under its name. Another consumer can take over messages that have been idle for a while.

```go
// take over specific IDs idle for more than 1 minute
msgs := client.XClaim(ctx, &redis.XClaimArgs{
	Stream:   "orders",
	Group:    "group-1",
	Consumer: "consumer-2",
	MinIdle:  time.Minute,
	Messages: []string{"1733…-1"},
}).Val()
msgs[0].Values // map[order:5], now owned by consumer-2

// or find every message idle for more than 1 minute automatically
msgs, next, err := client.XAutoClaim(ctx, &redis.XAutoClaimArgs{
	Stream:   "orders",
	Group:    "group-1",
	Consumer: "consumer-3",
	MinIdle:  time.Minute,
	Start:    "0",
	Count:    10,
}).Result()
// len(msgs) = 1, next = "0-0" (nothing left to scan)
```

Once taken over, process the message and `XAck` it as usual. `XAutoClaim` needs Redis 6.2 or newer.

## Consumer workflow

1. Read new messages with `XReadGroup` and the ID `">"`.
2. Process the message.
3. Call `XAck` with that message's ID.
4. When the app restarts, first read with the ID `"0"`. That returns this consumer's messages that are still pending, so no work is skipped.
5. Now and then run `XAutoClaim` to pick up messages from consumers that died.

```anim
{
  "title": "The consumer workflow in a consumer group",
  "layout": "sequence",
  "nodes": [
    {"id": "c", "label": "consumer"},
    {"id": "redis", "label": "Redis", "sub": "stream"}
  ],
  "edges": [
    {"id": "read", "from": "c", "to": "redis", "label": "`XReadGroup \">\"`"},
    {"id": "msg", "from": "redis", "to": "c", "label": "new message", "dashed": true},
    {"id": "work", "from": "c", "to": "c", "label": "process the message"},
    {"id": "ack", "from": "c", "to": "redis", "label": "`XAck`"},
    {"id": "restart", "from": "c", "to": "redis", "label": "`XReadGroup \"0\"`"},
    {"id": "pend", "from": "redis", "to": "c", "label": "pending messages", "dashed": true},
    {"id": "claim", "from": "c", "to": "redis", "label": "`XAutoClaim`"}
  ],
  "steps": [
    {"nodes": ["c"], "edges": ["read"], "token": {"edge": "read", "label": "\">\""}, "text": "The consumer reads new messages with `XReadGroup` and ID `\">\"`."},
    {"nodes": ["c"], "edges": ["msg"], "token": {"edge": "msg", "label": "message"}, "text": "After `XReadGroup`, the message is pending until the consumer calls `XAck`."},
    {"nodes": ["c"], "edges": ["work"], "text": "The consumer processes the message."},
    {"nodes": ["redis"], "edges": ["ack"], "token": {"edge": "ack", "label": "ID"}, "text": "The consumer calls `XAck` with that message's ID."},
    {"nodes": ["c"], "edges": ["restart"], "token": {"edge": "restart", "label": "\"0\""}, "text": "When the app restarts, the consumer first reads with ID `\"0\"`."},
    {"nodes": ["c"], "edges": ["pend"], "token": {"edge": "pend", "label": "pending"}, "text": "It gets this consumer's messages that are still pending, so no work is missed."},
    {"nodes": ["redis"], "edges": ["claim"], "token": {"edge": "claim", "label": "XAutoClaim"}, "text": "Now and then, `XAutoClaim` picks up messages from consumers that died."}
  ]
}
```

```go
// step 4: my own pending messages
own := client.XReadGroup(ctx, &redis.XReadGroupArgs{
	Group:    "group-1",
	Consumer: "consumer-1",
	Streams:  []string{"orders", "0"},
}).Val()
len(own[0].Messages) // 1, the message not acknowledged earlier
```

## Deleting and maintaining a stream

| Method | Purpose | `.Val()` result |
| --- | --- | --- |
| `XDel(ctx, stream, ids...)` | delete specific messages | number deleted |
| `XTrimMaxLen(ctx, stream, n)` | keep the n newest messages | number dropped |
| `XTrimMaxLenApprox(ctx, stream, n, 0)` | same, approximate and cheaper | number dropped |
| `XGroupCreateMkStream(ctx, stream, group, start)` | create a group, and the stream if it does not exist | `"OK"` |
| `XInfoGroups(ctx, stream)` | info on every group | `[]redis.XInfoGroup` |
| `XGroupDelConsumer(ctx, stream, group, consumer)` | delete a consumer | number of its pending messages that go with it |
| `XGroupDestroy(ctx, stream, group)` | delete a group | `1` if the group existed |

```go
for _, g := range client.XInfoGroups(ctx, "orders").Val() {
	fmt.Println(g.Name, g.Consumers, g.Pending, g.Lag) // group-1 3 1 2
}

// stream "orders" holds 4 messages
client.XDel(ctx, "orders", "1733…-0").Val() // 1
client.XLen(ctx, "orders").Val()            // 3

client.XTrimMaxLen(ctx, "orders", 1).Val() // 2 dropped
client.XLen(ctx, "orders").Val()           // 1

// stream "logs" holds 300 messages
client.XTrimMaxLenApprox(ctx, "logs", 100, 0).Val() // 200 dropped
client.XLen(ctx, "logs").Val()                      // 100

// group for a stream that does not exist yet: no error, an empty stream is created
client.XGroupCreateMkStream(ctx, "payments", "group-1", "$").Val() // "OK"
// a plain XGroupCreate on an existing group → error BUSYGROUP

// consumer-1 still holds 3 pending messages
client.XGroupDelConsumer(ctx, "orders", "group-1", "consumer-1").Val() // 3

client.XGroupDestroy(ctx, "orders", "group-1").Val() // 1
```

In `XInfoGroups`, `Pending` = delivered but not acknowledged, `Lag` = messages not yet delivered to that group at all.
