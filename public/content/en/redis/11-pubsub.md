Pub/Sub sends a message to **all** subscribers currently listening on a channel. Messages are **not stored**, so subscribers that aren't online yet won't receive them.

**Used for:** real-time notifications, chat or WebSocket across multiple servers, telling all servers to clear their cache.

**Subscriber** (run it first):

```go
pubSub := client.Subscribe(ctx, "channel-1")
for i := 0; i < 10; i++ {
	message, _ := pubSub.ReceiveMessage(ctx) // waits until a message arrives
	fmt.Println(message.Payload)
}
pubSub.Close()
```

**Publisher:**

```go
for i := 0; i < 10; i++ {
	client.Publish(ctx, "channel-1", "Hello "+strconv.Itoa(i))
}
```

To try it: in terminal 1 run `go test -run TestSubscribePubSub -v`, then in terminal 2 run `go test -run TestPublishPubSub -v`. You can also publish manually with `redis-cli PUBLISH channel-1 "hello"`.

```anim
{
  "title": "Pub/Sub: a message goes to the subscribers listening right now, then it's gone",
  "layout": "sequence",
  "nodes": [
    {"id": "sub", "label": "sub A", "sub": "subscriber"},
    {"id": "redis", "label": "Redis", "sub": "`channel-1`"},
    {"id": "pub", "label": "publisher"},
    {"id": "late", "label": "sub B", "sub": "not online yet"}
  ],
  "edges": [
    {"from": "sub", "to": "redis", "label": "`SUBSCRIBE`"},
    {"from": "pub", "to": "redis", "label": "`PUBLISH`"},
    {"from": "redis", "to": "sub", "label": "\"Hello 0\"", "dashed": true},
    {"from": "late", "to": "redis", "label": "`SUBSCRIBE`"},
    {"id": "missed", "from": "late", "to": "late", "label": "never gets \"Hello 0\""}
  ],
  "steps": [
    {"nodes": ["sub"], "edges": ["sub>redis"], "token": {"edge": "sub>redis", "label": "channel-1"}, "text": "The subscriber starts first and subscribes to `channel-1`."},
    {"nodes": ["pub"], "edges": ["pub>redis"], "token": {"edge": "pub>redis", "label": "Hello 0"}, "text": "The publisher sends a message to `channel-1` with `Publish`."},
    {"nodes": ["sub"], "edges": ["redis>sub"], "token": {"edge": "redis>sub", "label": "Hello 0"}, "text": "Redis passes it to **every** subscriber listening right now; `ReceiveMessage` gets it."},
    {"nodes": ["late"], "edges": ["late>redis"], "token": {"edge": "late>redis", "label": "SUBSCRIBE"}, "text": "A subscriber that wasn't online when the message was sent only subscribes now."},
    {"nodes": ["late"], "edges": ["missed"], "text": "The message isn't stored, so this subscriber never gets it."}
  ]
}
```

|  | Pub/Sub | Stream |
| --- | --- | --- |
| Messages stored | no | yes |
| Receiver not online yet | message is lost | message waits |
| Who receives | all subscribers | 1 consumer per group |
| Run order | subscriber must go first | any |
| Processing acknowledgment | none | `XAck` |
| In short | broadcast now | store first, guaranteed to be processed |

## Making sure the subscription is active

`Subscribe` sends the command without waiting for Redis to reply. If you `Publish` right away, the first message can be missed. `Receive` waits for the confirmation, once per channel:

```go
pubSub := client.Subscribe(ctx, "chat", "notif") // several channels at once

v, err := pubSub.Receive(ctx)
// v = &redis.Subscription{Kind: "subscribe", Channel: "chat", Count: 1}
v, err = pubSub.Receive(ctx)
// v = &redis.Subscription{Kind: "subscribe", Channel: "notif", Count: 2}

client.Publish(ctx, "chat", "halo") // safe, the subscriber is ready
msg, _ := pubSub.ReceiveMessage(ctx)
msg.Channel // "chat"
msg.Payload // "halo"
```

## PSubscribe: subscribing with a pattern

```go
pattern := client.PSubscribe(ctx, "news.*")
pattern.Receive(ctx)

client.Publish(ctx, "news.sport", "gol!")

msg, _ := pattern.ReceiveMessage(ctx)
msg.Channel // "news.sport"
msg.Pattern // "news.*"
msg.Payload // "gol!"
```

`*` matches any text, `?` matches a single character.

## Channel(): the more common style

`ReceiveMessage` reads one message per call. Applications usually use `Channel()`, which returns a Go channel to read with `for range`:

```go
pubSub := client.Subscribe(ctx, "notif")
defer pubSub.Close()

for msg := range pubSub.Channel() {
	fmt.Println(msg.Channel, msg.Payload)
	// notif pesan 0
	// notif pesan 1
	// notif pesan 2
}
// the loop ends after pubSub.Close()
```

|  | `ReceiveMessage(ctx)` | `Channel()` |
| --- | --- | --- |
| Shape | called repeatedly | `for msg := range ...` |
| Stops | stop calling it, or `ctx` times out | `pubSub.Close()` |
| Good for | tests, reading a few messages | workers that run forever |

## Unsubscribing

```go
pubSub.Unsubscribe(ctx, "notif") // leave one channel
client.Publish(ctx, "notif", "x").Val() // 0, nobody is listening any more

pattern.PUnsubscribe(ctx) // no arguments = leave every pattern
client.PubSubNumPat(ctx).Val() // 0

pubSub.Close() // close the connection, leave everything
```

## Checking subscribers

| Method | `.Val()` result |
| --- | --- |
| `Publish(ctx, channel, message)` | `int64`, number of subscribers that received it |
| `PubSubChannels(ctx, pattern)` | `[]string`, channels that currently have subscribers |
| `PubSubNumSub(ctx, channels...)` | `map[string]int64`, subscribers per channel |
| `PubSubNumPat(ctx)` | `int64`, number of active patterns from `PSubscribe` |

```go
client.Publish(ctx, "chat", "halo").Val() // 0, no subscriber yet: the message is lost

// one subscriber on "chat", one on "notif", one PSubscribe "news.*"
client.Publish(ctx, "chat", "halo").Val()       // 1
client.Publish(ctx, "news.sport", "gol!").Val() // 1, pattern subscribers count too

client.PubSubChannels(ctx, "*").Val()                  // [chat notif]
client.PubSubNumSub(ctx, "chat", "notif", "x").Val()   // map[chat:1 notif:1 x:0]
client.PubSubNumPat(ctx).Val()                         // 1

// a second subscriber on "chat"
client.Publish(ctx, "chat", "hai").Val() // 2
```

`PubSubChannels` lists plain channels only, not the patterns from `PSubscribe`.
